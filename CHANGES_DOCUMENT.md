# Changes Document

## Summary Of Modifications

Prepared NewsSentinel NLP for public GitHub publication by improving documentation, adding deployment and contribution guidance, adding a license, performing a security and privacy review, and removing generated local artifacts from the repository tree.

No business logic, algorithms, model behavior, API routes, or project purpose were changed during publication preparation.

## Production Audit Update

Additional production-readiness changes were made after the initial publication preparation:

### .gitignore

- Change type: Modified
- Reason for change: Added `.env`, `.env.*`, log files, and `logs/` to prevent accidental publication of secrets or runtime logs.
- Security impact: Positive. Reduces risk of committing credentials or sensitive logs.
- Functional impact: None.

### .env.example

- Change type: Added
- Reason for change: Documents that no environment variables are required by default while giving hosting platforms safe optional placeholders.
- Security impact: Positive. Encourages placeholder-based secret handling if environment variables are added later.
- Functional impact: None.

### requirements.txt

- Change type: Modified
- Reason for change: Removed unused `httpx` and `python-multipart` dependencies.
- Security impact: Positive. Reduces dependency surface.
- Functional impact: None. Current code and tests do not use these packages.

### src/sentinlp/data/loader.py

- Change type: Modified
- Reason for change: Made stratification fallback safer for very small datasets where validation rows may be fewer than label-language or label strata.
- Security impact: None.
- Functional impact: Positive and backward compatible. Normal datasets still use stratification; tiny datasets avoid unnecessary split failures.

### src/sentinlp/data/preprocessing.py

- Change type: Modified
- Reason for change: Replaced literal German special characters with Unicode escape sequences for consistent source encoding.
- Security impact: None.
- Functional impact: None. The same characters are checked at runtime.

### src/sentinlp/inference/pipeline.py

- Change type: Modified
- Reason for change: Lazy-load the training routine only when bootstrap training is actually needed.
- Security impact: None.
- Functional impact: None. Import overhead is reduced; bootstrap behavior is preserved.

### DEPLOYMENT_GUIDE.md

- Change type: Modified
- Reason for change: Documented the new `.env.example` placeholder file.
- Security impact: Positive. Clarifies environment variable handling.
- Functional impact: None.

### PRODUCTION_AUDIT_REPORT.md

- Change type: Added
- Reason for change: Provides the requested enterprise audit, file classification, findings, risk assessment, and production-readiness summary.
- Security impact: Positive. Documents residual risks and recommended controls.
- Functional impact: None.

## Security Review Findings

No sensitive values were found in the publication target repository.

Reviewed patterns included:

- API keys
- Access tokens
- Passwords
- Database credentials
- Personal emails
- Usernames
- Phone numbers
- Student IDs
- Internal URLs
- Cloud credentials

Findings:

- `http://localhost:8000` appears only as a safe local usage example.
- Email-related text appears only in a regex used to remove emails from input text.
- No real credentials or private identifiers were detected.

Credential rotation recommendation:

- No credential rotation is required based on the current repository contents.
- If this project is later connected to real APIs, databases, or private datasets, rotate any credential that has ever been committed or shared publicly.

## Modified Files

### README.md

- Change type: Modified
- Reason for change: Expanded GitHub presentation and added required sections for overview, features, tech stack, installation, setup, usage, screenshots, deployment, troubleshooting, license, security, and contribution guidance.
- Security impact: Positive. Documents that no secrets are required and warns against committing private generated data.
- Functional impact: None. Documentation only.

## New Files Created

### USER_GUIDE.md

- Change type: Added
- Reason for change: Provides beginner-friendly step-by-step instructions for installation, training, evaluation, CLI prediction, API usage, expected results, common mistakes, and FAQs.
- Security impact: Positive. Explains that no secrets are required and generated files should not be committed.
- Functional impact: None. Documentation only.

### DEPLOYMENT_GUIDE.md

- Change type: Added
- Reason for change: Provides local and production deployment instructions, environment variable guidance, database notes, cloud recommendations, verification steps, and rollback procedures.
- Security impact: Positive. Advises HTTPS, secret manager usage for future credentials, and review of real datasets before publication.
- Functional impact: None. Documentation only.

### CONTRIBUTING.md

- Change type: Added
- Reason for change: Adds contribution workflow, testing instructions, style expectations, pull request checklist, and attribution guidance.
- Security impact: Positive. Requires contributors to avoid committing secrets and generated private artifacts.
- Functional impact: None. Documentation only.

### LICENSE

- Change type: Added
- Reason for change: Adds an MIT License suitable for public open-source publication.
- Security impact: None.
- Functional impact: None. Legal/documentation only.

### CHANGES_DOCUMENT.md

- Change type: Added
- Reason for change: Required audit report documenting all publication-preparation changes.
- Security impact: Positive. Records security review findings and remaining manual review items.
- Functional impact: None. Documentation only.

## Removed Generated Files

### data/processed/news_corpus.csv

- Change type: Removed from working tree
- Reason for change: Generated synthetic dataset should be regenerated locally and not committed.
- Security impact: Positive. Prevents accidental publication of generated or future private datasets.
- Functional impact: None. The training script recreates it automatically.

### models/artifacts/news_classifier.joblib

- Change type: Removed from working tree
- Reason for change: Generated model artifact should be regenerated locally and not committed.
- Security impact: Positive. Prevents accidental publication of models trained on private data if real data is used later.
- Functional impact: None. The training script recreates it automatically.

### models/artifacts/metadata.json

- Change type: Removed from working tree
- Reason for change: Generated metadata should be recreated with the model artifact.
- Security impact: Positive. Avoids publishing generated run metadata.
- Functional impact: None. The training script recreates it automatically.

### models/artifacts/feature_importance.json

- Change type: Removed from working tree
- Reason for change: Generated explainability report should be recreated with the model artifact.
- Security impact: Positive. Avoids publishing generated run details.
- Functional impact: None. The training script recreates it automatically.

### reports/training_report.json

- Change type: Removed from working tree
- Reason for change: Generated experiment report should be regenerated locally.
- Security impact: Positive. Avoids publishing generated experiment output.
- Functional impact: None. The training script recreates it automatically.

## Existing Publication Controls

### .gitignore

- Change type: Reviewed, no change required
- Reason for change: Already ignores generated datasets, model artifacts, reports, caches, virtual environments, and build outputs.
- Security impact: Positive. Helps prevent accidental publication of generated or private local files.
- Functional impact: None.

## Documentation Improvements Made

- Expanded README for GitHub presentation.
- Added beginner-focused user guide.
- Added deployment and rollback guide.
- Added contribution guidelines.
- Added license.
- Added this audit report.

## Code Quality Improvements Made

No code changes were made in this publication-preparation pass. This preserves existing behavior.

## Remaining Manual Review Items

- Confirm the `LICENSE` copyright holder before publication.
- Add real screenshots after running the API or building a UI.
- Decide whether to publish generated example artifacts in a release instead of committing them.
- If replacing synthetic data with real data, perform a separate privacy review before upload.
- If adding external services later, create a `.env.example` file with placeholders and store real secrets outside Git.

## Final Security Status

The repository is suitable for public publication from a security and privacy perspective based on the current scan. No secrets were found, and generated artifacts were removed from the working tree.
