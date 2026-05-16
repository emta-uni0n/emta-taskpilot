# emta-taskpilot

`emta-taskpilot` is a focused CLI and Python package for planning small project task runs. It keeps tasks, priorities, tags, and dependencies in a reviewable JSON file.

## Features

- Create starter task plans
- Validate task status, priority, and dependencies
- Select the next actionable tasks
- Summarize project status for scripts or CI

## Install

```bash
python -m pip install -e ".[dev]"
```

## Usage

```bash
taskpilot init plan.json --project launch
taskpilot next examples/plan.json --limit 2
taskpilot summary examples/plan.json --json
```

## Development

```bash
python -m pytest
python -m ruff check .
```

## License

MIT
