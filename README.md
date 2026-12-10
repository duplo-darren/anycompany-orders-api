# AnyCompany orders API

FastAPI service for orders. Follows the [AnyCompany standard](https://github.com/duplo-darren/anycompany-reference/blob/main/STANDARDS.md)
and is deployed only through the reference deployment skill.

```bash
pip install -r requirements-dev.txt && pytest
uvicorn app.main:app --reload
```

Pull requests are checked by **Code Guardrails** (status `anycompany/guardrails`): a review against the standard and a
dependency vulnerability scan. A passing PR is deployed to `https://orders-api-dev.apps.silentchorus.com`;
production needs a recorded approval. Name the Jira issue in the PR title, e.g. `ANY-101: …`.
