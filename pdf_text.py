from pypdf import PdfReader


def read_pdf(pdf_path, layout=True):
    """Return all text in the PDF. Layout mode keeps table columns side by side."""
    mode = "layout" if layout else "plain"
    pages = [page.extract_text(extraction_mode=mode) for page in PdfReader(pdf_path).pages]
    text = "\n\n".join(pages).strip()
    if not text:
        raise ValueError("no text found, this is probably a scanned PDF")
    return text
