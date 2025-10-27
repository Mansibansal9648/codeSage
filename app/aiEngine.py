import openai, os
openai.api_key = os.getenv("OPENAI_API_KEY")

def ai_review(title, description, files):
    try:
        prompt = f"""
Review this PR for a senior developer:
Title: {title}
Description: {description}
Files: {files}
Provide suggestions for improvement, missing tests, or clarity issues.
"""
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"No AI feedback available. ({str(e)})"
