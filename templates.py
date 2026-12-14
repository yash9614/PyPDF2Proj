"""
templates.py

This module defines the project folder structure and can be used to scaffold
or document the layout of the PDF Merger project.

Run with: python templates.py   (creates missing directories)
"""

from pathlib import Path

# Desired folder structure (relative to project root)
STRUCTURE = {
    "src/pdf_merger": [
        "__init__.py",
        "merger.py",
        "cli.py",
    ],
    "app": [
        "main.py",
    ],
    "samples": [],
    "tests": [],
    # streamlit_app.py lives at project root
}


def create_structure(base: Path = Path(".")) -> None:
    """Create the folder structure if it does not exist."""
    for folder, files in STRUCTURE.items():
        folder_path = base / folder
        folder_path.mkdir(parents=True, exist_ok=True)
        print(f"Ensured directory: {folder_path}")

        for fname in files:
            fpath = folder_path / fname
            if not fpath.exists():
                fpath.touch()
                print(f"  Created stub: {fpath}")


def print_structure() -> None:
    """Print the intended structure."""
    print("PDF Merger project structure:")
    for folder, files in STRUCTURE.items():
        print(f"  {folder}/")
        for f in files:
            print(f"    {f}")
    print("  pyproject.toml")
    print("  README.md")
    print("  .gitignore")
    print("  streamlit_app.py")


if __name__ == "__main__":
    print_structure()
    print("\nCreating directories...")
    create_structure()
    print("Done.")
