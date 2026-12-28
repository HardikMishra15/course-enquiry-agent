# AI Course Enquiry Assistant

A single LangChain agent that answers student questions about a course catalogue. Built as my Artificial Intelligence class assignment (Single Agent - Course Enquiry), and kept here because it is a clean, small example of tool-calling: the model picks a tool, the tool reads the data, the model writes the answer.

The agent has three tools and decides which one a question needs:

| Tool | What it does | Example question |
| --- | --- | --- |
| `get_course_details(course_id)` | Full details of one course | "What are the details of C105?" |
| `list_courses(category)` | Every course in a category | "Show me all Analytics courses." |
| `recommend_courses(max_fee, level)` | Courses at or below a fee, in a level, with seats free | "Suggest a beginner course costing Rs. 7,000 or less." |

All course data lives in `course_catalog.csv` (20 courses). Nothing is hardcoded in the code, and the system prompt tells the model to answer only from what the tools return, and to say plainly when there is no matching record.

## Run it

Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Add a Google AI Studio key (free at https://aistudio.google.com/apikey):

```bash
cp .env.example .env               # then put the key after GOOGLE_API_KEY=
```

```bash
python agent.py                    # ask questions in the terminal, `exit` to stop
python run_test_questions.py       # runs the six test questions, saves outputs/test_output.txt
```

No key needed for the checks:

```bash
python -m unittest discover -s tests -v   # the catalogue functions, 12 tests
python check_tools.py                     # the three tools against the six questions
```

GitHub Actions runs both of those on every push and pull request, so the badge
on the repo reflects a real run.

That last one is how I verify the data layer without spending a model call: it runs each of the six test questions straight against the tools and prints what the tool returns.

## The six test questions

1. What are the details of C105?
2. Show me all Analytics courses.
3. Suggest a beginner course costing Rs. 7,000 or less.
4. Are seats available for Power BI Analytics?
5. Do you have any advanced AI course?
6. Show me details for C999.

Question 6 is the interesting one: there is no C999, so the correct behaviour is to say so rather than invent a course.

## Sample output

`python check_tools.py` on a fresh clone, no API key needed:

```
Q1: What are the details of C105?
tool: get_course_details({'course_id': 'C105'})
Course ID: C105
Course name: Django Web Development
Category: Web Development
Fee: Rs. 12,000
Duration: 60 hours
Level: Intermediate
Seats available: 7
...
Q6: Show me details for C999.
tool: get_course_details({'course_id': 'C999'})
No matching record was found for course ID C999.
```

The full run for all six questions is in
[`docs/sample-run.txt`](docs/sample-run.txt) and
[`docs/test-run.png`](docs/test-run.png).

## How it works

`course_data.py` loads the CSV into a list of dictionaries and exposes three plain functions: look up one course by ID, filter by category, and filter by fee and level with seats remaining. `agent.py` wraps each function in a LangChain `@tool`, so the model sees the name, the description and the arguments, then builds one agent with `create_agent` on Gemini (`gemini-3.8-flash`). Each question goes in as a message; the model chooses a tool, the tool reads the CSV, and the model turns the rows into a short plain-English answer.

## Files

| File | Purpose |
| --- | --- |
| `agent.py` | The three tools, the agent, the terminal loop |
| `course_data.py` | Loads the CSV and holds the retrieval functions |
| `course_catalog.csv` | The 20 courses the assignment supplied |
| `check_tools.py` | Offline check of the tools, no API key needed |
| `run_test_questions.py` | Runs the six test questions and saves the answers |
| `requirements.txt` | Pinned versions this was run with |
| `.env.example` | Copy to `.env` and add your own key |

## Notes and limits

- Verified with Python 3.10, `langchain 1.4.10`, `langchain-google-genai 4.4.4`. `check_tools.py` passes with no API key; the model path needs a key.
- The key is read from the environment (`GOOGLE_API_KEY` or `GEMINI_API_KEY`). No key is committed; `.env.example` holds a placeholder only.
- If the model name stops working, set `GEMINI_MODEL` in `.env` to a current one from https://ai.google.dev/gemini-api/docs/models
- Scope is the brief: one agent, three tools, terminal input. No booking, no payment, no web interface, no vector database.
