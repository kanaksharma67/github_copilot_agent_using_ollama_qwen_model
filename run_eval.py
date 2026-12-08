import pathlib, shutil, subprocess, sys, tempfile, time

CASES = pathlib.Path("bench/cases")

def run_case(case: pathlib.Path) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp) / case.name
        shutil.copytree(case, work)
        task = (work / "task.txt").read_text().strip()
        (work / "task.txt").unlink()            # the agent shouldn't see it
        start = time.time()
        try:
            subprocess.run([sys.executable, "agent.py", str(work), task],
                           timeout=300, capture_output=True, text=True)
        except subprocess.TimeoutExpired:
            pass
        passed = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=work,
                                capture_output=True).returncode == 0
        return {"case": case.name, "passed": passed, "secs": round(time.time() - start)}

if __name__ == "__main__":
    results = [run_case(c) for c in sorted(CASES.iterdir()) if c.is_dir()]
    for r in results:
        print(f'{"PASS" if r["passed"] else "FAIL"}  {r["case"]:20} {r["secs"]}s')
    print(f'\n{sum(r["passed"] for r in results)}/{len(results)} passed')