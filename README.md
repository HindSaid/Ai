# AI Code Guard API

A tool that uses AI to review Python code and automatically double-checks the AI's suggested fixes to make sure they don't contain broken code before sending them back to you.

## What It Does

* Code Review (`POST /analyze`):* Takes your Python code and returns a simple summary, how serious the issues are, and a suggested fix.
* Safety & Syntax Check:** Uses Python’s built-in tools (`ast`) to make sure the AI's suggested fix is valid code—without actually running any risky or untrusted code.
* Status Check (`GET /health`):** A quick way to check if the app is online and working.
* Offline Testing:** Includes automated tests (`pytest`) that simulate both good and bad AI responses so you can test the app without needing an internet connection.

## Built With

* Python
* FastAPI & Pydantic
* Gemini API (via OpenAI SDK)
* Pytest

## How AI Helped Build This

AI tools helped organize the data layouts, create fake test examples, and clean up the code. Everything was manually checked and tested by a human.

## How to Run It

1. **Install the required packages:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Add your API key:**
   Create a `.env` file in the root folder and paste your key inside:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

3. **Run the tests:**
   ```bash
   pytest -v
   ```

4. **Start the app:**
   ```bash
   uvicorn main:app --reload
   ```
   Open `http://127.0.0` in your browser to test it out.
