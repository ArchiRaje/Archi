# Archi Calculator Agent

A small mathematical calculator agent built with FastAPI.

The agent accepts user input, understands whether it needs a percentage or arithmetic calculation, chooses the `calculator` tool, executes the calculation, and returns the answer.

Example:

```text
User: calculate 20% of 8500
Agent: I need percentage calculation
Answer: 1700
Tool: calculator
```

## Run locally

Use these commands from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m uvicorn app.main:app --reload --port 8001
```

Then open `http://localhost:8001`.

On Windows PowerShell, activate the environment with:

```powershell
.\.venv\Scripts\Activate.ps1
```

## API

```bash
curl -X POST http://localhost:8001/agent/calculate \
  -H "Content-Type: application/json" \
  -d '{"query":"calculate 20% of 8500"}'
```

## Tests

```bash
python -m pytest
```
