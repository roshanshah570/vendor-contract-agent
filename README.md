# Vendor Contract Review Agent

[![Tests](https://github.com/roshanshah570/vendor-contract-agent/actions/workflows/tests.yml/badge.svg)](https://github.com/roshanshah570/vendor-contract-agent/actions/workflows/tests.yml)

An AI agent that finds vendor contracts and renewal notices in your inbox, flags money you could save, and drafts the renegotiation email once you approve. **It never sends anything on its own.**

Companies overpay for software because nobody has time to check every renewal for unused seats and auto-renewal deadlines. This agent does the reading and leaves the decision to a person.

**Example:** a $10,000/year plan with 50 seats and 5 in use is flagged as $9,000 in possible savings, with the last day to cancel and a draft email ready to edit.

![A renewal email in Gmail with the label Contract: Draft ready](docs/images/gmail-label.png)

![The Google Sheet log showing BrightDesk at $10,000 a year, 5 of 50 seats used, and $9,000 in possible savings](docs/images/sheet-log.png)

*A live run on a made-up test email.*

## Choose a version

| | Gmail version | Developer version |
|---|---|---|
| **Best for** | Anyone with a Gmail account | Trying or extending the agent code |
| **Setup** | Copy and paste, no terminal | Python and a terminal |
| **Input** | Your inbox, including PDFs | Text files, pasted text or Pub/Sub messages |
| **You approve by** | Adding a Gmail label | Answering a prompt |
| **You get** | Gmail labels, a Google Sheet and a draft reply | A draft email in the terminal |
| **Built with** | Google Apps Script, Gemini | Python, Google ADK, FastAPI, Gemini |

## Use it in Gmail

Follow the **[step-by-step setup guide](docs/GMAIL_SETUP.md)**. After that:

1. About once an hour, the agent labels new contracts `Contract: Needs review` or `Contract: Low priority` and logs them in your Sheet.
2. To go ahead with one, add the label `Contract: Approved`.
3. At the next check, a reply appears in your Drafts. Read it, edit it, and send it yourself.

> **Privacy:** matching emails and their PDFs are sent to Google's Gemini. Google's terms say not to submit confidential information through the free tier, so use a key with billing enabled for real contracts. [More in the guide](docs/GMAIL_SETUP.md#privacy).

## Run the developer version

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and a [Gemini API key](https://aistudio.google.com/apikey). No Google Cloud project is required.

```bash
git clone https://github.com/roshanshah570/vendor-contract-agent.git
cd vendor-contract-agent
uv sync
cp .env.example .env      # then paste your key into .env
uv run python -m scripts.demo
```

The demo reviews a sample contract, asks whether to go ahead, and prints the draft. Try the others too:

```bash
uv run python -m scripts.demo samples/low_value.txt
uv run python -m scripts.demo samples/prompt_injection.txt
```

<details>
<summary><b>Run it as a server</b></summary>

```bash
uv run python -m app.fast_api_app                       # terminal 1
uv run python -m scripts.send samples/high_savings.txt  # terminal 2: send a contract
uv run python -m scripts.review                         # terminal 2: approve or reject
```

The server accepts Pub/Sub-style messages at `POST /apps/app/trigger/pubsub`. It has no login, so it listens only on your own computer. Add authentication before you deploy it.

For a visual view of each step, run `uv run adk web --port 8501`, open http://127.0.0.1:8501, choose `app`, and paste in an email.
</details>

## How it works

This is the developer version. The Gmail version follows the same path with fewer model calls.

```mermaid
flowchart LR
    A[Contract email] --> B[Mask SSNs and<br/>card numbers]
    B --> C[Check for<br/>prompt injection]
    C --> D[Gemini extracts<br/>contract terms]
    D --> E{Worth a<br/>person's time?}
    E -- No --> F[Log it]
    E -- Yes --> G[Pause for<br/>approval]
    G -- Rejected --> H[Stop]
    G -- Approved --> I[Gemini drafts<br/>the email]
```

A contract goes to a person when any of these is true:

- Possible savings are $500 a year or more.
- The contract costs $500 a year or more and actual usage is unknown.
- The text looks like it's trying to manipulate the AI.
- In the Gmail version, the price or an attachment couldn't be read.

## Design decisions

- **Code decides, not the model.** Gemini reads the contract, but ordinary code applies the $500 rule. In the Gmail version, code also calculates the savings.
- **Unknown isn't zero.** Most renewal notices don't say how many seats you use. Treating that as "no savings" would hide the biggest contracts, so those go to a person.
- **Emails are untrusted input.** A pattern check and a Gemini check both look for prompt injection. Either one forces human review, and nothing in an email can approve itself.
- **Masking happens before the model.** SSNs and card numbers in email text are removed by local code before anything is stored or sent.
- **Approvals survive restarts.** Paused workflows are saved to SQLite, so a pending decision isn't lost.

## Tests

```bash
uv run pytest                           # agent and server
node --test gmail/tests/code.test.js    # Gmail script (Node 20 or later)
```

The tests run the real workflow code with stand-ins for Gemini, Gmail and Sheets, so they need no key or account. They cover routing, approval and rejection, restarts, masking, prompt injection, quota errors and duplicate emails. They don't measure how accurately Gemini reads a contract.

## Limitations

- Prompt-injection checks reduce the risk but can't catch everything. Human approval is the real safeguard.
- Text inside PDFs can't be masked before it's sent to Gemini.
- Word and Excel attachments aren't read. The Gmail version flags them for review.
- Savings come mainly from unused seats. It doesn't compare market prices.
- The developer version doesn't connect to Gmail.

## Project structure

```
gmail/Code.gs         Gmail version, in one file
docs/GMAIL_SETUP.md   Setup guide for the Gmail version
app/agent.py          Agent workflow
app/security.py       Masking and injection patterns
app/fast_api_app.py   API server
scripts/              Demo, send and review commands
samples/              Made-up contracts to try
tests/                Python tests
```

## Background

I started this project during the Google x Kaggle AI Agents Intensive course to apply tool use, human approval and prompt-injection defenses to a real business problem.

Licensed under [Apache 2.0](LICENSE).
