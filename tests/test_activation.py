from pathlib import Path
import subprocess
import sys


def test_activation_fails_closed_without_proof(tmp_path):
    script = Path(__file__).resolve().parents[1] / "scripts" / "activate.py"
    result = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
    assert result.returncode != 0
    assert "acceptance" in (result.stdout + result.stderr).lower()
