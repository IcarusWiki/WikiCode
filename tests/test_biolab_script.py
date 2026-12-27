"""Run the tests of gadgets/bioLab.js. They need Node."""

import shutil
import subprocess
from pathlib import Path

import pytest

NODE = shutil.which("node")


@pytest.mark.skipif(not NODE, reason="needs Node")
def test_biolab_script():
    result = subprocess.run([NODE, "--test", "tests/biolab.test.js"], cwd=Path(__file__).resolve().parents[1],
                            capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == 0, result.stdout + result.stderr
