from invoke import task


@task
def sample(c):
    """Run puzzle.py against sample.txt in the current directory."""
    c.run("python puzzle.py sample.txt", pty=True)


@task
def puzzle(c):
    """Run puzzle.py against puzzle_input.txt in the current directory."""
    c.run("python puzzle.py puzzle_input.txt", pty=True)


@task
def test(c):
    """Run pytest in the current directory."""
    c.run("pytest", pty=True)
