# Synthetic Benchmark Report

## Summary Table

| Metric | Value |
|---|---:|
| `books` | 1 |
| `chapters_per_book` | 3 |
| `pages_per_chapter` | 1 |
| `total_input_pages` | 3 |
| `chapter_pdfs_created` | 3 |
| `grouped_pdfs_created` | 3 |
| `total_seconds` | 0.0119 |
| `generate_seconds` | 0.0013 |
| `inspect_seconds` | 0.0031 |
| `split_seconds` | 0.005 |
| `group_seconds` | 0.0024 |
| `report_seconds` | 0.0001 |

## Output Files

- `synthetic_benchmark_summary.csv`
- `synthetic_benchmark_timings.svg`

## Notes

- Inputs are synthetic blank PDFs with outlines.
- Timings are local runtime observations, not a formal performance guarantee.
- Temporary work directory: `benchmarks/workdir`
