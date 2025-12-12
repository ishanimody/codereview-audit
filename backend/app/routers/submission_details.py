from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Submission, ReviewResult
from ..schemas import SubmissionDetailOut
import os
import requests

router = APIRouter(prefix="/submissions", tags=["Submissions"])

# Groq API configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")  # Set this in your environment
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.1-8b-instant"


def generate_llm_analysis(code: str, filename: str, issues: str, score: int) -> str:
    """
    Generate LLM analysis using Groq API
    """
    if not GROQ_API_KEY:
        return "LLM analysis unavailable. Please set GROQ_API_KEY environment variable."
    
    # Create prompt for LLM
    prompt = f"""You are a code review expert. Analyze the following code submission and provide detailed insights.

Filename: {filename}
Score: {score}/100
Detected Issues: {issues if issues != "No issues found" else "None"}

Code:
```
{code}
```

Please provide:
1. Overall code structure and quality assessment
2. Explanation of detected issues (if any)
3. Best practices observations
4. Specific recommendations for improvement

Keep your analysis professional, constructive, and detailed."""

    try:
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": GROQ_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert code reviewer. Provide detailed, constructive analysis."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }
        
        response = requests.post(GROQ_API_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        analysis = result["choices"][0]["message"]["content"]
        return analysis
        
    except requests.exceptions.Timeout:
        return "LLM analysis timed out. Please try again later."
    except requests.exceptions.RequestException as e:
        return f"Error generating LLM analysis: {str(e)}"
    except Exception as e:
        return f"Unexpected error: {str(e)}"


def generate_suggestions(issues: str, score: int) -> list:
    """
    Generate actionable suggestions based on issues
    """
    suggestions = []
    
    if "Syntax Error" in issues:
        suggestions.append("**Fix syntax errors**: Review the indicated lines and correct syntax issues before proceeding.")
    
    if "single-letter variable" in issues.lower():
        suggestions.append("**Use more descriptive variable names**: Replace single-letter variables with meaningful names to improve code readability.")
    
    if "Low comment density" in issues:
        suggestions.append("**Add documentation**: Include docstrings and comments to explain complex logic and function purposes.")
    
    if "eval()" in issues or "exec()" in issues:
        suggestions.append("**Remove dangerous functions**: Replace eval() and exec() with safer alternatives like ast.literal_eval() or specific parsing logic.")
    
    if "Shell execution" in issues or "os.system" in issues:
        suggestions.append("**Add error handling for missing environment variables**: Ensure the application doesn't crash if required environment variables are not set.")
    
    if "pickle" in issues.lower():
        suggestions.append("**Use safe serialization**: Replace pickle with JSON or other safer serialization methods for untrusted data.")
    
    if "Long lines" in issues or "overly long" in issues.lower():
        suggestions.append("**Break long lines**: Split lines longer than 120 characters for better readability.")
    
    if "cyclomatic complexity" in issues.lower():
        suggestions.append("**Refactor complex functions**: Break down functions with high complexity into smaller, more manageable pieces.")
    
    if "nested loop" in issues.lower() or "Too many loops" in issues:
        suggestions.append("**Optimize loops**: Consider using list comprehensions, generators, or vectorized operations to improve performance.")
    
    if score < 50:
        suggestions.append("**Consider using a configuration file**: Store project-wide settings in a dedicated configuration file (e.g., 'settings.py') for easier management.")
    
    if not suggestions:
        suggestions.append("**Great work!** Your code follows best practices. Consider adding more comprehensive error handling and documentation.")
    
    return suggestions


@router.get("/{id}/details", response_model=SubmissionDetailOut)
def get_submission_details(id: int, db: Session = Depends(get_db)):
    """
    Get detailed submission information including LLM analysis
    """
    submission = db.get(Submission, id)
    
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
    
    # Read the code file
    try:
        with open(submission.storage_path, "r", encoding="utf-8", errors="ignore") as f:
            code = f.read()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading file: {str(e)}")
    
    # Get review result
    review_result = submission.review_result
    
    if not review_result:
        raise HTTPException(status_code=404, detail="Review result not found")
    
    # Generate LLM analysis
    llm_analysis = generate_llm_analysis(
        code=code,
        filename=submission.filename,
        issues=review_result.issues,
        score=review_result.score
    )
    
    # Generate suggestions
    suggestions = generate_suggestions(review_result.issues, review_result.score)
    
    return {
        "id": submission.id,
        "filename": submission.filename,
        "language": submission.language,
        "status": submission.status,
        "created_at": submission.created_at,
        "review_result": review_result,
        "llm_analysis": llm_analysis,
        "suggestions": suggestions,
        "code": code
    }