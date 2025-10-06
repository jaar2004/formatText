#!/usr/bin/env python3
"""
Format text into lines of a specific width.

Usage examples:
  # From stdin to stdout at width 72
  echo "Some long text..." | python3 format_text.py -w 72

  # Format a file and write to another file
  python3 format_text.py -w 72 -i input.txt -o output.txt

Defaults:
  - Preserves paragraphs (blank lines separate paragraphs)
  - Does not break long words unless --break-long-words is provided
  - Breaks on hyphens by default
"""

import argparse
import re
import sys
import textwrap
from typing import Optional, List


def format_text(
    text: str,
    *,
    width: int,
    break_long_words: bool = False,
    break_on_hyphens: bool = True,
    keep_paragraphs: bool = True,
    initial_indent: str = "",
    subsequent_indent: str = "",
    expand_tabs: bool = True,
    replace_whitespace: bool = True,
    drop_whitespace: bool = True,
) -> str:
    """Return the text wrapped to the given width.

    When keep_paragraphs is True, blank lines are preserved and each
    paragraph is wrapped independently.
    """
    wrapper = textwrap.TextWrapper(
        width=width,
        expand_tabs=expand_tabs,
        replace_whitespace=replace_whitespace,
        drop_whitespace=drop_whitespace,
        break_long_words=break_long_words,
        break_on_hyphens=break_on_hyphens,
        initial_indent=initial_indent,
        subsequent_indent=subsequent_indent,
    )

    if keep_paragraphs:
        # Split on one or more blank lines; keep paragraphs separate
        paragraphs = re.split(r"\n\s*\n", text.strip())
        wrapped_paragraphs = []
        for paragraph in paragraphs:
            # Normalize internal newlines within a paragraph to spaces, then wrap
            normalized = " ".join(paragraph.splitlines())
            wrapped_paragraphs.append(wrapper.fill(normalized))
        return "\n\n".join(wrapped_paragraphs)

    normalized = " ".join(text.splitlines())
    return wrapper.fill(normalized)


def read_input(path: str, encoding: str) -> str:
    if path == "-" or path == "":
        return sys.stdin.read()
    with open(path, "r", encoding=encoding, errors="replace") as f:
        return f.read()


def write_output(path: str, content: str, encoding: str) -> None:
    if path == "-" or path == "":
        sys.stdout.write(content)
        if not content.endswith("\n"):
            sys.stdout.write("\n")
        sys.stdout.flush()
        return
    with open(path, "w", encoding=encoding, errors="replace") as f:
        f.write(content)
        if not content.endswith("\n"):
            f.write("\n")


def int_greater_than_zero(value: str) -> int:
    try:
        ivalue = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("width must be an integer") from exc
    if ivalue <= 0:
        raise argparse.ArgumentTypeError("width must be > 0")
    return ivalue


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Format text into lines of a specific width.",
    )
    parser.add_argument(
        "-w",
        "--width",
        type=int_greater_than_zero,
        default=80,
        help="Target line width in columns (default: 80).",
    )
    parser.add_argument(
        "-i",
        "--input",
        dest="input_path",
        default="-",
        help="Input file path or - for stdin (default: -).",
    )
    parser.add_argument(
        "-o",
        "--output",
        dest="output_path",
        default="-",
        help="Output file path or - for stdout (default: -).",
    )
    parser.add_argument(
        "--break-long-words",
        action="store_true",
        default=False,
        help="Allow breaking words longer than the width.",
    )
    parser.add_argument(
        "--no-break-on-hyphens",
        dest="break_on_hyphens",
        action="store_false",
        help="Do not break words at existing hyphens.",
    )
    parser.set_defaults(break_on_hyphens=True)
    parser.add_argument(
        "--no-keep-paragraphs",
        dest="keep_paragraphs",
        action="store_false",
        help="Treat the whole text as a single paragraph.",
    )
    parser.set_defaults(keep_paragraphs=True)
    parser.add_argument(
        "--initial-indent",
        default="",
        help="String to prepend to the first line of each wrapped paragraph.",
    )
    parser.add_argument(
        "--subsequent-indent",
        default="",
        help="String to prepend to all lines after the first.",
    )
    parser.add_argument(
        "--no-expand-tabs",
        dest="expand_tabs",
        action="store_false",
        help="Do not expand tab characters to spaces.",
    )
    parser.set_defaults(expand_tabs=True)
    parser.add_argument(
        "--no-replace-whitespace",
        dest="replace_whitespace",
        action="store_false",
        help="Do not collapse runs of whitespace to single spaces.",
    )
    parser.set_defaults(replace_whitespace=True)
    parser.add_argument(
        "--no-drop-whitespace",
        dest="drop_whitespace",
        action="store_false",
        help="Do not drop leading/trailing whitespace when wrapping.",
    )
    parser.set_defaults(drop_whitespace=True)
    parser.add_argument(
        "--encoding",
        default="utf-8",
        help="Text encoding for files (default: utf-8).",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    try:
        raw_text = read_input(args.input_path, args.encoding)
    except Exception as err:  # noqa: BLE001
        print(f"Error reading input: {err}", file=sys.stderr)
        return 2

    try:
        formatted = format_text(
            text=raw_text,
            width=args.width,
            break_long_words=args.break_long_words,
            break_on_hyphens=args.break_on_hyphens,
            keep_paragraphs=args.keep_paragraphs,
            initial_indent=args.initial_indent,
            subsequent_indent=args.subsequent_indent,
            expand_tabs=args.expand_tabs,
            replace_whitespace=args.replace_whitespace,
            drop_whitespace=args.drop_whitespace,
        )
    except Exception as err:  # noqa: BLE001
        print(f"Error formatting text: {err}", file=sys.stderr)
        return 3

    try:
        write_output(args.output_path, formatted, args.encoding)
    except Exception as err:  # noqa: BLE001
        print(f"Error writing output: {err}", file=sys.stderr)
        return 4

    return 0


if __name__ == "__main__":
    sys.exit(main())
