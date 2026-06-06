# main.py
# FastAPI REST API for AI Research Assistant

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import tempfile
import os
import time
import logging
from dotenv import load_dotenv

load_dotenv()

# logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s — %(name)s — %(levelname)s — %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("research.log")
    ]
)
logger = logging.getLogger(__name__)

from src.parser import extract_text, truncate_for_context
from src.chat import run_analysis
from src.formatter import format_results

# FastAPI app
app = FastAPI(
    title="AI Research Assistant",
    description="Multi-agent research paper analyser using AutoGen — 4 AI agents debate and analyse any research paper",
    version="1.0.0"
)


# request model for text input
class TextRequest(BaseModel):
    raw_text: Optional[str] = None
    arxiv_id: Optional[str] = None
    url: Optional[str] = None


# health check
@app.get("/health")
async def health_check():
    logger.info("Health check called")
    return {
        "status": "healthy",
        "service": "AI Research Assistant",
        "version": "1.0.0",
        "agents": ["Reader", "Critic", "Implementer", "Summariser"]
    }


# analyse from text, arxiv ID, or URL
@app.post("/analyse")
async def analyse_text(request: TextRequest):
    logger.info(f"Analysis request — arxiv: {request.arxiv_id}, url: {request.url}, text: {bool(request.raw_text)}")

    if not any([request.raw_text, request.arxiv_id, request.url]):
        raise HTTPException(
            status_code=400,
            detail="Provide one of: raw_text, arxiv_id, or url"
        )

    try:
        start_time = time.time()

        # extract text
        paper_text = extract_text(
            raw_text=request.raw_text,
            arxiv_id=request.arxiv_id,
            url=request.url
        )

        # truncate for context window
        paper_text = truncate_for_context(paper_text, max_chars=8000)

        logger.info(f"Paper extracted — {len(paper_text)} chars")

        # run multi-agent analysis
        results = run_analysis(paper_text)

        processing_time = time.time() - start_time

        # format output
        formatted = format_results(
            conversation=results["conversation"],
            verdict=results["verdict"],
            paper_text=paper_text,
            processing_time=processing_time
        )

        logger.info(f"Analysis complete in {processing_time:.2f}s")
        return JSONResponse(content=formatted)

    except Exception as e:
        logger.error(f"Analysis failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# analyse from PDF upload
@app.post("/analyse-pdf")
async def analyse_pdf(pdf: UploadFile = File(...)):
    logger.info(f"PDF upload — filename: {pdf.filename}")

    if not pdf.filename.endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files accepted"
        )

    try:
        start_time = time.time()

        # save to temp file
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as tmp:
            content = await pdf.read()
            tmp.write(content)
            tmp_path = tmp.name

        # extract text
        paper_text = extract_text(pdf_path=tmp_path)
        paper_text = truncate_for_context(paper_text, max_chars=8000)

        logger.info(f"PDF extracted — {len(paper_text)} chars")

        # run analysis
        results = run_analysis(paper_text)
        processing_time = time.time() - start_time

        formatted = format_results(
            conversation=results["conversation"],
            verdict=results["verdict"],
            paper_text=paper_text,
            processing_time=processing_time
        )

        logger.info(f"PDF analysis complete in {processing_time:.2f}s")
        return JSONResponse(content=formatted)

    except Exception as e:
        logger.error(f"PDF analysis failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


# quick info endpoint — no agents needed
@app.get("/info")
async def api_info():
    return {
        "name": "AI Research Assistant",
        "description": "4 AutoGen agents analyse research papers",
        "agents": {
            "Reader": "Extracts methodology, results, and contributions",
            "Critic": "Challenges claims and scores credibility",
            "Implementer": "Writes Python implementation sketch",
            "Summariser": "Produces final structured verdict"
        },
        "endpoints": {
            "POST /analyse": "Analyse via text, arxiv ID, or URL",
            "POST /analyse-pdf": "Analyse via PDF upload",
            "GET /health": "Check API status",
            "GET /info": "API information"
        },
        "example": {
            "arxiv_id": "1706.03762",
            "description": "Attention Is All You Need"
        }
    }