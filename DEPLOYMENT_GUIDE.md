# Deployment Guide

This guide describes local and production deployment for NewsSentinel NLP.

## Local Deployment

Install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Train a model:

```bash
python scripts/train.py --samples-per-class 40 --no-tuning
```

Start the API:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Verify health:

```bash
curl http://localhost:8000/health
```

## Production Deployment

Recommended production pattern:

1. Build a clean Python environment.
2. Install dependencies from `requirements.txt`.
3. Train or copy a reviewed model artifact into `models/artifacts`.
4. Run the API behind a process manager.
5. Put the API behind HTTPS using a reverse proxy or cloud load balancer.
6. Monitor logs, response latency, and error rates.

Example production command:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1
```

The model is CPU-friendly. Increase workers only after measuring memory use and startup behavior.

## Environment Variables

No environment variables are required by default. A placeholder [.env.example](.env.example) file is included for hosting platforms or future wrappers.

Optional deployment-level variables may be configured by your hosting platform:

- `PORT` - platform-provided HTTP port, if your runtime requires it
- `LOG_LEVEL` - application logging level, if you wrap the app with custom logging

The current application reads configuration from `configs/default.yaml`, not from a `.env` file.

## Database Setup

No database is required.

The project stores generated local files in:

- `data/processed`
- `models/artifacts`
- `reports`

If you add a database later, do not commit credentials. Store them in your platform secret manager and add safe placeholders to `.env.example`.

## Cloud Deployment Recommendations

Suitable hosting options:

- Render web service
- Railway service
- Fly.io app
- AWS ECS or App Runner
- Google Cloud Run
- Azure Container Apps

For production use:

- Serve over HTTPS.
- Restrict CORS if exposing the API to browsers.
- Add request logging and monitoring.
- Add rate limits for public endpoints.
- Review generated or uploaded data before storage.

## Verification Steps

After deployment, verify:

```bash
curl https://YOUR_DOMAIN/health
```

Expected response:

```json
{
  "status": "healthy",
  "service": "NewsSentinel NLP",
  "version": "1.0.0"
}
```

Verify prediction:

```bash
curl -X POST https://YOUR_DOMAIN/predict \
  -H "Content-Type: application/json" \
  -d '{"text":"Novanta Systems launched an analytics platform in Berlin.","include_summary":true}'
```

Expected response includes:

- `label`
- `confidence`
- `probabilities`
- `entities`
- `summary`

## Rollback Procedures

Application rollback:

1. Redeploy the previous Git commit.
2. Restart the API service.
3. Verify `/health`.
4. Run a known `/predict` request.

Model rollback:

1. Restore the previous `models/artifacts/news_classifier.joblib`.
2. Restore matching `models/artifacts/metadata.json`.
3. Restart the API service.
4. Verify model metadata with `/metadata`.

Configuration rollback:

1. Restore the previous `configs/default.yaml`.
2. Restart the API service.
3. Run smoke predictions and compare expected labels.

## Security Notes

- Do not commit real datasets unless they have been reviewed for privacy.
- Do not commit generated model artifacts trained on private data.
- Do not commit `.env` files.
- Rotate credentials immediately if real secrets are accidentally committed.
