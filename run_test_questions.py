"""
run_test_questions.py
Runs the six test questions from the assignment through the agent, prints the
answers, and saves them to outputs/test_output.txt - ready to paste into the
submission document.

Run:  python run_test_questions.py
"""

from datetime import datetime
from pathlib import Path

import agent as agent_module

QUESTIONS = [
    "What are the details of C105?",
    "Show me all Analytics courses.",
    "Suggest a beginner course costing Rs. 7,000 or less.",
    "Are seats available for Power BI Analytics?",
    "Do you have any advanced AI course?",
    "Show me details for C999.",
]


def main() -> None:
    assistant = agent_module.build_agent()
    lines = [
        "AI Course Enquiry Assistant - test question outputs",
        f"Run at: {datetime.now():%d %b %Y, %I:%M %p}",
        f"Model: {agent_module.os.getenv('GEMINI_MODEL', agent_module.DEFAULT_MODEL)}",
        "",
    ]

    for number, question in enumerate(QUESTIONS, start=1):
        print(f"Q{number}: {question}")
        try:
            reply = agent_module.answer(assistant, question)
        except Exception as exc:
            reply = f"[ERROR] {exc}"
        print(f"A{number}: {reply}\n")
        lines += [f"Q{number}: {question}", f"A{number}: {reply}", ""]

    out_dir = Path(__file__).with_name("outputs")
    out_dir.mkdir(exist_ok=True)
    out_file = out_dir / "test_output.txt"
    out_file.write_text("\n".join(lines), encoding="utf-8")
    print(f"Saved to {out_file}")


if __name__ == "__main__":
    main()
