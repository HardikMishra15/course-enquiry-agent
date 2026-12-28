"""
check_tools.py
Offline check of the three tools - no API key and no internet needed.

It runs the same three tools the agent uses against the six test questions from
the assignment, so you can see exactly what data the agent gets back.

Run:  python check_tools.py
"""

from agent import get_course_details, list_courses, recommend_courses

# (question, tool, arguments) - the tool the agent should pick for each question
CHECKS = [
    ("What are the details of C105?", get_course_details, {"course_id": "C105"}),
    ("Show me all Analytics courses.", list_courses, {"category": "Analytics"}),
    ("Suggest a beginner course costing Rs. 7,000 or less.", recommend_courses,
     {"max_fee": 7000, "level": "Beginner"}),
    ("Are seats available for Power BI Analytics?", list_courses, {"category": "Analytics"}),
    ("Do you have any advanced AI course?", list_courses, {"category": "AI"}),
    ("Show me details for C999.", get_course_details, {"course_id": "C999"}),
]


def main() -> None:
    for number, (question, tool, args) in enumerate(CHECKS, start=1):
        print("=" * 70)
        print(f"Q{number}: {question}")
        print(f"tool: {tool.name}({args})")
        print("-" * 70)
        print(tool.invoke(args))
        print()


if __name__ == "__main__":
    main()
