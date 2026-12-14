"""CLI driver for the PDF merger."""

import argparse
import sys
from pathlib import Path

from pdf_merger.merger import merge_pdfs


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Merge multiple PDF files into one using PyPDF2"
    )
    parser.add_argument(
        "inputs",
        nargs="+",
        type=Path,
        help="Input PDF file paths",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("merged.pdf"),
        help="Output PDF path (default: merged.pdf)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print progress",
    )

    args = parser.parse_args()

    # Validate inputs exist
    missing = [p for p in args.inputs if not p.exists()]
    if missing:
        print(f"Error: Missing files: {', '.join(str(p) for p in missing)}", file=sys.stderr)
        sys.exit(1)

    if args.verbose:
        print(f"Merging {len(args.inputs)} PDFs...")
        for p in args.inputs:
            print(f"  - {p}")

    try:
        merge_pdfs(args.inputs, args.output)
        print(f"Successfully merged into: {args.output.resolve()}")
    except Exception as e:
        print(f"Error during merge: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
