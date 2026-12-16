#!/usr/bin/env python3
"""
Clean a Project Gutenberg plain-text novel.

For this book, the story begins at "CHAPTER 1." and ends at the standalone
"The End" line. Front matter and Project Gutenberg's license are excluded.
"""

import argparse
import re
from pathlib import Path


def clean_book(input_path: Path, output_path: Path) -> None:
    text = input_path.read_text(encoding="utf-8-sig")

    # Keep the story only: discard everything before Chapter 1.
    start_match = re.search(
        r"(?im)^[ \t]*CHAPTER[ \t]+1\.[ \t]*$",
        text,
    )
    if not start_match:
        raise ValueError('Could not find the story start: "CHAPTER 1."')

    # Stop at the book's standalone "The End" line, before Gutenberg notices.
    end_match = re.search(
        r"(?im)^[ \t]*The End[ \t]*$",
        text[start_match.start():],
    )
    if not end_match:
        raise ValueError('Could not find the story ending: "The End"')

    story_start = start_match.start()
    story_end = start_match.start() + end_match.end()
    story = text[story_start:story_end]

    # Remove bracketed material, including illustration captions/placeholders.
    # DOTALL also handles bracketed content that spans multiple lines.
    story = re.sub(r"\[.*?\]", "", story, flags=re.DOTALL)

    # Remove trailing whitespace and excessive blank lines without joining
    # the original wrapped lines or changing the story's wording.
    story = "\n".join(line.rstrip() for line in story.splitlines())
    story = re.sub(r"\n[ \t]*\n(?:[ \t]*\n)+", "\n\n", story)
    story = story.strip() + "\n"

    output_path.write_text(story, encoding="utf-8")
    print(f"Cleaned book saved to: {output_path}")
    print(f"Characters: {len(text):,} -> {len(story):,}")
    print(f"Lines: {len(text.splitlines()):,} -> {len(story.splitlines()):,}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Remove Project Gutenberg front/back matter and bracketed content."
    )
    parser.add_argument("input", type=Path, help="Input .txt book")
    parser.add_argument(
        "-o", "--output",
        type=Path,
        help="Output .txt path (default: <input_name>_cleaned.txt)",
    )
    args = parser.parse_args()

    output = args.output or args.input.with_name(
        f"{args.input.stem}_cleaned{args.input.suffix}"
    )
    clean_book(args.input, output)


if __name__ == "__main__":
    main()
