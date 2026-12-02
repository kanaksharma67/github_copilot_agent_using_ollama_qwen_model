import sys, pathlib, subprocess, json, ollama

MODEL = "qwen3:8b"
REPO = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "playground").resolve()
IGNORE = {".git", "__pycache__", ".pytest_cache", "venv", ".venv", "node_modules"}

def _safe(path: str) -> pathlib.Path:
    p = (REPO / path).resolve()
    if REPO not in p.parents and p != REPO:
        raise ValueError("path escapes repo")
    return p

def list_files(path: str = ".") -> str:
    """List files in the repo (relative to repo root)."""
    base = _safe(path)
    out = [p.relative_to(REPO).as_posix() for p in base.rglob("*")
           if p.is_file() and not IGNORE & set(p.relative_to(REPO).parts)]
    return "\n".join(out[:200])

def read_file(path: str) -> str:
    """Read a file from the repo with line numbers."""
    lines = _safe(path).read_text().splitlines()
    return "\n".join(f"{i+1}: {l}" for i, l in enumerate(lines))[:8000]

def replace_in_file(path: str, old: str, new: str) -> str:
    """Replace one exact occurrence of `old` with `new` in a file."""
    p = _safe(path)
    text = p.read_text()
    if text.count(old) != 1:
        return f"ERROR: `old` must match exactly once, found {text.count(old)}"
    p.write_text(text.replace(old, new))
    return "ok"

def verify() -> tuple[bool, str]:
    """Run pytest; return (passed, output). Used by the tool AND the final gate."""
    r = subprocess.run([sys.executable, "-m", "pytest", "-x", "-q"], cwd=REPO,
                       capture_output=True, text=True, timeout=60)
    return r.returncode == 0, (r.stdout + r.stderr)[-3000:]

def run_tests() -> str:
    """Run pytest in the repo and return the output."""
    return verify()[1]

TOOLS = {f.__name__: f for f in [list_files, read_file, replace_in_file, run_tests]}

SYSTEM = """You are a coding agent fixing a bug in a repo.
Process: 1) look at files, 2) run the tests to see failures, 3) read the relevant code
and the failing test file, 4) make the smallest fix with replace_in_file,
5) run tests again, 6) when tests pass, reply with a short summary.
Never guess file contents; read them first. Only change what is needed for the task.
Your first action must be a tool call. Never reply with an empty message."""

def run_agent(task: str, max_steps: int = 15):
    _, out = verify()                       # grounding: attach real test output up front
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"{task}\n\nCurrent test output:\n{out}"}]

    for step in range(max_steps):
        resp = ollama.chat(model=MODEL, messages=messages,
                           tools=list(TOOLS.values()),
                           options={"num_ctx": 8192, "temperature": 0.2})
        msg = resp.message
        messages.append(msg)

        if msg.content:
            print(f"\n[{step}] SAY: {msg.content[:300]}")

        # Case 1: model made no tool call -> it thinks it is done (or returned nothing)
        if not msg.tool_calls:
            if not (msg.content or "").strip():
                print(f"[{step}] EMPTY REPLY thinking={str(getattr(msg, 'thinking', ''))[:200]!r}")
                messages.append({"role": "user",
                    "content": "You returned nothing. Call run_tests, then fix what fails."})
                continue
            ok, out = verify()              # YOUR code decides, not the model
            if ok:
                return msg.content
            print(f"[{step}] VERIFY FAILED, sending back to agent")
            messages.append({"role": "user",
                "content": f"Independent check: tests still FAIL.\n{out}\nKeep working."})
            continue

        # Case 2: model asked for tools -> run them and feed results back
        for call in msg.tool_calls:
            name, args = call.function.name, call.function.arguments
            try:
                result = TOOLS[name](**args)
            except Exception as e:
                result = f"ERROR: {type(e).__name__}: {e}"
            print(f"[{step}] CALL {name}({json.dumps(args)[:120]}) -> {str(result)[:150]!r}")
            messages.append({"role": "tool", "tool_name": name, "content": str(result)})

    return "STOPPED: hit max_steps"

if __name__ == "__main__":
    task = sys.argv[2] if len(sys.argv) > 2 else "Tests are failing. Find and fix the bugs."
    print(run_agent(task))