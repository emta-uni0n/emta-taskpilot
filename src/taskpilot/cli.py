"""Command-line interface for taskpilot."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from .models import Task, TaskPlan, TaskPilotError, load_plan, save_plan
from .planner import next_tasks, summarize_plan

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="taskpilot", description="Plan and prioritize small project task runs.")
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="create a starter task plan")
    init.add_argument("path", type=Path)
    init.add_argument("--project", default="demo")
    upcoming = sub.add_parser("next", help="show the next actionable tasks")
    upcoming.add_argument("path", type=Path)
    upcoming.add_argument("--limit", type=int, default=3)
    upcoming.add_argument("--json", action="store_true")
    summary = sub.add_parser("summary", help="summarize task statuses")
    summary.add_argument("path", type=Path)
    summary.add_argument("--json", action="store_true")
    return parser

def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "init":
            return _init(args.path, args.project)
        if args.command == "next":
            return _next(args.path, args.limit, args.json)
        if args.command == "summary":
            return _summary(args.path, args.json)
    except (OSError, json.JSONDecodeError, TaskPilotError) as exc:
        print(f"taskpilot: {exc}", file=sys.stderr)
        return 1
    return 2

def _init(path: Path, project: str) -> int:
    plan = TaskPlan(project, (Task("scope", "Define project scope", "done", 1), Task("build", "Build first useful slice", "todo", 2, depends_on=("scope",)), Task("ship", "Prepare release notes", "todo", 4, depends_on=("build",))))
    save_plan(plan, path)
    print(f"created {path}")
    return 0

def _next(path: Path, limit: int, as_json: bool) -> int:
    tasks = next_tasks(load_plan(path), limit)
    if as_json:
        print(json.dumps([task.to_dict() for task in tasks], indent=2))
    else:
        for task in tasks:
            print(f"{task.id}: {task.title} (p{task.priority})")
    return 0

def _summary(path: Path, as_json: bool) -> int:
    summary = summarize_plan(load_plan(path))
    print(json.dumps(summary, indent=2) if as_json else " ".join(f"{key}={value}" for key, value in summary.items()))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
