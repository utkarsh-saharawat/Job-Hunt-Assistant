from crewai import Crew, Process
from utils import config  # noqa: F401 - importing this loads .env (GROQ_API_KEY, etc.) before agents are created

# --- Workaround for CrewAI bug #5886 -----------------------------------------
# CrewAI injects a `cache_breakpoint` field into every message for Anthropic's
# prompt-caching feature, but only the Anthropic provider strips it before
# sending. Non-Anthropic providers (Groq, OpenAI-compatible, etc.) reject the
# request outright with: "property 'cache_breakpoint' is unsupported".
# Fix: https://github.com/crewAIInc/crewAI/issues/5886 - remove once CrewAI
# ships an official fix upstream.
import crewai.llms.cache as _crewai_cache
_crewai_cache.mark_cache_breakpoint = lambda msg: msg
# ------------------------------------------------------------------------------

from agents.jd_analyst import get_jd_analyst_agent, create_jd_analysis_task
from agents.resume_cl_agent import get_resume_cl_agent, create_resume_cl_task
from agents.messaging_agent import get_messaging_agent, create_messaging_task
from usajobs_api import fetch_usajobs
from utils.tracking import log_application, save_cover_letter_file


def load_resume(path="data/sample_resume.txt"):
    with open(path, "r") as file:
        return file.read()


def extract_between_markers(text, start, end=None):
    try:
        start_idx = text.index(start) + len(start)
        end_idx = text.index(end, start_idx) if end else len(text)
        return text[start_idx:end_idx].strip()
    except ValueError:
        return "Not found"


def run_pipeline(job_data, resume_text, user_bio):
    job_summary = job_data.get('UserArea', {}).get('Details', {}).get('JobSummary', "")
    agency_name = job_data.get('OrganizationName', 'Unknown Agency')
    job_title = job_data.get('PositionTitle', 'Unknown Position')

    # Initialize agents
    jd_agent = get_jd_analyst_agent()
    resume_agent = get_resume_cl_agent()
    message_agent = get_messaging_agent()

    # Create tasks
    jd_task = create_jd_analysis_task(jd_agent, job_summary)
    resume_task = create_resume_cl_task(resume_agent, job_summary, resume_text)
    message_task = create_messaging_task(message_agent, job_summary, agency_name, user_bio)

    # Run crew
    # max_rpm caps the WHOLE crew (all 3 agents combined). Groq's free tier allows
    # 30 requests/minute, so 20 leaves comfortable headroom for retries.
    crew = Crew(
        agents=[jd_agent, resume_agent, message_agent],
        tasks=[jd_task, resume_task, message_task],
        process=Process.sequential,
        max_rpm=20,
    )

    try:
        result = crew.kickoff()
    except Exception as e:
        # Groq rate/quota errors surface here as a RateLimitError from litellm.
        error_text = str(e)
        if "rate_limit" in error_text.lower() or "429" in error_text or "RateLimitError" in error_text:
            friendly_msg = (
                "Groq API rate limit or daily quota was hit while running this pipeline. "
                "Free tier allows 30 requests/minute and 1,000 requests/day for "
                "llama-3.3-70b-versatile. Wait a bit and try again, or check your usage at "
                "https://console.groq.com/settings/limits. Original error: " + error_text
            )
        else:
            friendly_msg = f"Pipeline failed: {error_text}"
        print(f"\n=== PIPELINE ERROR ===\n{friendly_msg}")
        raise RuntimeError(friendly_msg) from e

    # Extract outputs
    resume_output = str(resume_task.output)
    resume_summary = extract_between_markers(resume_output, "<<RESUME_SUMMARY>>", "<<COVER_LETTER>>")
    cover_letter = extract_between_markers(resume_output, "<<COVER_LETTER>>")

    # Save results
    log_application(job_title, agency_name, resume_summary)
    save_cover_letter_file(job_title, cover_letter)

    print("\n=== FINAL OUTPUT ===\n")
    print(result)

    return result


# ✅ MAIN EXECUTION
if __name__ == "__main__":
    job_posts = fetch_usajobs("business analyst", location="New York")

    if not job_posts:
        print("No job posts found.")
    else:
        job_data = job_posts[0].get('MatchedObjectDescriptor', {})
        resume_text = load_resume()
        user_bio = "I'm a data professional passionate about public service."

        run_pipeline(job_data, resume_text, user_bio)