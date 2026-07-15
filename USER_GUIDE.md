# User Guide

This guide explains how to use NewsSentinel NLP step by step, assuming you are new to Python projects.

## What This Project Does

NewsSentinel NLP reads a short English or German news article and returns:

- The likely topic
- A confidence score
- Probabilities for every topic
- The detected language
- Named entities such as people, organizations, and locations
- A short summary when requested

## Prerequisites

Install these first:

- Python 3.10 or newer
- A terminal application
- Git, if you plan to clone the project from GitHub

You do not need:

- A GPU
- API keys
- A database
- Cloud credentials

## Installation

Open a terminal in the project folder.

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Train The Model

Run:

```bash
python scripts/train.py
```

For a faster beginner test, run:

```bash
python scripts/train.py --samples-per-class 40 --no-tuning
```

Expected result:

- A synthetic dataset is created.
- A model is trained.
- Metrics are printed in JSON.
- Artifacts are saved under `models/artifacts`.

## Evaluate The Model

Run:

```bash
python scripts/evaluate.py
```

Expected result:

- Accuracy, macro F1, balanced accuracy, MCC, per-class metrics, and a confusion matrix are printed.

## Make A Prediction From The Command Line

Run:

```bash
python scripts/predict.py "Novanta Systems launched an analytics platform in Berlin with faster chips and cloud security."
```

Expected result:

- The model predicts `technology`.
- The response includes confidence, probabilities, language, entities, summary, and processing time.

## Run The API

Start the server:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open the API health endpoint in a browser:

```text
http://localhost:8000/health
```

Expected result:

```json
{
  "status": "healthy",
  "service": "NewsSentinel NLP",
  "version": "1.0.0"
}
```

## Use Each Feature

### Topic Classification

Send news text to `/predict`. The `label` field is the predicted topic.

### Confidence Scores

The `confidence` field shows how strongly the model believes the selected label.

### Per-Class Probabilities

The `probabilities` object shows scores for all classes.

### Language Detection

The `language` field is `en`, `de`, or `unknown`.

### Entity Extraction

The `entities` list contains detected names with labels:

- `PER` for people
- `ORG` for organizations
- `LOC` for locations
- `MISC` for other capitalized phrases

### Summarization

Set `include_summary` to `true` to receive a short extractive summary.

## Common Mistakes

Running commands from the wrong folder:

```text
ModuleNotFoundError: sentinlp
```

Fix:

```bash
cd newssentinel-nlp
```

Missing dependencies:

```text
ModuleNotFoundError: fastapi
```

Fix:

```bash
pip install -r requirements.txt
```

Missing model artifact:

```text
Model artifact not found
```

Fix:

```bash
python scripts/train.py --samples-per-class 40 --no-tuning
```

Port already in use:

```text
Address already in use
```

Fix:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001
```

## Frequently Asked Questions

### Do I need internet access?

Only for installing Python dependencies. Training and inference do not download datasets or models.

### Does this use real news data?

No. It uses a reproducible synthetic dataset so the project is safe and easy to run publicly.

### Can I use real data?

Yes. Replace the generated CSV with your own dataset that has the required columns: `id`, `title`, `text`, `label`, `language`, and `entities`.

### Do I need a `.env` file?

No. The project has no required secrets or environment variables by default.

### Why are generated files ignored by Git?

Generated datasets, model files, and reports can become large or contain private data if real datasets are used later. They should be regenerated locally.
