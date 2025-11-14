def create_html_report(data: dict):
    scores = data["scores"]

    html = f"""
    <html>
    <body style="font-family: Arial; padding: 20px;">
        <h1>🤖 CodeSage PR Review</h1>

        <h2>Scores</h2>
        <ul>
            <li><b>Title:</b> {scores.get("title", 0)}/10</li>
            <li><b>Description:</b> {scores.get("description", 0)}/10</li>
            <li><b>Code Quality:</b> {scores.get("code", 0)}/10</li>
        </ul>

        <h2>Summary</h2>
        <p>{data.get("summary", "No summary available.")}</p>

        <h2>Suggestions</h2>
        <ul>
            {''.join([f"<li>{s}</li>" for s in data.get('suggestions', [])])}
        </ul>
    </body>
    </html>
    """

    return html
