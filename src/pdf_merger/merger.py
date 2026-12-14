"""Core PDF merging functionality using PyPDF2."""

from pathlib import Path
from typing import List, Union, BinaryIO
from PyPDF2 import PdfWriter


def merge_pdfs(
    input_paths: List[Union[str, Path, BinaryIO]],
    output_path: Union[str, Path] = None,
) -> bytes:
    """
    Merge multiple PDF files into one.

    Args:
        input_paths: List of paths or file-like objects to PDF files.
        output_path: Optional path to write the merged PDF. If None, returns bytes.

    Returns:
        The merged PDF as bytes (always), and writes to output_path if provided.

    Raises:
        ValueError: If no valid PDFs provided or merge fails.
    """
    if not input_paths:
        raise ValueError("No input PDFs provided")

    writer = PdfWriter()

    for item in input_paths:
        try:
            writer.append(item)
        except Exception as e:
            raise ValueError(f"Failed to append PDF: {item}: {e}") from e

    if output_path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "wb") as f:
            writer.write(f)

    # Always return bytes for flexibility (API use)
    from io import BytesIO
    buffer = BytesIO()
    writer.write(buffer)
    return buffer.getvalue()
