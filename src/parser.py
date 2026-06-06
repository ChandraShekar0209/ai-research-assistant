# src/parser.py
# Extracts text from research papers — PDF, URL, or ArXiv ID

import requests
import logging
import arxiv
from pypdf import PdfReader
import tempfile
import os

logger = logging.getLogger(__name__)


def extract_from_pdf(file_path: str) -> str:
    """Extract text from a PDF file"""
    logger.info(f"Extracting text from PDF: {file_path}")

    reader = PdfReader(file_path)
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    logger.info(f"Extracted {len(text)} characters from PDF")
    return text.strip()


def extract_from_url(url: str) -> str:
    """Download and extract text from a PDF URL"""
    logger.info(f"Downloading paper from URL: {url}")

    response = requests.get(url, timeout=30)
    response.raise_for_status()

    # save to temp file
    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    ) as tmp:
        tmp.write(response.content)
        tmp_path = tmp.name

    try:
        text = extract_from_pdf(tmp_path)
    finally:
        os.unlink(tmp_path)

    return text


def extract_from_arxiv(arxiv_id: str) -> str:
    """Fetch and extract paper from ArXiv ID"""
    logger.info(f"Fetching paper from ArXiv: {arxiv_id}")

    search = arxiv.Search(id_list=[arxiv_id])
    paper = next(search.results())

    logger.info(f"Found paper: {paper.title}")

    # download PDF
    with tempfile.TemporaryDirectory() as tmp_dir:
        paper.download_pdf(dirpath=tmp_dir, filename="paper.pdf")
        pdf_path = os.path.join(tmp_dir, "paper.pdf")
        text = extract_from_pdf(pdf_path)

    return f"Title: {paper.title}\n\nAuthors: {', '.join(str(a) for a in paper.authors)}\n\nAbstract: {paper.summary}\n\n{text}"


def extract_text(
    pdf_path: str = None,
    url: str = None,
    arxiv_id: str = None,
    raw_text: str = None
) -> str:
    """
    Main extraction function — handles all input types.
    Priority: raw_text > pdf_path > arxiv_id > url
    """

    if raw_text:
        logger.info("Using raw text input")
        return raw_text.strip()

    if pdf_path:
        return extract_from_pdf(pdf_path)

    if arxiv_id:
        return extract_from_arxiv(arxiv_id)

    if url:
        return extract_from_url(url)

    raise ValueError("Must provide one of: pdf_path, url, arxiv_id, raw_text")


def truncate_for_context(text: str, max_chars: int = 12000) -> str:
    """
    Truncate text to fit in LLM context window.
    12000 chars is roughly 3000 tokens — safe for gpt-4o-mini
    """
    if len(text) <= max_chars:
        return text

    logger.warning(
        f"Paper too long ({len(text)} chars) — truncating to {max_chars}"
    )

    return text[:max_chars] + "\n\n[Paper truncated due to length...]"