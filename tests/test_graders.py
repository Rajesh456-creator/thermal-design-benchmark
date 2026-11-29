"""Every grader must accept its 'good' submission and reject every 'bad_*' submission."""
import importlib.util, json, pathlib, pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TASKS = sorted(p for p in ROOT.glob("task_*") if p.is_dir())

def load_grader(task):
    import sys
    for m in [k for k in sys.modules if k == "model"]: del sys.modules[m]   # each task has its own model.py
    spec = importlib.util.spec_from_file_location(f"grade_{task.name}", task / "grader" / "grade.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

@pytest.mark.parametrize("task", TASKS, ids=lambda t: t.name)
def test_good_passes_bad_fails(task):
    g = load_grader(task); key = json.loads((task / "answer_key.json").read_text())
    for f in sorted((task / "submissions").glob("*.json")):
        res = g.grade(json.loads(f.read_text()), key)
        if f.stem == "good":
            assert res["passed"], f"{task.name}/{f.name} should pass: {res['checks']}"
        else:
            assert not res["passed"], f"{task.name}/{f.name} should FAIL but passed"


@pytest.mark.parametrize("task", TASKS, ids=lambda t: t.name)
def test_cli_runs_and_prints_json(task):
    """The command-line entry point must work (catches JSON-serialisation bugs that grade() alone misses)."""
    import subprocess, sys
    r = subprocess.run([sys.executable, str(task / "grader" / "grade.py"), str(task / "submissions" / "good.json")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout)["passed"] is True
