# Synthetic Benchmark

`chapmap` includes a small synthetic benchmark that illustrates the workflow without using real reference PDFs.

The benchmark creates blank PDF books with outlines, runs:

```bash
chapmap inspect
chapmap split
chapmap group
chapmap report
```

through the Python library functions, then prints JSON metrics.
It also writes a small report bundle:

```text
benchmarks/results/
  synthetic_benchmark_summary.csv
  synthetic_benchmark_report.md
  synthetic_benchmark_timings.svg
```

## Run

```bash
python benchmarks/run_synthetic_benchmark.py
```

Larger run:

```bash
python benchmarks/run_synthetic_benchmark.py --books 10 --chapters 12 --pages-per-chapter 5
```

Keep generated files for inspection:

```bash
python benchmarks/run_synthetic_benchmark.py --keep-workdir
```

Write outputs somewhere else:

```bash
python benchmarks/run_synthetic_benchmark.py --report-dir /tmp/chapmap-benchmark
```

## Notes

- The benchmark uses synthetic blank PDFs only.
- It measures local filesystem and PDF-processing overhead, not topic quality.
- It uses a generic topic YAML created inside the benchmark work directory.
- The SVG plot is generated directly, so no plotting dependency is required.
