# NewsSentinel NLP

Production-ready multilingual news intelligence for CPU-friendly topic classification, entity extraction, extractive summarization, explainability, and API inference.

NewsSentinel NLP is a standalone news intelligence toolkit. It is designed for public review, reproducible local runs, and beginner-friendly setup without GPU or external model downloads.

## Project Overview

NewsSentinel NLP converts English or German news text into structured intelligence:

- Topic label
- Confidence score
- Per-class probabilities
- Detected language
- Named entities with character offsets
- Optional extractive summary
- Model version and latency

The project trains from scratch using a reproducible synthetic multilingual news corpus. It includes a baseline classifier, an improved classifier, evaluation reports, feature importance export, CLI scripts, tests, and a FastAPI service.

## Features

- Multilingual English and German news classification
- Five topic classes: politics, economy, sports, technology, and health
- Reproducible synthetic dataset generation
- Baseline bag-of-words Naive Bayes model
- Improved word and character TF-IDF logistic regression model
- Compact hyperparameter tuning option
- Gazetteer-backed entity extraction
- Extractive article summaries
- Feature importance report for explainability
- JSON training reports and model metadata
- CLI training, evaluation, and prediction
- FastAPI inference API
- Tests for dataset loading, training, inference, and API health

## Technology Stack

- Python 3.10+
- pandas and NumPy for data handling
- scikit-learn for modeling and evaluation
- FastAPI and Pydantic for serving
- PyYAML for configuration
- joblib for model serialization
- pytest for automated tests

## Project Structure

```text
newssentinel-nlp/
  app/
    main.py
  configs/
    default.yaml
  data/
    processed/
  models/
    artifacts/
  reports/
  scripts/
    evaluate.py
    predict.py
    train.py
  src/
    sentinlp/
      data/
      evaluation/
      inference/
      models/
      training/
      utils/
  tests/
  CHANGES_DOCUMENT.md
  CONTRIBUTING.md
  DEPLOYMENT_GUIDE.md
  LICENSE
  PRD.md
  README.md
  USER_GUIDE.md
  pyproject.toml
  requirements.txt
```

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS or Linux:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Setup

No API keys, databases, cloud services, or external model downloads are required.

The first training run creates local generated artifacts:

- `data/processed/news_corpus.csv`
- `models/artifacts/news_classifier.joblib`
- `models/artifacts/metadata.json`
- `models/artifacts/feature_importance.json`
- `reports/training_report.json`

These generated files are ignored by Git.

## Usage

Train the model:

```bash
python scripts/train.py
```

Fast smoke training without grid search:

```bash
python scripts/train.py --samples-per-class 40 --no-tuning
```

Evaluate a saved model:

```bash
python scripts/evaluate.py
```

Run CLI inference:

```bash
python scripts/predict.py "Novanta Systems launched an analytics platform in Berlin with faster chips and cloud security."
```

Run the API:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Prediction endpoint:

```bash
curl -X POST http://localhost:8000/predict ^
  -H "Content-Type: application/json" ^
  -d "{\"text\":\"Anna Keller said the government in Berlin approved a coalition reform.\",\"include_summary\":true}"
```

Use `\` instead of `^` for line continuation on macOS or Linux shells.

## API Endpoints

- `GET /health` - service health check
- `GET /metadata` - model metadata
- `POST /predict` - classify, extract entities, and optionally summarize text

## Screenshots

Screenshots can be added after running the API or building a dashboard:

- `docs/screenshots/api-health.png`
- `docs/screenshots/predict-response.png`
- `docs/screenshots/training-report.png`

## Deployment

For local deployment:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

For production, use a process manager or container platform and run behind HTTPS. See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for full deployment steps, verification, and rollback guidance.

## Testing

```bash
pytest
```

The tests create temporary datasets and model artifacts outside the repository tree.

## Troubleshooting

If `ModuleNotFoundError: sentinlp` appears, run commands from the repository root.

If the model artifact is missing, run:

```bash
python scripts/train.py --samples-per-class 40 --no-tuning
```

If `uvicorn` is not found, install dependencies again:

```bash
pip install -r requirements.txt
```

If API prediction is slow on first request, the service may be bootstrapping a small local model because no saved artifact exists.

## Security And Privacy

This project does not require secrets by default. No API keys, access tokens, passwords, database credentials, private URLs, personal emails, phone numbers, usernames, or student IDs are included.

Generated datasets and model artifacts are ignored by Git. Review generated data before publishing it if you replace the synthetic generator with real data.

## License

MIT License. See [LICENSE](LICENSE).

Before publishing under an organization or individual account, confirm that the listed copyright holder matches your intended ownership.

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, testing, style, and pull request guidance.
