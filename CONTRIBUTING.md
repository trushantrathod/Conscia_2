# Contributing to Conscia

You can help by reproducing a bug, improving the setup instructions, or adding a test for a scoring edge case. For a change to the scoring weights, explain how it would affect an existing product before changing the implementation.

## Run the first check

From the repository root, use Python 3.11 and its standard library.

```bash
python -m unittest discover -s backend/tests -v
```

The [offline tests](backend/tests/test_sentiment.py) supply fixed model predictions to the actual scoring functions. They check the weighted score, input length, fallback behavior, rounding and bounds. They cannot measure model accuracy or verify the live API.

## Pick a change

| Area | Where to start | How to check it |
| --- | --- | --- |
| Sentiment | [Analyzer](backend/sentiment_analyzer.py) | Add a failing example, make the fix, then rerun the tests. |
| Catalog | [Product controller](backend/controllers/productController.js) | Search for the sample tote and a missing name. Check both the results and empty state. |
| Dashboard | [React app](frontend/src/App.js) | Check the affected page on desktop and mobile. Attach screenshots with personal data removed. |

For app changes, follow the [local setup](README.md#local-setup) with a separate development Firebase project and fictional reviews. Use port 5001 for Flask and 5000 for Express.

## Report a problem

Include the smallest steps that reproduce it, the expected and observed results, and your browser or runtime version. Remove account details, real reviews, tokens and credentials from logs and screenshots. Keep sensitive security reports out of public issues.

## Send a pull request

1. Fork the repository and create a branch from the latest `main`.
2. Keep the change focused. Update the README if setup or scoring behavior changes.
3. Run the relevant checks above and inspect `git diff --cached` before committing. Exclude environment files, service account keys, model caches and build output.
4. Open a pull request against `main`. Describe the behavior before and after the change and list any checks you could not run.
