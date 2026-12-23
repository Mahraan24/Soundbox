import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "plot_timbres.py"


def test_plot_script_writes_both_figures(tmp_path):
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--output-dir", str(tmp_path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )

    assert result.returncode == 0, result.stderr
    for name in ("envelopes.png", "harmonic_spectra.png"):
        path = tmp_path / name
        assert path.is_file(), name
        assert path.stat().st_size > 0


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))