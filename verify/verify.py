#!/usr/bin/env python3
"""Reference verifier for prediction seals (algorithm sha256-canonical-json-v1).

Usage:
    python3 verify.py <commitment.json> <predictions.json>

  <commitment.json>   the seal published in commitments/match-<n>.json
  <predictions.json>  the revealed predictions for that match, exported from the
                      app: a JSON array of objects, each with the keys
                      user_id, match_id, home_score, away_score,
                      advancing_team_id

Prints "OK" and exits 0 when the predictions reproduce the sealed hash; prints
"MISMATCH" and exits 1 otherwise. No third-party dependencies.

See SPEC.md for the exact canonical serialization.
"""
import hashlib
import json
import sys

CANONICAL_KEYS = {
    "user_id",
    "match_id",
    "home_score",
    "away_score",
    "advancing_team_id",
}


def canonical_bytes(predictions):
    """Serialize predictions exactly as defined in SPEC.md."""
    normalized = []
    for p in predictions:
        missing = CANONICAL_KEYS - p.keys()
        if missing:
            raise ValueError(f"prediction missing keys: {sorted(missing)}")
        normalized.append({k: p[k] for k in CANONICAL_KEYS})
    normalized.sort(key=lambda p: p["user_id"])
    return json.dumps(
        normalized, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def main(argv):
    if len(argv) != 3:
        print("usage: python3 verify.py <commitment.json> <predictions.json>")
        return 2

    with open(argv[1], encoding="utf-8") as f:
        commitment = json.load(f)
    with open(argv[2], encoding="utf-8") as f:
        predictions = json.load(f)

    expected = commitment.get("sha256", "").lower()
    actual = hashlib.sha256(canonical_bytes(predictions)).hexdigest()
    count_ok = commitment.get("prediction_count") == len(predictions)
    hash_ok = expected == actual

    print(f"match_number      : {commitment.get('match_number')}")
    print(f"predictions found : {len(predictions)}")
    print(
        f"prediction_count  : {commitment.get('prediction_count')} "
        f"({'ok' if count_ok else 'MISMATCH'})"
    )
    print(f"sealed   sha256   : {expected}")
    print(f"computed sha256   : {actual}")

    if hash_ok and count_ok:
        print("OK — predictions match the published seal.")
        return 0
    print("MISMATCH — predictions differ from the published seal.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
