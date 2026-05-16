"""Planning helpers for selecting actionable tasks."""
from __future__ import annotations
from collections import Counter
from .models import Task, TaskPlan

def next_tasks(plan: TaskPlan, limit: int = 3) -> list[Task]:
    done = {task.id for task in plan.tasks if task.status == "done"}
    candidates = [task for task in plan.tasks if task.status == "todo" and all(dep in done for dep in task.depends_on)]
    return sorted(candidates, key=lambda task: (task.priority, task.id))[:limit]

def summarize_plan(plan: TaskPlan) -> dict[str, int]:
    counts = Counter(task.status for task in plan.tasks)
    return {status: counts.get(status, 0) for status in ["todo", "doing", "blocked", "done"]}
