# CodeSage: Multi-Language PR Review Assistant 🧙‍♂️

CodeSage is an intelligent Pull Request review assistant that provides automated code analysis, best practice suggestions, and AI-powered insights across multiple programming languages.

## 🌟 Features

- 🔍 **Multi-Language Support**
  - Python (using flake8)
  - JavaScript/TypeScript (using eslint)
  - Java (using checkstyle)
  - Go (using golangci-lint)
  - C/C++ (using clang-tidy)

- 📊 **Comprehensive Analysis**
  - Code quality checks
  - Naming conventions
  - Test coverage analysis
  - Exception handling patterns
  - Null pointer detection
  - Best practices enforcement

- 🤖 **AI-Powered Reviews**
  - Contextual suggestions
  - Code improvement recommendations
  - Documentation hints
  - Best practices guidance

- 📝 **PR Quality Checks**
  - Title and description analysis
  - Conventional commit format validation
  - PR size recommendations
  - Test coverage requirements

## 🚀 Getting Started

### Prerequisites

- Python 3.11 or later
- Node.js (for JavaScript/TypeScript linting)
- Java JDK (for Java code analysis)
- Go (for Go code analysis)
- Clang (for C/C++ analysis)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/codeSage.git
   cd codeSage
   ```

2. **Create and activate virtual environment**
   ```bash
   python3.11 -m venv .venv
   source .venv/bin/activate  # On Unix/macOS
   # or
   .venv\Scripts\activate  # On Windows
   ```

3. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install language-specific linters**
   ```bash
   # JavaScript/TypeScript
   npm install -g eslint prettier

   # Java
   # Download checkstyle jar (included in repo)

   # Go
   go install github.com/golangci/golangci-lint/cmd/golangci-lint@latest

   # C/C++
   brew install llvm  # On macOS
   # apt-get install clang-tidy  # On Ubuntu
   ```

5. **Configure environment variables**
   Create a `.env` file in the project root:
   ```env
   GITHUB_TOKEN=your_github_token
   OPENAI_API_KEY=your_openai_api_key  # Optional for AI features
   ```

### Usage

1. **Start the server**
   ```bash
   source .venv/bin/activate  # On Unix/macOS
   # or
   .venv\Scripts\activate  # On Windows
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Configure GitHub Webhook**
   - Go to your repository settings
   - Add webhook: `http://your-server:8000/webhook/github`
   - Select events: Pull requests
   - Set content type to: application/json

3. **Create a Pull Request**
   - The bot will automatically analyze your PR
   - Review comments will be posted with suggestions
   - Follow the recommendations to improve code quality

## 🛠️ Configuration

### Custom Linting Rules

Modify language-specific configurations in `app/codeAnalyzer.py`:
```python
LANG_LINTERS = {
    ".py": ["flake8", "{file}"],
    ".js": ["eslint", "{file}"],
    # ...
}
```

### Custom Analysis Patterns

Add or modify code analysis patterns in `PATTERNS`:
```python
PATTERNS = {
    "python": {
        "null_check": r"if\s+\w+\s+(?:is|==)\s+None",
        # ...
    }
}
```

## 🤝 Contributing

Contributions are welcome! Please read our contributing guidelines before submitting pull requests.

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Authors

- Initial work - [Mansibansal9648]

## 🙏 Acknowledgments

- OpenAI for AI suggestions
- FastAPI for the web framework
- All the amazing linting tools used in this project
