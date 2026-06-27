# Commitment protocol specification

Version: `sha256-canonical-json-v1`

This document defines exactly how prediction commitments ("seals") are produced
and verified, so anyone can reproduce them independently with no trust in the
administrator.

## Goal

Publish, before a match kicks off, a value that irrevocably fixes the set of
predictions for that match without revealing them. After kickoff — when
predictions become public inside the app — anyone can recompute the value from
the revealed predictions and confirm it matches what was published, proving no
prediction was altered.

## Canonical serialization

The input to the hash is the full set of predictions for a single match,
serialized deterministically:

1. Each prediction is the object:
   ```json
   {
     "user_id": "<uuid string>",
     "match_id": "<uuid string>",
     "home_score": 0,
     "away_score": 0,
     "advancing_team_id": null
   }
   ```
   `advancing_team_id` is a uuid string for knockout matches, or `null`.

2. Predictions are sorted in ascending order by `user_id` (comparison of the
   UTF-8 string, code point by code point).

3. The set is a JSON array of those objects, serialized with:
   - keys sorted lexicographically within every object,
   - no insignificant whitespace (only `,` and `:` separators),
   - UTF-8 encoding, no BOM, no trailing newline.

   Equivalent to Python:
   ```python
   json.dumps(predictions, sort_keys=True, separators=(",", ":"),
              ensure_ascii=False).encode("utf-8")
   ```

## Hash

```
sha256 = SHA-256( canonical_bytes )   # lowercase hex, 64 chars
```

## Commitment record

Published at `commitments/match-<match_number>.json`:

```json
{
  "match_number": 49,
  "match_id": "<uuid>",
  "kickoff_utc": "2026-06-29T19:00:00Z",
  "sealed_at_utc": "2026-06-29T18:45:00Z",
  "prediction_count": 23,
  "algorithm": "sha256-canonical-json-v1",
  "sha256": "<64 lowercase hex chars>"
}
```

- `sealed_at_utc` MUST be strictly before `kickoff_utc`, and the publishing
  commit MUST land before `kickoff_utc`, or the seal is meaningless.
- Files are **append-only**: an existing `match-<n>.json` is never edited. If a
  match is legitimately reopened and re-sealed, a new file `match-<n>.r2.json`
  (`r3`, ...) is added and the reason recorded in the commit message. The full
  history stays visible in git.

## Anchoring — why the publication date cannot be forged

The seal's integrity rests on the publication timestamp being unforgeable. It is
anchored three independent ways:

1. **Git / GitHub history** — the commit date and the immutable commit graph. A
   force-push that rewrote history would change every later commit hash and is
   detectable by anyone holding an earlier hash.
2. **Out-of-band broadcast** — the same `sha256` is posted to the pool's group
   chat at seal time, so every participant independently holds a copy.
3. **OpenTimestamps (optional)** — a `.ots` proof anchoring the `sha256` to the
   Bitcoin blockchain: a trustless timestamp nobody can backdate.

Any one of these defeats backdating; together they are conclusive.

## Verification

Given a committed record and the revealed predictions (exported from the app
after kickoff), recompute and compare:

```
python3 verify/verify.py commitments/match-49.json pronosticos-match-49.json
```

The verifier (1) normalizes the predictions array to the canonical form above,
(2) computes the SHA-256, and (3) checks it equals `sha256` in the record and
that `prediction_count` matches. A `MISMATCH` means at least one prediction
differs from what was sealed.

## Privacy model

Only the hash is published here, never cleartext predictions. The revealed
predictions live inside the app (visible after kickoff under the pool's existing
reveal rules). This proves integrity without publishing anyone's bets to the
open internet.

A pool MAY optionally also publish the revealed canonical file, for fully
self-contained verification that needs nothing but this repo. That is a
deliberate privacy/verifiability trade-off — not the default.
