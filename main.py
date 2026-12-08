"""Daily Solana Research Formula -- make.fun entry.

A deterministic program that writes the entry text (a practical AI workflow
formula for automating daily Solana market research and alerting) to
/output/entry.txt. The grader runs this file as `python3 -P -s /bot/main.py`
with no network, a read-only repository, and a writable output directory
given by MAKEFUN_OUTPUT_DIR (default /output).

The formula is fixed text: it is assembled from its ordered steps below and
validated against the gate (UTF-8 text, 1 to 600 characters, not only white
space) before it is written, so every run produces byte-identical output.
Standard library only; no network, no randomness, no wall-clock time.
"""

import os
import sys

# The formula, as ordered steps. Each step is one string so the text stays
# readable in the source; joining with single spaces reproduces it exactly.
STEPS = [
    "06:55 UTC daily loop; 15-min intraday checks.",
    "1) INGEST: Helius webhooks (whale tx >$1M), Birdeye + Jupiter Price API"
    " (SOL 1h/24h, cached 60s), Dexscreener (new pairs, liquidity >$100k),"
    " Dune (TVL, active wallets), LunarCrush (sentiment).",
    "2) SCORE: z-score vs 30d median; flag SOL +/-5%/1h, volume 3x median,"
    " whale flow >$5M/24h.",
    "3) BRIEF: GPT-4o writes 5 bullets with sources.",
    "4) ALERT: Telegram urgent, Discord 07:00 digest even on quiet days;"
    " dedup by signal hash, 4h cooldown, max 3/day.",
    "5) OPS: retry 3x backoff, missing feed = DATA GAP alert, $5/day cost"
    " cap, Postgres audit log.",
]

FORMULA = " ".join(STEPS)

MIN_CHARS = 1
MAX_CHARS = 600


def output_path():
    """Return the path of entry.txt in the grader's output directory."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.txt")


def main():
    text = FORMULA
    encoded = text.encode("utf-8")  # Raises on non-UTF-8; the text is ASCII.
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        print(
            "entry text is %d chars, must be %d-%d"
            % (len(text), MIN_CHARS, MAX_CHARS),
            file=sys.stderr,
        )
        return 1
    if not text.strip():
        print("entry text is blank", file=sys.stderr)
        return 1
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Write a fresh file; never remove the output directory itself, which
    # the grader mounts as a volume.
    with open(path, "wb") as handle:
        handle.write(encoded)
    # Read the file back and confirm the round trip, so a silent short
    # write fails loudly here instead of at the gate.
    with open(path, "rb") as handle:
        if handle.read() != encoded:
            print("entry.txt failed its read-back check", file=sys.stderr)
            return 1
    print("wrote %d bytes to %s" % (len(encoded), path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
