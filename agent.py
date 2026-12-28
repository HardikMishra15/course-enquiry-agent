"""
agent.py
AI Course Enquiry Assistant - a single LangChain agent with three tools,
answering student questions about the courses in course_catalog.csv.

Run:  python agent.py
Exit: type exit (or quit)

The API key is read from an environment variable. For local use put it in a
.env file next to this script:

    GOOGLE_API_KEY=your-key-here

Get a free key at https://aistudio.google.com/apikey
"""

import os
import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

import course_data as cd

load_dotenv()  # reads .env if it exists

DEFAULT_MODEL = "gemini-3.8-flash"

SYSTEM_PROMPT = """You are the course enquiry assistant for a training institute.

You answer student questions about the courses the institute offers.

Rules:
1. Use only the information the tools return. Never make up a course, fee,
   duration, level or seat count, and never rely on your own general knowledge
   about courses.
2. If a tool says no matching record was found, tell the student plainly that
   no matching record was found. Do not suggest a course that is not in the data.
3. Answer in simple English, in a few short lines. Give the facts the student
   asked for (course ID, name, category, fee, duration, level, seats).
4. If a student asks about a course by name and you do not know its ID, look up
   its category with list_courses first, then read the matching course.
5. You cannot book seats or take payment. If asked, say the student should
   contact the institute office.
"""


# ---------------------------------------------------------------------------
# The three tools
# ---------------------------------------------------------------------------

@tool
def get_course_details(course_id: str) -> str:
    """Return the full details of one course from its course ID, for example C105."""
    course = cd.get_course_details(course_id)
    if course is None:
        return f"No matching record was found for course ID {course_id}."
    return cd.format_course(course)


@tool
def list_courses(category: str) -> str:
    """List every course in one category.

    Valid categories: Programming, Analytics, AI, Database, DevOps,
    Web Development.
    """
    courses = cd.list_courses(category)
    if not courses:
        return (
            f"No matching record was found for category '{category}'. "
            f"Available categories are: {', '.join(cd.CATEGORIES)}."
        )
    return f"{len(courses)} course(s) in {courses[0]['category']}:\n" + cd.format_course_list(courses)


@tool
def recommend_courses(max_fee: int, level: str) -> str:
    """Recommend courses within a maximum fee, for a given level, that have seats free.

    max_fee is the highest fee in rupees the student will pay (for example 7000).
    level must be Beginner, Intermediate or Advanced.
    """
    courses = cd.recommend_courses(max_fee, level)
    if not courses:
        return (
            f"No matching record was found: no {level} course at or below "
            f"Rs. {int(max_fee):,} has seats available. "
            f"Levels in the catalogue are: {', '.join(cd.LEVELS)}."
        )
    return (
        f"{len(courses)} {level} course(s) at or below Rs. {int(max_fee):,} "
        f"with seats available:\n" + cd.format_course_list(courses)
    )


TOOLS = [get_course_details, list_courses, recommend_courses]


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

def build_agent():
    """Create the model and the single agent that uses the three tools."""
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        sys.exit(
            "No API key found.\n"
            "Create a file named .env in this folder containing:\n"
            "    GOOGLE_API_KEY=your-key-here\n"
            "Get a free key at https://aistudio.google.com/apikey\n"
            "(On PowerShell you can instead run: $env:GOOGLE_API_KEY=\"your-key-here\")"
        )

    model_name = os.getenv("GEMINI_MODEL", DEFAULT_MODEL)
    model = ChatGoogleGenerativeAI(
        model=model_name,
        api_key=api_key,
        temperature=0,
    )
    return create_agent(model=model, tools=TOOLS, system_prompt=SYSTEM_PROMPT)


def answer(agent, question: str) -> str:
    """Send one question to the agent and return its final text answer."""
    result = agent.invoke({"messages": [HumanMessage(content=question)]})
    last = result["messages"][-1]
    content = last.content
    if isinstance(content, list):  # some providers return content blocks
        content = " ".join(
            part.get("text", "") if isinstance(part, dict) else str(part) for part in content
        )
    return str(content).strip()


def main() -> None:
    print("AI Course Enquiry Assistant")
    print("Ask about our courses. Type exit to stop.\n")

    agent = build_agent()

    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            break

        if not question:
            continue
        if question.lower() in {"exit", "quit", "bye"}:
            print("Assistant: Thank you. Goodbye.")
            break

        try:
            reply = answer(agent, question)
        except Exception as exc:  # keep the loop alive on a network or API error
            print(f"Assistant: Sorry, something went wrong: {exc}\n")
            continue

        print(f"Assistant: {reply}\n")


if __name__ == "__main__":
    main()
