# Product Requirements Document: NewsSentinel NLP

## Problem Statement

News teams and media monitoring analysts need a fast way to convert multilingual news text into structured intelligence. Many NLP systems are costly to reproduce, dependent on external downloads, or difficult to run in constrained environments.

## Objective

Build an independent, production-ready multilingual news intelligence system that classifies article topics, extracts named entities, summarizes articles, records evaluation metrics, and serves predictions through an API. The system must run end to end on CPU with deterministic data generation and reproducible training.

## Target Users

- Newsroom analysts tracking events across German and English sources
- ML engineers needing a compact baseline for multilingual text classification
- Product teams prototyping media monitoring workflows
- Students or reviewers who need a fully runnable ML repository without GPU setup

## ML Task Type

- Primary task: supervised multiclass text classification
- Supporting tasks: rule-assisted named entity extraction, language detection, extractive summarization, feature-importance explainability

## Input / Output Specification

Input:
- Raw news article text in English or German
- Optional flag to include or skip extractive summary

Output:
- Predicted topic label: politics, economy, sports, technology, or health
- Confidence score and per-class probabilities
- Detected language
- Extracted entities with labels and character offsets
- Optional summary
- Model version and processing latency

## System Workflow

1. Generate or load a reproducible multilingual news corpus.
2. Clean and normalize text.
3. Build stratified train, validation, and test splits.
4. Train a baseline bag-of-words Naive Bayes model.
5. Train an improved word+character TF-IDF logistic regression model.
6. Optionally run compact hyperparameter tuning.
7. Evaluate both models and persist metrics.
8. Export the improved model with metadata and feature importance.
9. Serve inference through CLI or FastAPI.

## MVP Features

- Deterministic synthetic dataset generation
- Baseline and improved classification models
- Evaluation metrics: accuracy, macro F1, balanced accuracy, MCC, confusion matrix
- Model artifact export with metadata
- Feature importance report
- CLI training, evaluation, and prediction
- FastAPI prediction service
- Tests for data loading, training, inference, and API health

## Advanced Features (v2+)

- Add real RSS ingestion with source-specific deduplication
- Add transformer embeddings as an optional model family
- Add drift monitoring against topic and language distributions
- Add SHAP explanations for tree or linear surrogates
- Add Streamlit dashboard for analyst review queues
- Add ONNX export for a neural model variant

## Success Metrics

- End-to-end training runs without network or GPU dependencies
- Improved model outperforms the baseline on macro F1 or matches it with better calibrated probabilities
- Test accuracy above 0.90 on the generated benchmark corpus
- API response latency below 100 ms for typical article snippets on local CPU after model load
- Tests pass with a fresh checkout

## Constraints

- Must be reproducible with seeded runs
- Must be runnable in CPU-only environments
- Must not depend on online dataset or model downloads
- Must keep architecture modular and extensible
- Must keep data, training, evaluation, inference, and API responsibilities clearly separated

## Tech Stack

- Python 3.10+
- scikit-learn for modeling and metrics
- pandas and NumPy for data handling
- FastAPI and Pydantic for serving
- PyYAML for configuration
- joblib for model export
- pytest for tests
