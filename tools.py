# tools.py

import pdfplumber
from crewai.tools import BaseTool
from typing import Type, Any
from pydantic import BaseModel, Field



# GLOBAL FILE PATH (shared with FastAPI)


CURRENT_FILE_PATH = "data/sample.pdf"



# TOOL INPUT SCHEMA


class FinancialDocumentInput(BaseModel):
    path: Any = Field(
        default="data/sample.pdf",
        description="Path to the financial PDF document"
    )



# TOOL IMPLEMENTATION


class FinancialDocumentTool(BaseTool):
    name: str = "Financial Document Reader"
    description: str = "Reads financial PDF and returns summarized content."
    args_schema: Type[BaseModel] = FinancialDocumentInput


    # SAFE PATH NORMALIZER

    def _normalize_path(self, path):

        # Case 1 — correct usage
        if isinstance(path, str):
            return path

        # Case 2 — LLM sends dictionary
        if isinstance(path, dict):
            if "value" in path:
                return path["value"]

        # Case 3 — fallback to uploaded file
        global CURRENT_FILE_PATH
        return CURRENT_FILE_PATH


    # TOOL EXECUTION (REQUIRED BY CREWAI)

    def _run(self, path=None) -> str:

        path = self._normalize_path(path)

        full_text = ""

        try:
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text() or ""
                    full_text += text + "\n"

        except Exception as e:
            return f"Error reading PDF: {str(e)}"

        if not full_text.strip():
            return "No readable text found in document."


        # PRODUCTION TOKEN FIX (CRITICAL)
        # Compress document before sending to LLM


        MAX_CHARS = 4000
        shortened = full_text[:MAX_CHARS]

        lines = shortened.split("\n")
        important_lines = []

        KEYWORDS = [
            "revenue", "profit", "income", "margin",
            "cash", "growth", "decline", "operating",
            "EPS", "deliveries", "production", "YoY",
            "guidance", "outlook"
        ]

        for line in lines:
            if any(k.lower() in line.lower() for k in KEYWORDS):
                important_lines.append(line.strip())

        # fallback if filtering too aggressive
        if len(important_lines) < 20:
            important_lines = lines[:80]

        compressed_text = "\n".join(important_lines)

        return f"""
FINANCIAL DOCUMENT EXTRACT (COMPRESSED FOR ANALYSIS)

Below are key extracted financial signals from the document:

{compressed_text}

(Full document compressed automatically to fit LLM limits.)
"""