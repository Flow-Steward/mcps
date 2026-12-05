"""Regression coverage for a merge during catalog publication."""

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import pytest
import yaml


def git(cwd: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", *args], cwd=cwd, text=True, stderr=subprocess.STDOUT
    ).strip()


def test_publish_regenerates_index_after_main_advances(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for name in tuple(os.environ):
        if name.startswith("GIT_"):
            monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    workflow = Path(__file__).resolve().parents[1] / ".github/workflows/publish.yml"
    steps = yaml.safe_load(workflow.read_text())["jobs"]["publish"]["steps"]
    commands = "\n".join(
        script
        for step in steps
        if (script := step.get("run"))
        and ("python scripts/build_index.py" in script or "git push" in script)
    )
    assert commands

    with TemporaryDirectory(dir=tmp_path) as directory:
        root = Path(directory)
        remote = root / "origin"
        maintainer = root / "maintainer"
        publisher = root / "publisher"
        git(root, "init", "--bare", "--initial-branch=main", str(remote))
        git(root, "clone", str(remote), str(maintainer))
        git(maintainer, "config", "user.name", "Maintainer")
        git(maintainer, "config", "user.email", "maintainer@example.invalid")
        git(maintainer, "config", "commit.gpgsign", "false")
        (maintainer / "scripts").mkdir()
        (maintainer / "scripts/build_index.py").write_text(
            "import json\n"
            "from pathlib import Path\n"
            "entries = Path('entries.txt').read_text().splitlines()\n"
            "Path('index.json').write_text(json.dumps(entries) + '\\n')\n"
        )
        (maintainer / "entries.txt").write_text("first\n")
        (maintainer / "index.json").write_text("[]\n")
        (maintainer / "requirements.txt").touch()
        git(maintainer, "add", ".")
        git(maintainer, "commit", "-m", "Seed catalog")
        git(maintainer, "push", "origin", "main")
        git(root, "clone", str(remote), str(publisher))
        git(publisher, "config", "commit.gpgsign", "false")

        (maintainer / "entries.txt").write_text("first\nsecond\n")
        git(maintainer, "commit", "-am", "Merge another submission")
        concurrent_head = git(maintainer, "rev-parse", "HEAD")

        hook = publisher / ".git/hooks/pre-push"
        hook.write_text(
            "#!/bin/sh\n"
            "set -eu\n"
            'if test ! -f "$TEST_CONCURRENT_PUSH"; then\n'
            '  touch "$TEST_CONCURRENT_PUSH"\n'
            '  git -C "$TEST_MAINTAINER" push origin main\n'
            "fi\n"
        )
        hook.chmod(0o755)
        marker = root / "concurrent-push"
        env = {
            **os.environ,
            "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}",
            "PIP_NO_INDEX": "1",
            "PIP_DISABLE_PIP_VERSION_CHECK": "1",
            "TEST_MAINTAINER": str(maintainer),
            "TEST_CONCURRENT_PUSH": str(marker),
        }
        published = subprocess.run(
            ["bash", "-eo", "pipefail", "-c", commands],
            cwd=publisher,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )

        assert marker.is_file(), published.stdout
        assert published.returncode == 0, published.stdout
        assert git(remote, "rev-parse", "main^") == concurrent_head
        assert json.loads(git(remote, "show", "main:index.json")) == ["first", "second"]
