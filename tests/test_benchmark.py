import json
import subprocess
import sys
from pathlib import Path


def test_synthetic_benchmark_runs_at_tiny_scale(tmp_path: Path):
    result = subprocess.run(
        [
            sys.executable,
            "benchmarks/run_synthetic_benchmark.py",
            "--books",
            "1",
            "--chapters",
            "2",
            "--pages-per-chapter",
            "1",
            "--workdir",
            str(tmp_path / "bench"),
            "--report-dir",
            str(tmp_path / "results"),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    metrics = json.loads(result.stdout)
    assert metrics["books"] == 1
    assert metrics["chapter_pdfs_created"] == 2
    assert metrics["grouped_pdfs_created"] == 2
    assert (tmp_path / "results" / "synthetic_benchmark_summary.csv").exists()
    assert (tmp_path / "results" / "synthetic_benchmark_report.md").exists()
    assert (tmp_path / "results" / "synthetic_benchmark_timings.svg").exists()
