from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from pydantic import BaseModel, ValidationError


class McpError(Exception):
    def __init__(self, code: int, message: str, data: Any | None = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.data = data


class JsonRpcErrorCodes:
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    input_model: type[BaseModel]
    handler: Callable[[BaseModel], Any]

    def schema(self) -> dict[str, Any]:
        return self.input_model.model_json_schema()

    def call(self, params: dict[str, Any]) -> Any:
        try:
            parsed = self.input_model.model_validate(params)
        except ValidationError as e:
            raise McpError(
                code=JsonRpcErrorCodes.INVALID_PARAMS,
                message="Invalid tool params",
                data=e.errors(),
            ) from e
        return self.handler(parsed)


class McpServer:
    def __init__(self, tools: list[Tool]):
        self._tools = {t.name: t for t in tools}

    def handle(self, req: dict[str, Any]) -> dict[str, Any]:
        jsonrpc = req.get("jsonrpc")
        if jsonrpc != "2.0":
            return self._error(req.get("id"), JsonRpcErrorCodes.INTERNAL_ERROR, "Invalid jsonrpc")

        method = req.get("method")
        req_id = req.get("id")
        params = req.get("params") or {}

        try:
            if method == "initialize":
                return {"jsonrpc": "2.0", "id": req_id, "result": {"capabilities": {"tools": True}}}
            if method == "tools/list":
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "tools": [
                            {
                                "name": t.name,
                                "description": t.description,
                                "inputSchema": t.schema(),
                            }
                            for t in self._tools.values()
                        ]
                    },
                }
            if method == "tools/call":
                tool_name = params.get("name")
                tool_params = params.get("arguments") or {}
                tool = self._tools.get(tool_name)
                if not tool:
                    raise McpError(JsonRpcErrorCodes.METHOD_NOT_FOUND, f"Tool not found: {tool_name}")
                out = tool.call(tool_params)
                return {"jsonrpc": "2.0", "id": req_id, "result": {"content": out}}

            return self._error(req_id, JsonRpcErrorCodes.METHOD_NOT_FOUND, f"Method not found: {method}")
        except McpError as e:
            return self._error(req_id, e.code, e.message, e.data)
        except Exception as e:
            return self._error(req_id, JsonRpcErrorCodes.INTERNAL_ERROR, "Internal error", {"detail": str(e)})

    def _error(self, req_id: Any, code: int, message: str, data: Any | None = None) -> dict[str, Any]:
        err: dict[str, Any] = {"code": code, "message": message}
        if data is not None:
            err["data"] = data
        return {"jsonrpc": "2.0", "id": req_id, "error": err}


class McpClient:
    def __init__(self, server: McpServer):
        self._server = server
        self._next_id = 1

    def request(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        req_id = self._next_id
        self._next_id += 1
        req = {"jsonrpc": "2.0", "id": req_id, "method": method}
        if params is not None:
            req["params"] = params
        return self._server.handle(req)

