from __future__ import annotations

import json
from datetime import date

from pydantic import BaseModel

from mcp_runtime import McpClient, McpServer, Tool


class CalcArgs(BaseModel):
    expression: str


def calc_handler(args: CalcArgs) -> dict:
    return {"result": eval(args.expression, {"__builtins__": {}}, {})}


class DateDiffArgs(BaseModel):
    date1: str
    date2: str


def date_diff_handler(args: DateDiffArgs) -> dict:
    d1 = date.fromisoformat(args.date1)
    d2 = date.fromisoformat(args.date2)
    return {"days": abs((d2 - d1).days)}


def pretty(obj: dict) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2)


def main():
    server = McpServer(
        tools=[
            Tool(name="calc", description="计算简单表达式", input_model=CalcArgs, handler=calc_handler),
            Tool(
                name="date_diff",
                description="计算两个日期相差天数",
                input_model=DateDiffArgs,
                handler=date_diff_handler,
            ),
        ]
    )
    client = McpClient(server)

    print("== initialize ==")
    print(pretty(client.request("initialize")))
    print("")

    print("== tools/list ==")
    print(pretty(client.request("tools/list")))
    print("")

    print("== tools/call (ok) ==")
    print(
        pretty(
            client.request(
                "tools/call",
                {"name": "date_diff", "arguments": {"date1": "2026-01-01", "date2": "2026-01-10"}},
            )
        )
    )
    print("")

    print("== tools/call (invalid params) ==")
    print(pretty(client.request("tools/call", {"name": "date_diff", "arguments": {"date1": "bad"}})))
    print("")

    print("== tools/call (tool not found) ==")
    print(pretty(client.request("tools/call", {"name": "nope", "arguments": {}})))


if __name__ == "__main__":
    main()

