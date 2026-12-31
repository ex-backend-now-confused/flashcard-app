# Open questions

Decisions taken on a default rather than on evidence, with what would settle
each. A question leaves this file when there is a number behind it.

---

## What should `CHUNK_MAX_TOKENS` be?

**Current value:** 1024, which is ~4000 characters.

**Why that number:** it matches the previous default — the earlier pipeline
split at 4000 characters for the same card levels. Carrying it over keeps the
comparison honest, but it is inherited, not measured.

**The trade-off:**

- **Larger chunks** mean fewer extraction calls per document. Call cost is
  small; wall-clock is the real saving, and concurrency addresses that
  anyway.
- **Larger chunks risk silent recall loss.** Output length is bounded, so a
  model given more text per call shifts from enumerating facts to
  summarising them. The cards that do come back look fine; the ones that
  never came back are invisible.
- **Larger chunks blur attribution.** Per-chunk coverage — "did the cards
  from this chunk cover what this chunk says?" — is answerable for a
  thousand tokens and vague for four thousand.

**What settles it:** one document, four budgets, coverage scored at each.

```python
from parsing import parse
from chunking import chunk

parsed = parse("path/to/document.pdf")
for budget in (512, 1024, 2048, 4096):
    chunked = chunk(parsed, max_tokens=budget)
    # extract cards per chunk, then score coverage against the gold concepts
```

Chunk counts on a 93 KB source, for shape: 512 → 14 chunks, 1024 → 8,
2048 → 3, 4096 → 2.

**What to look for:** the budget where total coverage stops improving. If
coverage is flat from 512 to 4096, take the largest and save the calls. If it
falls off above some size, that size is the answer and the reason is written
down.

⚠ **Card count is not the thing to tune here.** That is `L1_DENSITY` and
`L2_DENSITY` in `config/settings.py`, which limit cards per chunk directly.
Using chunk size to control card volume changes two things at once.
