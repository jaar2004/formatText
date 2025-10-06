#!/usr/bin/env python3
"""
Wrap plain text into lines of a specific line width.

- Reads from a file or stdin
- Writes to a file or stdout
- Preserves blank lines (paragraph breaks)
- Avoids splitting very long words by default (safer for URLs)

Usage examples:
  python wrap_text.py -w 72 -i input.txt -o output.txt
  cat input.txt | python wrap_text.py --width 80 > output.txt
  echo "some long text ..." | python wrap_text.py -w 50
"""
from __future__ import annotations

import argparse
import sys
import textwrap
from typing import List


def format_plain_text_to_line_length(
    text: str,
    line_width: int,
    *,
    break_long_words: bool = False,
    break_on_hyphens: bool = True,
) -> str:
    """Return text wrapped to the given width, preserving paragraph breaks.

    Paragraphs are defined as blocks of non-empty lines separated by one or more
    blank lines. Consecutive blank lines are preserved.
    """
    wrapper = textwrap.TextWrapper(
        width=line_width,
        expand_tabs=True,
        replace_whitespace=True,
        drop_whitespace=True,
        break_long_words=break_long_words,
        break_on_hyphens=break_on_hyphens,
    )

    original_ends_with_newline = text.endswith("\n")

    lines: List[str] = text.splitlines()
    output_lines: List[str] = []
    paragraph_lines: List[str] = []

    def flush_paragraph() -> None:
        if not paragraph_lines:
            return
        # Normalize intra-paragraph whitespace to single spaces
        paragraph_text = " ".join(line.strip() for line in paragraph_lines if line is not None)
        wrapped = wrapper.fill(paragraph_text)
        # 'wrapped' contains embedded newlines: split to integrate into output
        output_lines.extend(wrapped.splitlines())
        paragraph_lines.clear()

    for line in lines:
        if line.strip() == "":
            # End of a paragraph. First flush accumulated paragraph, then preserve blank line.
            flush_paragraph()
            output_lines.append("")
        else:
            paragraph_lines.append(line)

    # Flush trailing paragraph if present
    flush_paragraph()

    result = "\n".join(output_lines)
    # Preserve a trailing newline if the original had one, or if output ends with a paragraph
    if original_ends_with_newline:
        return result + "\n"
    return result


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Wrap plain text to a fixed line width.")
    parser.add_argument("-w", "--width", type=int, required=True, help="Target line width (columns)")
    parser.add_argument(
        "-i",
        "--input",
        default="-",
        help="Input file path, or '-' for stdin (default)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="-",
        help="Output file path, or '-' for stdout (default)",
    )
    parser.add_argument(
        "--break-long-words",
        action="store_true",
        help="Allow breaking long words (default: disabled)",
    )
    parser.add_argument(
        "--no-break-on-hyphens",
        action="store_true",
        help="Do not break on hyphens (default: break on hyphens)",
    )
    parser.add_argument(
        "--encoding",
        default="utf-8",
        help="Text encoding for input/output files (default: utf-8)",
    )
    return parser.parse_args(argv)


def main(argv: List[str]) -> int:
    args = parse_args(argv)

    try:
        if args.input == "-":
            input_text = sys.stdin.read()
        else:
            with open(args.input, "r", encoding=args.encoding, newline="") as f:
                input_text = f.read()

        wrapped_text = format_plain_text_to_line_length(
            input_text,
            args.width,
            break_long_words=args.break_long_words,
            break_on_hyphens=not args.no_break_on_hyphens,
        )

        if args.output == "-":
            sys.stdout.write(wrapped_text)
        else:
            with open(args.output, "w", encoding=args.encoding, newline="") as f:
                f.write(wrapped_text)
    except BrokenPipeError:
        # Respect Unix pipeline semantics
        try:
            sys.stdout.close()
        except Exception:
            pass
        return 0
    except Exception as exc:  # pragma: no cover
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
