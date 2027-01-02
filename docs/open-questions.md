# Open questions

Decisions taken on a default rather than on evidence, with what would settle
each. A question leaves this file when there is a number behind it.

---

## What should `CHUNK_MAX_TOKENS` be?

**Current value:** 1024, which is ~4000 characters.

**Raised to 2048 and put back (2027-01-02).** The reason for raising it was
that a short chunk could not supply the ten cards its ceiling allowed, and
appeared to pad with questions about the document. ⚠ **Raising it changed
nothing measurable** — the test document produced 66 chunks at both values,
because its sections are all under 1024 and the budget only splits chunks
that exceed it. The real fix was a ceiling proportional to chunk size
(`L1_TOKENS_PER_CARD`), after which 1024 is enough for a full chunk to reach
the ceiling of ten.

**Why 1024 in the first place:** it matched the previous pipeline, which
split at 4000 characters for the same card levels. Inherited, not measured.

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

---

## How many cards should one chunk yield?

**Current values:** L1 up to 10, one per 100 tokens. L2 up to 5, one per 150.

**How they were reached.** A flat ceiling of 10 was applied to every chunk,
and chunks in one document ranged from 74 to 1019 tokens.

**Why they vary so much, and why the budget cannot fix it.** The chunker
merges a small section only with its siblings under the same parent, never
across parents. A short section whose neighbours sit under different
headings therefore stays short, however large `CHUNK_MAX_TOKENS` is. Raising
the budget from 1024 to 2048 produced the same 66 chunks for that reason:
the budget only splits chunks that exceed it, and none did.

So chunk size is set by the document's heading structure, not by the
setting. A ceiling expressed as a flat number assumes chunks are uniform,
and they are not — a two-sentence chunk cannot supply ten facts, and the
output suggested it filled the gap with questions about the document itself.
A ceiling proportional to chunk size removed the mismatch.

⚠ **The divisors are guesses.** 100 and 150 were chosen because an L2 card
covers more text than an L1 card, not from any measurement of how much text
a good card actually needs.

**What would settle it:** score coverage per chunk at several divisors. If
coverage holds as the divisor rises, the cards were redundant; if it falls,
the lower divisor was right.

---

## How many workers?

**Current value:** 20.

**Measured** on 30 chunks, two runs each: 8 workers 35s, 15 workers 20s,
20 workers 16-20s, 30 workers 14s twice. At 30 workers every chunk runs at
once, so 14s is one call's latency and the floor. No rate limit appeared at
30 concurrent calls.

**Why 20 rather than 30:** the test was one document, one level, one user.
Production means both levels and possibly two people at once, and a rate
limit turns extra workers into retries.

⚠ **The ceiling is unknown** — nothing throttled at 30, so it is somewhere
above that.
