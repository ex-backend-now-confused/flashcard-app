---
title: flashcard-app
emoji: 🗂️
colorFrom: yellow
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
---

# flashcard-app

Takes a document and returns flashcards.

**Live:** https://huggingface.co/spaces/Praveen1401/flashcard-app

**Status: skeleton.** The page, the endpoint and the deployment are real. The
cards are hard-coded. The extraction logic is being migrated in one piece at a
time — see [MIGRATION.md](./MIGRATION.md).

## Why it was deployed before it worked

The deployment was the part that kept slipping, so it was done first, while it
was small. Every feature since has been added behind an endpoint that was
already live, and tested on the deployed URL rather than on a laptop.

## Run it locally

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
# http://127.0.0.1:8000
```

## Endpoints

| | |
|---|---|
| `GET /` | the page |
| `POST /` | the page, with results |
| `POST /extract` | JSON: `{"stub": true, "cards": [{"question": …, "answer": …}]}` |
| `GET /health` | liveness |

`stub` is in the response on purpose: a caller can tell whether it got real
work or placeholder text, and it stops being true by changing one line rather
than by someone remembering to.
