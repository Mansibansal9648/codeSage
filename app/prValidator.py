from app.aiEngine import call_model


async def validatePr(title: str, description: str, file_analysis: dict):
    prompt = f"""
You are an AI PR reviewer. Analyze the following PR:

Title: {title}
Description: {description}
File Analysis: {file_analysis}

Return ONLY JSON in this format:

{{
  "scores": {{
    "title": <0-10>,
    "description": <0-10>,
    "code": <0-10>
  }},
  "summary": "short summary",
  "suggestions": ["point1", "point2"]
}}
"""

    result = await call_model(prompt)

    # Safe extraction (avoid KeyError)
    scores = result.get("scores", {})

    return {
        "scores": {
            "title": scores.get("title", 0),
            "description": scores.get("description", 0),
            "code": scores.get("code", 0)
        },
        "summary": result.get("summary", "No summary generated."),
        "suggestions": result.get("suggestions", [])
    }
