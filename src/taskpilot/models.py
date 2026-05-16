"""Task planning models and JSON storage."""
from __future__ import annotations
from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any

VALID_STATUS = {"todo", "doing", "blocked", "done"}

class TaskPilotError(ValueError):
    """Raised when a task plan is invalid."""

@dataclass(frozen=True)
class Task:
    id: str
    title: str
    status: str = "todo"
    priority: int = 3
    tags: tuple[str, ...] = field(default_factory=tuple)
    depends_on: tuple[str, ...] = field(default_factory=tuple)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Task":
        task = cls(
            id=str(data["id"]),
            title=str(data["title"]),
            status=str(data.get("status", "todo")),
            priority=int(data.get("priority", 3)),
            tags=tuple(str(tag) for tag in data.get("tags", [])),
            depends_on=tuple(str(dep) for dep in data.get("depends_on", [])),
        )
        task.validate()
        return task

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "title": self.title, "status": self.status, "priority": self.priority, "tags": list(self.tags), "depends_on": list(self.depends_on)}

    def validate(self) -> None:
        if self.status not in VALID_STATUS:
            raise TaskPilotError(f"invalid status for {self.id}: {self.status}")
        if not 1 <= self.priority <= 5:
            raise TaskPilotError(f"priority must be between 1 and 5 for {self.id}")

@dataclass(frozen=True)
class TaskPlan:
    project: str
    tasks: tuple[Task, ...]
    version: str = "0.1.0"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TaskPlan":
        plan = cls(str(data["project"]), tuple(Task.from_dict(item) for item in data.get("tasks", [])), str(data.get("version", "0.1.0")))
        plan.validate()
        return plan

    def to_dict(self) -> dict[str, Any]:
        return {"project": self.project, "version": self.version, "tasks": [task.to_dict() for task in self.tasks]}

    def validate(self) -> None:
        ids = {task.id for task in self.tasks}
        if len(ids) != len(self.tasks):
            raise TaskPilotError("task ids must be unique")
        for task in self.tasks:
            missing = set(task.depends_on) - ids
            if missing:
                raise TaskPilotError(f"{task.id} depends on unknown task(s): {', '.join(sorted(missing))}")

def load_plan(path: str | Path) -> TaskPlan:
    with Path(path).open("r", encoding="utf-8") as handle:
        return TaskPlan.from_dict(json.load(handle))

def save_plan(plan: TaskPlan, path: str | Path) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as handle:
        json.dump(plan.to_dict(), handle, indent=2, sort_keys=True)
        handle.write("\n")
