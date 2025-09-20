from langchain.prompts import PromptTemplate
from langchain_openai import ChatOpenAI
from langchain.chains import LLMChain

RESUME_ANALYZER_PROMPT = PromptTemplate(
    input_variables=["resume_text"],
    template="""
You are a resume parser. Given the resume text, extract:
- key_skills (comma-separated)
- top_job_titles (comma-separated)
- total_experience_years (estimate)
- notable_achievements (3 bullets)
Return JSON only with keys: key_skills, top_job_titles, total_experience_years, notable_achievements
Resume text:
{resume_text}
"""
)

JOB_PARSER_PROMPT = PromptTemplate(
    input_variables=["job_text"],
    template="""
You are a job description parser. From the job description produce JSON with:
- required_skills (comma-separated)
- preferred_experience_years (e.g., 3-5)
- role_level (entry/mid/senior/lead)
- responsibilities (3 bullets)
Return JSON only.
Job description:
{job_text}
"""
)

MATCH_PROMPT = PromptTemplate(
    input_variables=["resume_json", "job_json"],
    template="""
You are an assistant that scores how well a candidate (resume) matches a job.
Inputs are JSON strings:
Resume: {resume_json}
Job: {job_json}

Produce JSON with:
- match_score: integer 0-100
- matched_skills: list of skills (intersect resume and job)
- missing_skills: list of job skills not in resume
- strengths: 2-sentence summary
- recommendation: 1-line action the candidate should take (e.g., highlight X, add Y)

Return JSON only.
"""
)

REWRITE_PROMPT = PromptTemplate(
    input_variables=["resume_text", "job_json"],
    template="""
You are an expert resume writer. Given the candidate resume text and the job JSON, produce 3 targeted bullet points that the candidate can add or replace to better match the job. Make them concise, measurable, and use strong action verbs. Return JSON: {"suggested_bullets": ["...","...","..."]}.
Resume:
{resume_text}
Job JSON:
{job_json}
"""
)


def make_llm(llm_model="gpt-4o-mini", temperature=0.0):
    return ChatOpenAI(model_name=llm_model, temperature=temperature)
