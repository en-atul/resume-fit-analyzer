from langgraph.graph import StateGraph, START
from typing_extensions import TypedDict, Annotated
from langchain_core.messages import HumanMessage, AIMessage
from typing import List, Dict, Any
from app.agents import RESUME_ANALYZER_PROMPT, JOB_PARSER_PROMPT, MATCH_PROMPT, REWRITE_PROMPT, make_llm
from langchain.chains import LLMChain
import json

class State(TypedDict):
    resume_text: str
    job_text: str
    resume_json: Dict[str, Any]
    job_json: Dict[str, Any]
    match_result: Dict[str, Any]
    suggested_bullets: List[str]

def analyze_resume(state: State):
    resume_text = state.get("resume_text", "")
    if not resume_text:
        return {}
    llm = make_llm()
    chain = LLMChain(llm=llm, prompt=RESUME_ANALYZER_PROMPT)
    resp = chain.run({"resume_text": resume_text})
    try:
        parsed = json.loads(resp)
    except Exception:
        parsed = {"key_skills": [], "top_job_titles": [], "total_experience_years": "0", "notable_achievements": []}
    return {"resume_json": parsed}

def parse_job(state: State):
    job_text = state.get("job_text", "")
    if not job_text:
        return {}
    llm = make_llm()
    chain = LLMChain(llm=llm, prompt=JOB_PARSER_PROMPT)
    resp = chain.run({"job_text": job_text})
    try:
        parsed = json.loads(resp)
    except Exception:
        parsed = {"required_skills": [], "preferred_experience_years": "", "role_level": "", "responsibilities": []}
    return {"job_json": parsed}

def compute_match(state: State):
    resume_json = state.get("resume_json", {})
    job_json = state.get("job_json", {})
    if not resume_json or not job_json:
        return {}
    llm = make_llm()
    chain = LLMChain(llm=llm, prompt=MATCH_PROMPT)
    resp = chain.run({"resume_json": json.dumps(resume_json), "job_json": json.dumps(job_json)})
    try:
        parsed = json.loads(resp)
    except Exception:
        parsed = {"match_score": 0, "matched_skills": [], "missing_skills": [], "strengths": "", "recommendation": ""}
    return {"match_result": parsed}

def suggest_bullets(state: State):
    resume_text = state.get("resume_text", "")
    job_json = state.get("job_json", {})
    if not resume_text or not job_json:
        return {}
    llm = make_llm()
    chain = LLMChain(llm=llm, prompt=REWRITE_PROMPT)
    resp = chain.run({"resume_text": resume_text, "job_json": json.dumps(job_json)})
    try:
        parsed = json.loads(resp)
        bullets = parsed.get("suggested_bullets", [])
    except Exception:
        bullets = []
    return {"suggested_bullets": bullets}

def build_graph():
    builder = StateGraph(State)
    builder.add_node(analyze_resume)
    builder.add_node(parse_job)
    builder.add_node(compute_match)
    builder.add_node(suggest_bullets)

    builder.add_edge(START, "analyze_resume")
    builder.add_edge(START, "parse_job")
    builder.add_edge("analyze_resume", "compute_match")
    builder.add_edge("parse_job", "compute_match")
    builder.add_edge("compute_match", "suggest_bullets")

    graph = builder.set_entry_point("analyze_resume").compile()
    return graph
