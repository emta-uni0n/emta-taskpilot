import pytest
from taskpilot.models import Task, TaskPlan, TaskPilotError
from taskpilot.planner import next_tasks, summarize_plan

def test_next_tasks_respects_dependencies_and_priority():
    plan = TaskPlan("demo", (Task("a", "A", "done", 1), Task("b", "B", "todo", 3, depends_on=("a",)), Task("c", "C", "todo", 1)))
    assert [task.id for task in next_tasks(plan)] == ["c", "b"]

def test_summary_counts_statuses():
    plan = TaskPlan("demo", (Task("a", "A", "done"), Task("b", "B", "blocked")))
    assert summarize_plan(plan)["done"] == 1
    assert summarize_plan(plan)["blocked"] == 1

def test_plan_rejects_unknown_dependency():
    with pytest.raises(TaskPilotError):
        TaskPlan("demo", (Task("a", "A", depends_on=("missing",)),)).validate()
