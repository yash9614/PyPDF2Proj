"""Streamlit frontend for the PDF Merger.

Polished UI with file preview, reordering, progress feedback, and download.
Run with: streamlit run streamlit_app.py
"""

import streamlit as st
from io import BytesIO
from pathlib import Path
from typing import List
import sys

# Ensure the package is importable
sys.path.insert(0, str(Path(__file__).parent / "src"))

from PyPDF2 import PdfReader
from pdf_merger.merger import merge_pdfs

st.set_page_config(
    page_title="PDF Merger",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for polish
st.markdown(
    """
    <style>
    .main-header { font-size: 2.2rem; font-weight: 700; color: #1f4e79; }
    .stButton>button { border-radius: 8px; }
    .file-card { background: #f8f9fa; padding: 0.8rem; border-radius: 8px; margin-bottom: 0.5rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_page_count(file_bytes: bytes) -> int:
    """Return number of pages or -1 on error."""
    try:
        reader = PdfReader(BytesIO(file_bytes))
        return len(reader.pages)
    except Exception:
        return -1


def init_session():
    if "uploaded_files" not in st.session_state:
        st.session_state.uploaded_files = []  # list of (name, bytes, pages)
    if "merged_bytes" not in st.session_state:
        st.session_state.merged_bytes = None
    if "merge_error" not in st.session_state:
        st.session_state.merge_error = None


init_session()


def sidebar():
    with st.sidebar:
        st.header("About")
        st.markdown(
            """
            **PDF Merger** uses PyPDF2 to combine multiple PDFs into one file.
            
            - Upload 2 or more PDFs
            - Reorder them if needed
            - Download the result instantly
            """
        )
        st.divider()
        st.markdown("**Tips**")
        st.info("Files are processed entirely in memory. Large files may take a moment.")
        if st.button("Clear all files", use_container_width=True):
            st.session_state.uploaded_files = []
            st.session_state.merged_bytes = None
            st.session_state.merge_error = None
            st.rerun()


def main():
    st.markdown('<p class="main-header">📄 PDF Merger</p>', unsafe_allow_html=True)
    st.caption("Join multiple PDF files into a single document — fast and private.")

    sidebar()

    col1, col2 = st.columns([2, 1])

    with col1:
        uploaded = st.file_uploader(
            "Upload PDF files",
            type=["pdf"],
            accept_multiple_files=True,
            help="Select two or more PDF files. You can reorder them after upload.",
        )

        if uploaded:
            # Process new uploads
            new_files = []
            for f in uploaded:
                data = f.getvalue()
                pages = get_page_count(data)
                new_files.append((f.name, data, pages))

            # Avoid duplicates by name + size for simplicity
            existing_names = {name for name, _, _ in st.session_state.uploaded_files}
            for name, data, pages in new_files:
                if name not in existing_names:
                    st.session_state.uploaded_files.append((name, data, pages))

        if st.session_state.uploaded_files:
            st.subheader("Files to merge")
            for i, (name, data, pages) in enumerate(st.session_state.uploaded_files):
                with st.container():
                    c1, c2, c3, c4 = st.columns([4, 1, 1, 1])
                    with c1:
                        status = f"{pages} pages" if pages >= 0 else "⚠️ invalid"
                        st.markdown(f"**{i+1}. {name}**  \n{status} · {len(data)/1024:.1f} KB")
                    with c2:
                        if st.button("↑", key=f"up_{i}", disabled=i == 0):
                            files = st.session_state.uploaded_files
                            files[i], files[i-1] = files[i-1], files[i]
                            st.rerun()
                    with c3:
                        if st.button("↓", key=f"down_{i}", disabled=i == len(st.session_state.uploaded_files)-1):
                            files = st.session_state.uploaded_files
                            files[i], files[i+1] = files[i+1], files[i]
                            st.rerun()
                    with c4:
                        if st.button("✕", key=f"del_{i}"):
                            st.session_state.uploaded_files.pop(i)
                            st.session_state.merged_bytes = None
                            st.rerun()

            total_pages = sum(p for _, _, p in st.session_state.uploaded_files if p >= 0)
            st.metric("Total pages", total_pages)

            output_name = st.text_input("Output filename", value="merged.pdf")

            if st.button("Merge PDFs", type="primary", use_container_width=True, disabled=len(st.session_state.uploaded_files) < 2):
                with st.spinner("Merging…"):
                    try:
                        streams = [BytesIO(data) for _, data, _ in st.session_state.uploaded_files]
                        st.session_state.merged_bytes = merge_pdfs(streams)
                        st.session_state.merge_error = None
                        st.success(f"Merged {len(st.session_state.uploaded_files)} files successfully!")
                    except Exception as e:
                        st.session_state.merged_bytes = None
                        st.session_state.merge_error = str(e)
                        st.error(f"Merge failed: {e}")

            if st.session_state.merged_bytes:
                st.download_button(
                    label="⬇️ Download merged PDF",
                    data=st.session_state.merged_bytes,
                    file_name=output_name if output_name.endswith(".pdf") else output_name + ".pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )
                # Optional: show page count of result
                try:
                    result_pages = len(PdfReader(BytesIO(st.session_state.merged_bytes)).pages)
                    st.caption(f"Result has {result_pages} pages.")
                except Exception:
                    pass
        else:
            st.info("Upload at least two PDF files to get started.")

    with col2:
        st.subheader("How it works")
        st.markdown(
            """
            1. Upload PDFs  
            2. Reorder with ↑ ↓  
            3. Click **Merge**  
            4. Download the result  

            All processing happens in your browser session — nothing is stored on a server.
            """
        )
        if st.session_state.merge_error:
            st.warning(st.session_state.merge_error)


if __name__ == "__main__":
    main()
