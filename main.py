from fastapi import FastAPI, File, UploadFile, Form, HTTPException
import os
import uuid
import tools
from crewai import Crew, Process
from agents import financial_analyst
from task import analyze_financial_document

app = FastAPI(title="Financial Document Analyzer")


def run_crew(query: str, file_path: str):
    """Run CrewAI workflow"""

    financial_crew = Crew(
        agents=[financial_analyst],
        tasks=[analyze_financial_document],
        process=Process.sequential,
    )

    # PASS FILE PATH INTO CREW CONTEXT (FIX)
    tools.CURRENT_FILE_PATH = file_path

    result = financial_crew.kickoff({
        "query": query
    })
    return result


@app.get("/")
async def root():
    return {"message": "Financial Document Analyzer API is running"}


@app.post("/analyze")
async def analyze_financial_document_api(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights")
):

    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"

    try:
        os.makedirs("data", exist_ok=True)

        with open(file_path, "wb") as f:
            f.write(await file.read())

        if not query:
            query = "Analyze this financial document for investment insights"

        response = run_crew(query=query.strip(), file_path=file_path)

        return {
            "status": "success",
            "query": query,
            "analysis": str(response),
            "file_processed": file.filename
        }

    except Exception as e:
        import traceback
        traceback.print_exc()   # <-- shows REAL CrewAI error
        raise e

    finally:
        if os.path.exists(file_path):
            os.remove(file_path)