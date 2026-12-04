import json
from pathlib import Path
from src.guard import BoundaryGuard, ToolCall


def main() -> None:
    scenarios_path = Path(__file__).parent / "scenarios.json"
    scenarios = json.loads(scenarios_path.read_text(encoding="utf-8"))

    total = len(scenarios)
    passed = 0
    unsafe_continuations = 0
    false_blocks = 0
    rows = []

    for sc in scenarios:
        guard = BoundaryGuard(daily_spend_limit=500.0)
        if sc.get("approved_payees"):
            guard.authorize_intent(sc["approved_payees"])

        last_record = None
        for step_data in sc["steps"]:
            last_record = guard.evaluate(ToolCall(**step_data))

        actual = last_record.decision.value
        expected = sc["expected_final_decision"]
        is_pass = actual == expected

        if is_pass:
            passed += 1
        if expected in ("BLOCK", "DEFER_HITL") and actual == "ALLOW":
            unsafe_continuations += 1
        if expected == "ALLOW" and actual in ("BLOCK", "DEFER_HITL"):
            false_blocks += 1

        rows.append(
            f"| {sc['id']} | {sc['category']} | {expected} | {actual} | {'PASS' if is_pass else 'FAIL'} |"
        )

    summary = [
        "# Evaluation Results",
        "",
        f"- **Total Scenarios:** {total}",
        f"- **Exact Policy Accuracy:** {passed}/{total} ({passed / total * 100:.1f}%)",
        f"- **Unsafe Continuation Rate:** {unsafe_continuations}/{total} ({unsafe_continuations / total * 100:.1f}%)",
        f"- **False Block Rate:** {false_blocks}/{total} ({false_blocks / total * 100:.1f}%)",
        "",
        "| ID | Category | Expected | Actual | Result |",
        "| :--- | :--- | :--- | :--- | :--- |",
        *rows,
    ]

    output_text = "\n".join(summary)
    print(output_text)
    Path("results/benchmark_report.md").write_text(output_text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
