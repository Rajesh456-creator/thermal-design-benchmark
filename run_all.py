"""Rebuild every answer key, run every validation, then grade all example submissions. Exit code != 0 on any failure."""
import pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent
fail = 0
for task in sorted(ROOT.glob("task_*")):
    print(f"\n===== {task.name} =====")
    for script in ("solution.py", "validate.py"):
        r = subprocess.run([sys.executable, script], cwd=task / "reference", capture_output=True, text=True)
        print(r.stdout[-1500:] if script == "validate.py" else f"[{script}] exit={r.returncode}")
        if r.returncode: print(r.stderr[-1500:]); fail += 1
r = subprocess.run([sys.executable, "-m", "pytest", "-q", str(ROOT / "tests")]); fail += bool(r.returncode)
sys.exit(1 if fail else 0)
