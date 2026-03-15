from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import date
from enum import Enum


class Priority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Status(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"


class ActionItem(BaseModel):
    id: str
    description: str
    owner: str
    deadline: Optional[date] = None
    priority: Priority
    status: Status = Status.PENDING
    dependencies: List[str] = []
    metadata: Dict[str, Any] = {}


class WorkflowNode(BaseModel):
    id: str
    label: str
    type: str = "action"
    data: Dict[str, Any] = {}


class WorkflowEdge(BaseModel):
    source: str
    target: str
    type: str = "depends_on"
    label: Optional[str] = None


class WorkflowDiagram(BaseModel):
    nodes: List[WorkflowNode]
    edges: List[WorkflowEdge]


class Risk(BaseModel):
    id: str
    description: str
    severity: Priority
    related_actions: List[str] = []
    mitigation: Optional[str] = None


class Blocker(BaseModel):
    id: str
    description: str
    affected_actions: List[str] = []
    resolution_needed: str


class StakeholderSummary(BaseModel):
    stakeholder_name: str
    role: str
    relevant_actions: List[str]
    summary: str
    key_points: List[str]


class DocumentAnalysisResult(BaseModel):
    document_id: str
    document_name: str
    processed_at: str
    action_items: List[ActionItem]
    workflow: WorkflowDiagram
    risks: List[Risk]
    blockers: List[Blocker]
    summaries: List[StakeholderSummary]
    metadata: Dict[str, Any] = {}


class UploadResponse(BaseModel):
    document_id: str
    filename: str
    status: str
    message: str
