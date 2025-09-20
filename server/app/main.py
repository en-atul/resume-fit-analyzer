import os
import uuid
from fastapi import FastAPI, File, UploadFile, Form, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import io
from datetime import datetime
from app.utils import extract_text_from_pdf_bytes, ChromaDBManager
from app.langgraph_flow import build_graph
from app.agent_manager import AgentManager, AgentTask, TaskPriority, TaskStatus
from langchain_core.messages import HumanMessage

app = FastAPI(title="Resume Job Match Advisor with Multi-Agent System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GRAPH = build_graph()
agent_manager = AgentManager()
chroma_db = ChromaDBManager()

@app.get("/")
async def root():
    """API root endpoint"""
    return {"message": "Resume Match Multi-Agent System API", "docs": "/docs"}

@app.post("/match")
async def match_resume(resume: UploadFile = File(...), job_text: str = Form(...)):
    if resume.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF resumes are accepted.")
    content = await resume.read()
    try:
        resume_text = extract_text_from_pdf_bytes(content)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not parse PDF: {e}")

    initial_state = {"resume_text": resume_text, "job_text": job_text}
    result_state = GRAPH.invoke(initial_state)

    response = {
        "resume_json": result_state.get("resume_json"),
        "job_json": result_state.get("job_json"),
        "match_result": result_state.get("match_result"),
        "suggested_bullets": result_state.get("suggested_bullets"),
    }
    return JSONResponse(response)

@app.post("/match-with-agents")
async def match_resume_with_agents(resume: UploadFile = File(...), job_text: str = Form(...)):
    if resume.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF resumes are accepted.")
    
    content = await resume.read()
    try:
        resume_text = extract_text_from_pdf_bytes(content)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not parse PDF: {e}")

    workflow_id = str(uuid.uuid4())
    workflow = agent_manager.create_workflow(workflow_id, f"Resume Match - {resume.filename}")
    
    tasks = [
        AgentTask(
            id=f"{workflow_id}_task_1",
            agent_name="Resume Analyzer",
            task_type="resume_analysis",
            description="Extract skills and experience from resume",
            priority=TaskPriority.HIGH,
            status=TaskStatus.PENDING,
            created_at=datetime.now()
        ),
        AgentTask(
            id=f"{workflow_id}_task_2",
            agent_name="Job Parser",
            task_type="job_parsing",
            description="Parse job requirements and skills",
            priority=TaskPriority.HIGH,
            status=TaskStatus.PENDING,
            created_at=datetime.now()
        ),
        AgentTask(
            id=f"{workflow_id}_task_3",
            agent_name="Similarity Search Agent",
            task_type="similarity_search",
            description="Find similar resumes and jobs in database",
            priority=TaskPriority.MEDIUM,
            status=TaskStatus.PENDING,
            created_at=datetime.now()
        ),
        AgentTask(
            id=f"{workflow_id}_task_4",
            agent_name="Match Scorer",
            task_type="match_scoring",
            description="Calculate resume-job match score",
            priority=TaskPriority.CRITICAL,
            status=TaskStatus.PENDING,
            created_at=datetime.now()
        )
    ]
    
    for task in tasks:
        agent_manager.add_task(workflow_id, task)
    
    resume_id = str(uuid.uuid4())
    job_id = str(uuid.uuid4())
    
    try:
        chroma_db.store_resume(resume_id, resume_text, {"filename": resume.filename})
        chroma_db.store_job(job_id, job_text, {"workflow_id": workflow_id})
    except Exception as e:
        print(f"ChromaDB storage error: {e}")
    
    import asyncio
    asyncio.create_task(agent_manager.execute_workflow(workflow_id))
    
    return JSONResponse({
        "workflow_id": workflow_id,
        "message": "Multi-agent analysis started",
        "tasks_created": len(tasks),
        "resume_id": resume_id,
        "job_id": job_id
    })

@app.get("/workflow-status/{workflow_id}")
async def get_workflow_status(workflow_id: str):
    status = agent_manager.get_workflow_status(workflow_id)
    if not status:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return JSONResponse(status)

@app.get("/workflow-status")
async def get_all_workflows():
    return JSONResponse(agent_manager.get_all_workflows_status())

@app.get("/task-queue-status")
async def get_task_queue_status():
    return JSONResponse(agent_manager.get_task_queue_status())

@app.get("/chroma-stats")
async def get_chroma_stats():
    try:
        stats = chroma_db.get_collection_stats()
        return JSONResponse(stats)
    except Exception as e:
        return JSONResponse({"error": str(e)})
