from __future__ import annotations

import json

from skills_runtime import answer_with_skills


def main():
    cases = [
        "请计算 12*(3+4)",
        "2026-01-01 到 2026-01-10 相差多少天？",
        "解释一下 MCP",
        "解释一下 RAG",
        "随便聊聊",
    ]
    for q in cases:
        out = answer_with_skills(q)
        print("Q:", q)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        print("")


if __name__ == "__main__":
    main()

