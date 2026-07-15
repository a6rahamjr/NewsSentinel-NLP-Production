# Contributing

Thank you for considering a contribution to NewsSentinel NLP.

## Development Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

## Run Tests

```bash
pytest
```

## Train A Smoke Model

```bash
python scripts/train.py --samples-per-class 40 --no-tuning
```

## Code Style

- Keep functions small and focused.
- Preserve existing module boundaries.
- Avoid committing generated datasets, models, or reports.
- Add tests for data loading, training, or inference changes.
- Keep public APIs backward compatible where possible.

## Pull Request Checklist

- Tests pass.
- Documentation is updated when behavior changes.
- No secrets or private data are committed.
- Generated files are not committed.
- Changes are explained clearly in the pull request description.

## Attribution

Do not remove legitimate contributor attribution. If you adapt this project for another repository, preserve relevant credits and license notices.
