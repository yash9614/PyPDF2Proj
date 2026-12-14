"""FastAPI web application for PDF merging."""

from io import BytesIO
from pathlib import Path
from typing import List

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import Response, HTMLResponse
from fastapi.staticfiles import StaticFiles

from pdf_merger.merger import merge_pdfs

app = FastAPI(
    title="PDF Merger",
    description="Merge multiple PDFs into one using PyPDF2",
    version="0.1.0",
)

# Optional: serve a simple UI
try:
    app.mount("/static", StaticFiles(directory="app/static"), name="static")
except Exception:
    pass  # static dir may not exist


@app.get("/", response_class=HTMLResponse)
async def index():
    """Simple upload form."""
    html = """
    <!DOCTYPE html>
    <html>
    <head><title>PDF Merger</title></head>
    <body>
        <h1>PDF Merger</h1>
        <form action="/merge" method="post" enctype="multipart/form-data">
            <input type="file" name="files" multiple accept=".pdf" required>
            <button type="submit">Merge PDFs</button>
        </form>
        <p>Select two or more PDF files to merge them into one.</p>
    </body>
    </html>
    """
    return HTMLResponse(content=html)


@app.post("/merge")
async def merge_endpoint(files: List[UploadFile] = File(...)):
    """
    Merge uploaded PDF files and return the combined PDF.
    """
    if len(files) < 2:
        raise HTTPException(status_code=400, detail="At least 2 PDF files required")

    pdf_streams = []
    for f in files:
        if not f.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail=f"Not a PDF: {f.filename}")
        content = await f.read()
        pdf_streams.append(BytesIO(content))

    try:
        merged_bytes = merge_pdfs(pdf_streams)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Merge failed: {e}")

    return Response(
        content=merged_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=merged.pdf"},
    )


@app.get("/health")
async def health():
    return {"status": "ok"}
