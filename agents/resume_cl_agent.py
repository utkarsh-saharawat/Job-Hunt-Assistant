from crewai import Agent, Task

def get_resume_cl_agent():
    return Agent(
        role="Resume Writer",
        goal="Customize resumes and cover letters",
        backstory="Expert in resume optimization",
        llm="groq/llama-3.3-70b-versatile",
        verbose=True,
        max_rpm=25,          # Groq free tier allows 30 RPM, staying just under it
        max_retry_limit=3,   # retry transient failures a few times before giving up
    )

def create_resume_cl_task(agent, job_summary, resume_text):
    return Task(
        description=f"""
        Tailor the candidate's resume summary and write a cover letter for this job.

        Job Summary:
        {job_summary}

        Resume:
        {resume_text}

        IMPORTANT — output format:
        You MUST return your answer using exactly this structure, with no extra text
        before or after the markers:

        <<RESUME_SUMMARY>>
        (2-4 sentence tailored resume summary goes here)
        <<COVER_LETTER>>
        (full cover letter goes here)
        """,
        expected_output=(
            "Plain text containing the literal marker <<RESUME_SUMMARY>> followed by the "
            "tailored resume summary, then the literal marker <<COVER_LETTER>> followed by "
            "the full cover letter. No other text or markdown fences."
        ),
        agent=agent
    )