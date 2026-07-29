from crewai import Agent, Task

def get_messaging_agent():
    return Agent(
        role="Outreach Message Writer",
        goal="Draft personalized messages for job outreach",
        backstory="You're a professional career coach skilled in outreach messages.",
        llm="groq/llama-3.3-70b-versatile",
        verbose=True,
        max_rpm=25,
        max_retry_limit=3,
    )

def create_messaging_task(agent, job_summary, agency_name, user_bio):
    return Task(
        description=f"""
        Write a short outreach message for {agency_name}.

        Job Summary:
        {job_summary}

        Candidate Bio:
        {user_bio}
        """,
        expected_output="Professional message under 150 words",
        agent=agent
    )