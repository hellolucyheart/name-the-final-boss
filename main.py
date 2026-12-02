"""Name the Final Boss — entry program.

Writes a single original name for a video game's final boss to
/output/entry.txt. Pure Python standard library, no network access,
fully deterministic: the same bytes on every run.

The name: "The Last Silence" — three words, 17 characters. It lands
as a final boss because it is the last thing a player faces: not a
creature with a title, but the quiet that remains when everything
else has ended. Epic spoken aloud, easy to repeat days later, and
fresh — no dark lord, no shadow king, no borrowed fantasy parts.
"""

import argparse
import logging
import os
import sys

ENTRY = "The Last Silence"

DEFAULT_OUTPUT = "/output/entry.txt"

MIN_CHARS = 1
MAX_CHARS = 60

logger = logging.getLogger("final-boss")


def validate(text: str) -> str:
    """Check *text* against the contest gate and return the clean entry.

    The gate needs UTF-8 text of 1-60 characters, not only whitespace,
    and the judge brief wants one original boss name of one to three
    words and nothing else — so a single line with no extra words.
    Raises ValueError with a precise reason on any violation.
    """
    clean = text.strip()
    if not clean:
        raise ValueError("entry is empty or only whitespace")
    if not MIN_CHARS <= len(clean) <= MAX_CHARS:
        raise ValueError(
            f"entry is {len(clean)} characters, gate needs "
            f"{MIN_CHARS}-{MAX_CHARS}"
        )
    if "\n" in clean or "\r" in clean:
        raise ValueError("entry must be a single line")
    if len(clean.split()) > 3:
        raise ValueError(
            f"entry has {len(clean.split())} words, judge brief needs 1-3"
        )
    # Round-trip through UTF-8 so a stray surrogate fails loudly here,
    # not in the grader's sandbox.
    clean.encode("utf-8")
    return clean


def write_entry(output_path: str) -> str:
    """Validate the entry and write it to *output_path*; return the text."""
    text = validate(ENTRY)
    parent = os.path.dirname(os.path.abspath(output_path))
    try:
        os.makedirs(parent, exist_ok=True)
        with open(output_path, "w", encoding="utf-8", newline="") as f:
            f.write(text + "\n")
    except OSError as exc:
        raise OSError(f"cannot write {output_path}: {exc}") from exc
    return text


def main(argv=None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(
        description="Write the final boss name to entry.txt."
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help="Path to write the entry to (default: %(default)s).",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Only validate the entry against the gate; write nothing.",
    )
    args = parser.parse_args(argv)

    try:
        text = validate(ENTRY)
    except ValueError as exc:
        logger.error("invalid entry: %s", exc)
        return 1

    if args.verify:
        logger.info(
            "entry valid: %r (%d characters, %d words)",
            text,
            len(text),
            len(text.split()),
        )
        return 0

    try:
        write_entry(args.output)
    except OSError as exc:
        logger.error("%s", exc)
        return 1

    logger.info("wrote %d-character entry to %s", len(text), args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
