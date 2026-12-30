import os
import ast
import json
from typing import List, Literal, Optional
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException

load_dotenv(override=True)

client = OpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key=os.getenv("GEMINI_API_KEY", "test-key"),
)

app = FastAPI(title="AI Code Guard API", version="1.0.0")

class CodeReviewRequest(BaseModel):
    language: str = Field(..., json_schema_extra={"example": "python"})
    code_snippet: str = Field(..., min_length=5, json_schema_extra={"example": "def divide(a, b):\n    return a / b"})
    context: Optional[str] = Field(None, json_schema_extra={"example": "Billing calculation"})

class CodeReviewResponse(BaseModel):
    summary: str
    issues_found: List[str]
    severity: Literal["low", "medium", "high"]
    suggested_fix: str
    syntax_verified: bool
    verification_note: str

def verify_python_syntax(code: str) -> tuple[bool, str]:
    try:
        ast.parse(code)
        return True, "Suggested fix passed Python AST syntax verification."
    except SyntaxError as e:
        return False, f"AI hallucination warning: Syntax error on line {e.lineno}: {e.msg}"

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/analyze", response_model=CodeReviewResponse)
def analyze_code(request: CodeReviewRequest):
    try:
        response = client.chat.completions.create(
            model="gemini-2.5-flash",
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": """You are a code reviewer. Return ONLY valid JSON with these exact keys:
                    {
                      "summary": "1-sentence overview",
                      "issues_found": ["issue 1", "issue 2"],
                      "severity": "low" | "medium" | "high",
                      "suggested_fix": "complete fixed Python code without markdown backticks"
                    }"""
                },
                {
                    "role": "user",
                    "content": f"Language: {request.language}\nContext: {request.context}\nCode:\n{request.code_snippet}"
                }
            ],
            temperature=0.2,
        )
        raw_data = json.loads(response.choices[0].message.content)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"LLM service error: {str(e)}")

    suggested_fix = raw_data.get("suggested_fix", "")
    is_valid, note = verify_python_syntax(suggested_fix)

    return CodeReviewResponse(
        summary=raw_data.get("summary", "Analysis complete."),
        issues_found=raw_data.get("issues_found", []),
        severity=raw_data.get("severity", "low"),
        suggested_fix=suggested_fix,
        syntax_verified=is_valid,
        verification_note=note,
    )
