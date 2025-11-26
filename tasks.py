import io
import os
import re
import sys
from glob import glob

from invoke import task

DOCS_PORT = os.environ.get("DOCS_PORT", 8000)
#: branch prefixes for which some checks are skipped
SPECIAL_BRANCHES = ("master", "develop", "release")


@task
def clean(c):
    """Remove artifacts and binary files."""
    patterns = [
        "*.pyc",
        "**/*.pyc",
        "__pycache__",
        "**/__pycache__",
        "build",
        "dist",
        "*.egg-info",
        ".coverage",
        ".tox",
        ".pytest_cache"
    ]
    
    for pattern in patterns:
        for path in glob(pattern, recursive=True):
            if os.path.isdir(path):
                c.run(f"rm -rf {path}")
            else:
                c.run(f"rm -f {path}")


@task
def lint(c):
    """Run linting tox environments."""
    c.run("tox -eruff,isort,black,pypi-description")


@task  # NOQA
def format(c):
    """Run code formatting tasks."""
    c.run("black .")
    c.run("isort .")


@task
def towncrier_check(c):
    """Check towncrier files."""
    c.run("towncrier --draft --version preview --yes")


@task
def test(c):
    """Run test in local environment."""
    c.run("python setup.py test")


@task
def test_all(c):
    """Run all tox environments."""
    c.run("tox")


@task
def coverage(c):
    """Run test with coverage in local environment."""
    c.run("coverage erase")
    c.run("report -m")
    c.run("run setup.py test")


@task
def tag_release(c, level, new_version=""):
    """Tag release version."""
    if new_version:
        new_version = f" --new-version {new_version}"
    c.run(f"bump-my-version bump {level}{new_version}")


@task
def tag_dev(c, level, new_version=""):
    """Tag development version."""
    if new_version:
        new_version = f" --new-version {new_version}"
    elif level == "release":
        c.run("bump-my-version bump patch --no-commit")
        level = "relver"
    c.run(f"bump-my-version bump {level} --message='Bump develop version [ci skip]' {new_version} --allow-dirty")


@task(pre=[clean])
def docbuild(c):
    """Build documentation."""
    os.chdir("docs")
    build_dir = os.environ.get("BUILD_DIR", "_build/html")
    c.run("python -msphinx -W -b html -d _build/doctrees . %s" % build_dir)


@task(docbuild)
def docserve(c):
    """Serve docs at http://localhost:$DOCS_PORT/ (default port is 8000)."""
    from livereload import Server

    server = Server()
    server.watch("docs/conf.py", lambda: docbuild(c))
    server.watch("CONTRIBUTING.rst", lambda: docbuild(c))
    server.watch("docs/*.rst", lambda: docbuild(c))
    server.serve(port=DOCS_PORT, root="_build/html")


@task
def deb(c):
    """Build debian package."""
    c.run("debuild -us -uc -b")
