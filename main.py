#!/usr/bin/env python3
"""Entry generator for the make.fun 'Your Session Has Expired' bounty."""

import argparse
import os
from pathlib import Path

ENTRY_LINE = (
    "Your session expired, so we deleted your unsaved work to protect it from you. "
    "Please log in again to lose it properly."
)


def validate_entry_text(text: str) -> None:
    """Validate that the entry text is a non-blank single line within 1..199 chars."""
    if not (1 <= len(text) <= 199):
        raise ValueError(f"Entry length must be between 1 and 199 characters, got {len(text)}.")
    if not text.strip():
        raise ValueError("Entry text must not consist only of whitespace.")
    if "\n" in text or "\r" in text or len(text.splitlines()) != 1:
        raise ValueError("Entry text must be exactly one line.")


def resolve_output_path(cli_output: str | None) -> Path:
    """Determine the target file path from --output, MAKEFUN_OUTPUT_DIR, or /output."""
    if cli_output:
        target = Path(cli_output)
        if cli_output.endswith(("/", os.sep)) or (target.exists() and target.is_dir()):
            return target / "entry.txt"
        return target

    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    output_dir = env_dir or "/output"
    return Path(output_dir) / "entry.txt"


def verify_written_file(path: Path, expected: str) -> None:
    """Read back the written artifact and verify UTF-8 decoding, line count, and length."""
    if not path.is_file():
        raise OSError(f"Expected output file was not created: {path}")

    raw_bytes = path.read_bytes()
    try:
        decoded = raw_bytes.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError(f"Written file {path} is not valid UTF-8.") from exc

    validate_entry_text(decoded)
    if len(decoded) != len(expected):
        raise ValueError(
            f"Written length mismatch in {path}: expected {len(expected)} chars, got {len(decoded)}."
        )
    if decoded != expected:
        raise ValueError(f"Written contents in {path} do not match ENTRY_LINE.")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line options."""
    parser = argparse.ArgumentParser(
        description="Write the expired-session bounty entry line to entry.txt."
    )
    parser.add_argument(
        "--output",
        help="Optional output file path (or directory) overriding MAKEFUN_OUTPUT_DIR.",
    )
    return parser.parse_args(argv)


def main() -> int:
    args = parse_args()
    validate_entry_text(ENTRY_LINE)

    output_path = resolve_output_path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(ENTRY_LINE, encoding="utf-8")
    os.chmod(output_path, 0o644)
    verify_written_file(output_path, ENTRY_LINE)

    print(output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
