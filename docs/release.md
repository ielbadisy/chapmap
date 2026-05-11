# Release

`chapmap` is distributed through PyPI. The package uses standard Python packaging
metadata in `pyproject.toml` and publishes from GitHub Actions.

## One-time PyPI setup

1. Create the `chapmap` project on PyPI by uploading the first release.
2. Configure PyPI trusted publishing for this repository:
   - Owner: `ielbadisy`
   - Repository: `chapmap`
   - Workflow: `publish.yml`
   - Environment: `pypi`

## Local checks

Run these before tagging a release:

```bash
python -m pip install -e ".[dev]"
ruff check .
pytest
python -m build
twine check dist/*
```

## Publish

Create a GitHub release for a version tag such as `v0.1.0`. The
`Publish to PyPI` workflow builds the package and publishes it to PyPI.

After publishing, users can install the package with:

```bash
pip install chapmap
```
