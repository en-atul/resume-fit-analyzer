from typing import Dict, List, Any, Optional
from datetime import datetime
import asyncio
import json
from enum import Enum
from dataclasses import dataclass, asdict
from app.utils import ChromaDBManager

class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

class TaskPriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

@dataclass
class AgentTask:
    id: str
    agent_name: str
    task_type: str
    description: str
    priority: TaskPriority
    status: TaskStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    dependencies: List[str] = None
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []

@dataclass
class AgentWorkflow:
    id: str
    name: str
    tasks: List[AgentTask]
    created_at: datetime
    status: TaskStatus
    progress: float = 0.0

class AgentManager:
    def __init__(self):
        self.chroma_db = ChromaDBManager()
        self.active_workflows: Dict[str, AgentWorkflow] = {}
        self.task_queue: List[AgentTask] = []
        self.completed_tasks: List[AgentTask] = []
        
    def create_workflow(self, workflow_id: str, name: str) -> AgentWorkflow:
        """Create a new agent workflow"""
        workflow = AgentWorkflow(
            id=workflow_id,
            name=name,
            tasks=[],
            created_at=datetime.now(),
            status=TaskStatus.PENDING
        )
        self.active_workflows[workflow_id] = workflow
        return workflow
    
    def add_task(self, workflow_id: str, task: AgentTask) -> None:
        """Add a task to a workflow"""
        if workflow_id in self.active_workflows:
            self.active_workflows[workflow_id].tasks.append(task)
            self.task_queue.append(task)
            self.task_queue.sort(key=lambda t: t.priority.value, reverse=True)
    
    def get_workflow_status(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        """Get current status of a workflow"""
        if workflow_id not in self.active_workflows:
            return None
            
        workflow = self.active_workflows[workflow_id]
        total_tasks = len(workflow.tasks)
        completed_tasks = sum(1 for task in workflow.tasks if task.status == TaskStatus.COMPLETED)
        
        progress = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        
        return {
            "workflow_id": workflow_id,
            "name": workflow.name,
            "status": workflow.status.value,
            "progress": progress,
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "tasks": [asdict(task) for task in workflow.tasks]
        }
    
    def get_all_workflows_status(self) -> List[Dict[str, Any]]:
        """Get status of all workflows"""
        return [self.get_workflow_status(wid) for wid in self.active_workflows.keys()]
    
    def get_task_queue_status(self) -> Dict[str, Any]:
        """Get current task queue status"""
        return {
            "queue_length": len(self.task_queue),
            "pending_tasks": len([t for t in self.task_queue if t.status == TaskStatus.PENDING]),
            "in_progress_tasks": len([t for t in self.task_queue if t.status == TaskStatus.IN_PROGRESS]),
            "tasks": [asdict(task) for task in self.task_queue[:10]]
        }
    
    async def execute_workflow(self, workflow_id: str) -> Dict[str, Any]:
        """Execute a workflow with task prioritization"""
        if workflow_id not in self.active_workflows:
            raise ValueError(f"Workflow {workflow_id} not found")
        
        workflow = self.active_workflows[workflow_id]
        workflow.status = TaskStatus.IN_PROGRESS
        
        for task in sorted(workflow.tasks, key=lambda t: t.priority.value, reverse=True):
            if task.status == TaskStatus.PENDING:
                await self._execute_task(task)
        
        all_completed = all(task.status in [TaskStatus.COMPLETED, TaskStatus.FAILED] 
                          for task in workflow.tasks)
        
        if all_completed:
            workflow.status = TaskStatus.COMPLETED
            workflow.progress = 100.0
        
        return self.get_workflow_status(workflow_id)
    
    async def _execute_task(self, task: AgentTask) -> None:
        """Execute a single task"""
        task.status = TaskStatus.IN_PROGRESS
        task.started_at = datetime.now()
        
        try:
            if task.task_type == "resume_analysis":
                result = await self._analyze_resume(task)
            elif task.task_type == "job_parsing":
                result = await self._parse_job(task)
            elif task.task_type == "similarity_search":
                result = await self._search_similarity(task)
            elif task.task_type == "match_scoring":
                result = await self._score_match(task)
            else:
                result = {"message": f"Task {task.task_type} completed"}
            
            task.result = result
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now()
            
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error = str(e)
            task.completed_at = datetime.now()
    
    async def _analyze_resume(self, task: AgentTask) -> Dict[str, Any]:
        """Analyze resume task"""
        await asyncio.sleep(1)
        return {
            "task_type": "resume_analysis",
            "status": "completed",
            "skills_extracted": ["Python", "FastAPI", "Machine Learning"],
            "experience_years": 5
        }
    
    async def _parse_job(self, task: AgentTask) -> Dict[str, Any]:
        """Parse job description task"""
        await asyncio.sleep(0.8)
        return {
            "task_type": "job_parsing",
            "status": "completed",
            "required_skills": ["Python", "FastAPI", "Docker"],
            "experience_required": "3-5 years"
        }
    
    async def _search_similarity(self, task: AgentTask) -> Dict[str, Any]:
        """Search for similar resumes/jobs task"""
        await asyncio.sleep(1.2)
        return {
            "task_type": "similarity_search",
            "status": "completed",
            "similar_resumes_found": 3,
            "similar_jobs_found": 2
        }
    
    async def _score_match(self, task: AgentTask) -> Dict[str, Any]:
        """Score resume-job match task"""
        await asyncio.sleep(1.5)
        return {
            "task_type": "match_scoring",
            "status": "completed",
            "match_score": 85,
            "matched_skills": ["Python", "FastAPI"],
            "missing_skills": ["Docker"]
        }
