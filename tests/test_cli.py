from taskpilot.cli import main

def test_cli_init_and_next(tmp_path, capsys):
    plan = tmp_path / "plan.json"
    assert main(["init", str(plan), "--project", "demo"]) == 0
    assert main(["next", str(plan), "--limit", "1"]) == 0
    out = capsys.readouterr().out
    assert "created" in out
    assert "build:" in out
