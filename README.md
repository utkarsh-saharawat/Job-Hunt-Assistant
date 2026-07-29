# AI Job Hunt Assistant

A multi-agent job search assistant built with **CrewAI** and **Streamlit**.
Search live US federal job postings, then let three AI agents work through
each listing: analyze the job description, tailor your resume summary and
write a cover letter, and draft a short outreach message — all in one run.

## How it works

1. You search [USAJobs](https://www.usajobs.gov/) postings by keyword and
   location.
2. You select the postings you want to apply to and paste in your resume.
3. For each selected job, a CrewAI crew of three sequential agents runs:
   - **JD Analyst** — summarizes the role, required skills, and eligibility
   - **Resume Writer** — tailors a resume summary and writes a cover letter
   - **Outreach Writer** — drafts a short, personalized outreach message
4. Results (resume summary + application log) are saved to `data/`, and the
   cover letter and outreach message are shown in the UI.

## Project layout

```
job-hunt-assistant/
├── streamlit_app.py       # Streamlit UI
├── orchestrator.py        # Wires up and runs the CrewAI pipeline
├── usajobs_api.py         # USAJobs API client
├── agents/
│   ├── jd_analyst.py
│   ├── resume_cl_agent.py
│   └── messaging_agent.py
├── utils/
│   ├── config.py          # Loads API keys from .env
│   └── tracking.py        # Logs applications + saves cover letters
├── data/
│   ├── sample_resume.txt
│   └── cover_letters/     # Generated cover letters land here (gitignored)
├── requirements.txt
└── .env.example
```

## Setup

```bash
cd job-hunt-assistant
python -m venv venv && source venv/bin/activate   # optional but recommended
pip install -r requirements.txt

cp .env.example .env
# edit .env and add your USAJOBS_API_KEY and GROQ_API_KEY
```

Get free keys at:
- USAJobs: https://developer.usajobs.gov/
- Groq: https://console.groq.com/keys

Run the Streamlit app:

```bash
streamlit run streamlit_app.py
```

Or run the pipeline directly from the command line (uses a hardcoded
example search in `orchestrator.py`):

```bash
python orchestrator.py
```

## Notes

- Agents use `groq/llama-3.3-70b-versatile` and are rate-limited
  (`max_rpm`) to stay under Groq's free-tier limit of 30 requests/minute.
  Applying to multiple jobs in one run processes them one at a time with a
  short pause between jobs.
- `orchestrator.py` includes a small workaround for a known CrewAI bug
  ([#5886](https://github.com/crewAIInc/crewAI/issues/5886)) where a
  `cache_breakpoint` field CrewAI injects for Anthropic's prompt caching
  gets rejected by non-Anthropic providers like Groq.
- Generated files (`data/applications_log.csv`, `data/cover_letters/*.txt`)
  are gitignored since they're personal run output, not project code.
