# Migration from `flashcard-extractor`

The original was the first thing I built, before I knew what already existed —
five hand-rolled boundary-detection experiments, chunking written from scratch,
and file boundaries that grew rather than being chosen.

This repo rebuilds it one feature at a time, in an order chosen so that the
safety net arrives before the thing it protects.

## Status

**Migrated** means the code is here and running.
**Explained** means I can say what it does and why, without reading it first.

They are different states, and the second one is the reason for doing it this
way rather than reading the old code in place.

| Feature | Migrated | Explained | Notes |
|---|---|---|---|
| Deployed skeleton — endpoint, page, host | ✅ | ✅ | Stub output, deliberately |
| Pydantic schemas | ☐ | ☐ | |
| Eval suite — gold sets, scorers, Wilson gating | ☐ | ☐ | **Before any extraction logic**: it is the safety net |
| Loading and chunking | ☐ | ☐ | One strategy only |
| Extraction | ☐ | ☐ | |
| Grounding gate | ☐ | ☐ | Surface the per-card verdict, with its reason |
| Anki TSV export | ☐ | ☐ | Same shape as the decks I actually review |
| Cost and latency, shown per request | ☐ | ☐ | The number is already computed |

## Deliberately dropped

| Dropped | Why |
|---|---|
| L3 grain | Not needed for the near term. The decision is recorded rather than the code kept |
| Four of five boundary-detection strategies | The eval chose one. Five surviving files would be a worse answer than one and a sentence |

## Rule while migrating

Carry the feature over, tick both columns, move on. Ideas for improving
something while it is being moved go in the backlog below, not into the code —
a migration that improves as it goes is a rewrite, and a rewrite misses dates.

## Backlog — ideas noticed while migrating, not acted on

*(empty)*
