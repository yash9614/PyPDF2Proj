# PDF Merger

A simple Python tool to merge multiple PDF files into one using [PyPDF2](https://pypdf2.readthedocs.io/).

Includes:
- Core merger library
- CLI driver program
- FastAPI web API
- Polished Streamlit frontend (`streamlit_app.py`)
- `templates.py` for documenting and scaffolding the folder structure

## Project Structure

```mermaid
graph TD
    A[PDF Merger] --> B[src/pdf_merger]
    B --> B1[merger.py<br/>core logic]
    B --> B2[cli.py<br/>driver]
    A --> C[app/main.py<br/>FastAPI]
    A --> D[streamlit_app.py<br/>Streamlit UI]
    A --> E[templates.py<br/>structure helper]
    A --> F[samples/<br/>test PDFs]
    A --> G[pyproject.toml]
```

## Installation

This project uses [uv](https://docs.astral.sh/uv/).

```bash
# Clone and enter
git clone https://github.com/yash9614/PyPDF2Proj.git
cd PyPDF2Proj

# Install dependencies (system or in a venv)
uv pip install -e .

# Or just the runtime deps
uv pip install PyPDF2 fastapi uvicorn python-multipart streamlit
```

For development samples you can also install `reportlab`.

## Usage

### CLI Driver

```bash
# From project root (with src on PYTHONPATH, or after pip install -e .)
PYTHONPATH=src python src/pdf_merger/cli.py samples/sample1.pdf samples/sample2.pdf -o merged.pdf --verbose

# Or if installed
pdf-merger samples/*.pdf -o combined.pdf
```

### Streamlit UI (recommended for interactive use)

```bash
streamlit run streamlit_app.py
```

Features:
- Multi-file upload with page-count preview
- Drag-free reordering (↑ / ↓ buttons)
- Live total page count
- One-click merge + download
- Clear-all and error handling
- Runs entirely in memory

### FastAPI Web App

```bash
PYTHONPATH=src uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/ for a simple upload form, or POST to `/merge` with multiple files.

Example with curl:

```bash
curl -X POST http://127.0.0.1:8000/merge \
  -F "files=@samples/sample1.pdf" \
  -F "files=@samples/sample2.pdf" \
  -o merged.pdf
```

### Scaffolding

```bash
python templates.py
```

This prints the intended structure and creates any missing directories/stubs.

## Generating Test PDFs

```bash
# Requires reportlab
python -c "
from reportlab.pdfgen import canvas
from pathlib import Path
p = Path('samples')
p.mkdir(exist_ok=True)
for i in range(1, 4):
    c = canvas.Canvas(str(p / f'sample{i}.pdf'))
    c.drawString(100, 700, f'Sample page {i}')
    c.showPage()
    c.save()
"
```

## License

Apache License 2.0 — see LICENSE file.
