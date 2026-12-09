from invoke import task


@task(help={"file": "Read sample.txt instead of stdin."})
def sample(c, file=False):
    """Run puzzle.py against stdin (or sample.txt with -f) in the current directory."""
    if file:
        c.run("python puzzle.py sample.txt", pty=True)
        return
    import io
    import sys

    data = sys.stdin.read()
    c.run("python puzzle.py", in_stream=io.StringIO(data))


@task
def puzzle(c):
    """Run puzzle.py against puzzle_input.txt in the current directory."""
    c.run("python puzzle.py puzzle_input.txt", pty=True)


@task
def test(c):
    """Run pytest in the current directory."""
    c.run("pytest", pty=True)


SAVE_TARGETS = {
    "sample": "sample.txt",
    "input": "puzzle_input.txt",
}


@task
def save(c, target, force=False):
    """Read stdin and save it as sample.txt (sample) or puzzle_input.txt (input)."""
    import sys
    from pathlib import Path

    if target not in SAVE_TARGETS:
        sys.exit(f"Unknown target: {target} (choose from {', '.join(SAVE_TARGETS)})")
    path = Path(SAVE_TARGETS[target])
    if path.exists() and path.stat().st_size > 0 and not force:
        sys.exit(f"Warning: {path} already exists and is not empty. Use --force to overwrite.")
    path.write_text(sys.stdin.read())
    print(f"Saved {path}")


TEMPLATE_FILES = ["puzzle.py", "puzzle_test.py"]


@task
def create(c, day):
    """Create a directory for the day (e.g. 2026_01) and copy the template files."""
    import shutil
    import sys
    from pathlib import Path

    root = Path(__file__).parent
    target = root / day
    if target.exists():
        sys.exit(f"{target} already exists.")
    target.mkdir()
    for name in TEMPLATE_FILES:
        shutil.copy(root / name, target / name)
    print(f"Created {target}")
