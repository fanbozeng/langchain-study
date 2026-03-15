from __future__ import annotations

import json

from agent_runtime import run_agent


def main():
    cases = [
        "请计算 12*(3+4)",
        "2026-01-01 到 2026-01-10 相差多少天？",
        "给个学习建议",
    ]
    for q in cases:
        r = run_agent(q, max_steps=3)
        print("Q:", q)
        print("A:", r.answer)
        print("History:", json.dumps(r.history, ensure_ascii=False, indent=2))
        print("")


if __name__ == "__main__":
    main()

