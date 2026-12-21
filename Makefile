# No make (e.g. on Windows)? Run the indented commands yourself.

.PHONY: install demo dev review playground lint test test-fast-path test-hitl-path

install:
	uv sync

demo:            ## Review one sample contract in the terminal
	uv run python -m scripts.demo

dev:             ## Start the API server on http://127.0.0.1:8000
	uv run python -m app.fast_api_app

review:          ## Approve or reject contracts waiting on the server
	uv run python -m scripts.review

playground:      ## Open the ADK web playground on http://127.0.0.1:8501
	uv run adk web --port 8501

lint:
	uv run --extra lint ruff check .
	uv run --extra lint ruff format --check .

test:
	uv run pytest
	node --test gmail/tests/code.test.js

# With the server running, send it a contract the way Pub/Sub would.
test-fast-path:
	uv run python -m scripts.send samples/low_value.txt

test-hitl-path:
	uv run python -m scripts.send samples/high_savings.txt
