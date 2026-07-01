"""지휘 에이전트 - 작업 분배 및 오케스트레이션"""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
    NEEDS_APPROVAL = "needs_approval"
    CANCELLED = "cancelled"


class TaskType(str, Enum):
    RESEARCH = "research"
    WRITE = "write"
    REVIEW = "review"
    OPERATE = "operate"
    ANALYZE = "analyze"


@dataclass
class Task:
    id: str
    type: TaskType
    title: str
    params: Dict[str, Any] = field(default_factory=dict)
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[str] = None
    error: Optional[str] = None
    needs_approval: bool = False
    created_at: str = field(default_factory=lambda: time.strftime("%Y-%m-%d %H:%M:%S"))
    log: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "type": self.type,
            "title": self.title,
            "params": self.params,
            "status": self.status.value,
            "result": self.result,
            "error": self.error,
            "needs_approval": self.needs_approval,
            "created_at": self.created_at,
            "log": self.log,
        }


class Orchestrator:
    def __init__(self) -> None:
        self.tasks: Dict[str, Task] = {}
        self.task_counter = 0

    def submit(self, task_type: str, title: str, params: Optional[Dict[str, Any]] = None, auto_approve: bool = False) -> Task:
        self.task_counter += 1
        task = Task(
            id=f"task_{self.task_counter:04d}",
            type=TaskType(task_type),
            title=title,
            params=params or {},
            needs_approval=auto_approve,
        )
        self.tasks[task.id] = task
        task.log.append(f"작업 생성: {title}")
        return task

    def run(self, task: Task) -> Task:
        task.status = TaskStatus.RUNNING
        task.log.append("실행 시작")
        try:
            if task.type == TaskType.RESEARCH:
                result = self._run_research(task)
            elif task.type == TaskType.WRITE:
                result = self._run_write(task)
            elif task.type == TaskType.REVIEW:
                result = self._run_review(task)
            elif task.type == TaskType.OPERATE:
                result = self._run_operate(task)
            elif task.type == TaskType.ANALYZE:
                result = self._run_analyze(task)
            else:
                result = f"지원하지 않는 작업 유형: {task.type}"

            task.result = result
            task.status = TaskStatus.NEEDS_APPROVAL if task.needs_approval else TaskStatus.DONE
            task.log.append(f"실행 완료: {task.status.value}")
        except Exception as e:
            task.error = str(e)
            task.status = TaskStatus.FAILED
            task.log.append(f"실행 실패: {e}")
        return task

    def _run_research(self, task: Task) -> str:
        from src.agents.research_agent import research
        return research(task.params)

    def _run_write(self, task: Task) -> str:
        from src.agents.writer_agent import write_content
        return write_content(task.params)

    def _run_review(self, task: Task) -> str:
        from src.agents.reviewer_agent import review
        return review(task.params)

    def _run_operate(self, task: Task) -> str:
        from src.agents.operate_agent import operate
        return operate(task.params)

    def _run_analyze(self, task: Task) -> str:
        from src.agents.analyze_agent import analyze
        return analyze(task.params)

    def list_tasks(self) -> List[Dict[str, Any]]:
        return [t.to_dict() for t in self.tasks.values()]

    def get_task(self, task_id: str) -> Optional[Task]:
        return self.tasks.get(task_id)

    def approve(self, task_id: str) -> Optional[Task]:
        task = self.tasks.get(task_id)
        if task and task.status == TaskStatus.NEEDS_APPROVAL:
            task.status = TaskStatus.DONE
            task.log.append("사용자 승인 완료")
            return task
        return None

    def cancel(self, task_id: str) -> Optional[Task]:
        task = self.tasks.get(task_id)
        if task and task.status in (TaskStatus.PENDING, TaskStatus.NEEDS_APPROVAL):
            task.status = TaskStatus.CANCELLED
            task.log.append("사용자 취소")
            return task
        return None
