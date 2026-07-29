from crewai import Agent, Task

def get_jd_analyst_agent():
    return Agent(
        role="JD Analyst",
        goal="Understand and summarize government job postings",
        backstory="You're an expert in job market analysis with a focus on US federal job listings.",
        llm="groq/llama-3.3-70b-versatile",
        verbose=True,
        max_rpm=25,
        max_retry_limit=3,
    )

def create_jd_analysis_task(agent, job_description):
    return Task(
        description=f"""
        Analyze the following USAJobs job posting and extract:
        - A summary of the role
        - Key skills required
        - Any specific qualifications or eligibility

        Job Description:
        {job_description}
        """,
        expected_output="Structured markdown summary with Qualifications, Skills, Responsibilities.",
        agent=agent
    )