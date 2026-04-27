# Workflow

1. Put source PDFs in `references/`.
2. Run `chapmap inspect references/`.
3. Review `PLAN.md`.
4. Run `chapmap split references/ --out processed_references/ --dry-run`.
5. Review `processed_references/index/processing_report.md`.
6. Run the split command without `--dry-run` only when boundaries look reliable.
7. Create or edit a topic YAML file.
8. Run `chapmap group processed_references/books/ --out topic_grouped_chapters/ --topics topics.yml --dry-run`.
9. Review grouping reports and correct uncertain assignments with `overrides.yml`.

