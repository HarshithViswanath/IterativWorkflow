# Orbit: Iterative AI Writer and Reviewer Workflow

A web application that generates LinkedIn posts through an iterative AI loop. A writer agent drafts the post, a strict reviewer agent critiques it, and the cycle repeats until the post is ready. The user enters a topic and receives a polished post to copy.

**Live demo:** https://iterativworkflow.onrender.com/

---

## Table of Contents

- [Overview](#overview)
- [The Problem](#the-problem)
- [Key Features](#key-features)
- [The Agents](#the-agents)
- [Architecture](#architecture)
- [Why an Iterative Workflow](#why-an-iterative-workflow)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [API Reference](#api-reference)
- [How It Works](#how-it-works)
- [Design Decisions](#design-decisions)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)
- [Author](#author)

---

## Overview

Orbit turns a topic into a ready-to-post LinkedIn update. Instead of accepting the first draft a model produces, it runs a feedback loop: one agent writes, another agent reviews strictly, and the writer revises based on that critique. The loop continues until the reviewer is satisfied, and the final post is returned to the user.

## The Problem

A single AI pass rarely produces the best result. First drafts often have weak hooks, vague claims, or filler, and when one model both writes and judges its own output, there is little pressure to improve. The result is content that reads as generic and needs heavy manual editing.

## How This Project Addresses It

- **Separate roles:** the writer and the reviewer are different agents, so the draft is judged by something other than its author.
- **Strict critique:** the reviewer gives specific feedback that the writer can act on.
- **Repeated refinement:** the draft is revised through multiple rounds instead of being accepted on the first attempt.
- **Clear stopping point:** the loop ends when the post meets the reviewer's bar, so the user receives a finished result.

---

## Key Features

- **Writer and reviewer loop:** two cooperating agents iterate on each post.
- **Topic-to-post generation:** the user provides a topic and gets a complete LinkedIn post.
- **One-click copy:** the finished post can be copied directly from the interface.
- **Custom web interface:** built with HTML, CSS, and JavaScript, with no frontend build step.
- **Cloud-ready:** deployed on Render as a Python web service.

---

## The Agents

| Agent | Role | Input | Output |
|---|---|---|---|
| Writer | Drafts the post and revises it based on feedback | Topic, and the reviewer's critique on later rounds | A draft post |
| Reviewer | Critiques the draft strictly and decides whether it is ready | Draft post | Feedback, and an approval decision |

> Agent names and prompts live in `server.py`. If you rename or add agents, update this table to match.

---

## Architecture

```mermaid
flowchart TD
    A[Web UI<br/>Topic, Generate] -->|Topic| B[Server<br/>server.py]
    B --> C[Loop controller]
    C --> D[Writer agent]
    D -->|Draft| E[Reviewer agent]
    E -->|Critique| D
    E -->|Approved| F[Final post]
    D -.-> G[(LLM provider)]
    E -.-> G
    F --> B
    B -->|Post| A
```

Text version:

```
Topic (Web UI)
        |
        v
  Server (server.py)
        |
        v
  Loop controller
        |
        v
  .-> Writer agent  --draft-->  Reviewer agent
  |                                   |
  '------------ critique -------------|
                                      |
                                  approved
                                      v
                                 Final post -> shown in the UI
```

### Layers

| Layer | Component | Responsibility |
|---|---|---|
| Client | `static/` | Collects the topic, triggers generation, displays and copies the final post |
| Server | `server.py` | Serves the UI, exposes the generate endpoint, runs the loop, returns the result |
| Agents | Writer and reviewer | Draft, critique, and revise the post |
| AI | [Your LLM provider] | Powers both agents |

---

## Why an Iterative Workflow

| Approach | Behavior | Limitation |
|---|---|---|
| Single pass | One draft, accepted as is | Quality depends entirely on the first attempt |
| Iterative loop | Draft, critique, revise, repeat | Takes more model calls, but produces a more refined result |

Iteration trades extra model calls for quality, in the same way good writing improves through editing. It suits tasks where output quality matters more than raw speed.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Backend | [Add your framework, e.g. Flask or FastAPI] |
| AI / LLM | [Add your provider and model, e.g. Groq, OpenAI, or Gemini] |
| Frontend | HTML, CSS, JavaScript |
| Hosting | Render |

---

## Project Structure

```
IterativWorkflow/
├── server.py           # Web server, agent loop, and API routes
├── static/             # Frontend (HTML, CSS, JavaScript, assets)
├── requirements.txt    # Python dependencies
├── .gitignore
└── README.md
```

> If your agent logic is split into separate files, update this tree to match.

---

## Getting Started

### Prerequisites

- Python 3.10 or higher
- `pip` and `venv`
- An API key for your LLM provider



Open the local address printed in the terminal (commonly http://127.0.0.1:5000 or http://127.0.0.1:8000) in your browser.

---

## Configuration

| Variable | Required | Description |
|---|---|---|
| `[YOUR_API_KEY_NAME]` | Yes | API key for the LLM provider |
| `[MAX_ROUNDS]` | Optional | Maximum number of write and review rounds, if your code supports it |

`.env` should be listed in `.gitignore` so secrets are not committed. For deployment, set these as environment variables in your hosting dashboard instead of using a file.

---

## API Reference

### `POST /[your-endpoint]`

Runs the writer and reviewer loop for a topic.

**Request**

```json
{
  "topic": "Your topic here"
}
```

**Success response** (`200 OK`)

```json
{
  "post": "The final approved LinkedIn post."
}
```

**Example with curl**

```bash
curl -X POST http://127.0.0.1:5000/[your-endpoint] \
  -H "Content-Type: application/json" \
  -d '{"topic": "your topic here"}'
```

> The route name and the request and response field names above are placeholders. Update them to match `server.py`. If your response also returns the number of rounds or the reviewer's feedback, add those fields here.

---

## How It Works

1. The user enters a topic and clicks Generate.
2. The frontend sends the topic to the server.
3. The writer agent produces a first draft of the post.
4. The reviewer agent critiques the draft strictly and decides whether it is ready.
5. If it is not ready, the critique goes back to the writer, who revises the post.
6. Steps 4 and 5 repeat until the reviewer approves.
7. The server returns the final post, and the UI displays it with a Copy post option.

---

## Design Decisions

- **Why two agents?** A separate reviewer avoids a model grading its own work and gives the writer independent, specific feedback.
- **Why a loop?** Quality improves through repeated critique and revision, not through a single attempt.
- **Why a stopping condition?** The loop must end, so the reviewer's approval, and ideally a maximum number of rounds, defines when the post is ready.
- **Why a plain frontend?** A static HTML, CSS, and JavaScript interface keeps the project lightweight, with no build tooling.

---

## Deployment

The app is deployed on [Render](https://render.com) as a Python web service.

| Setting | Value |
|---|---|
| Build command | `pip install -r requirements.txt` |
| Start command | [Your start command, e.g. `gunicorn server:app` or `uvicorn server:app --host 0.0.0.0 --port $PORT`] |
| Environment variables | Add your API key in the Render dashboard |

On free hosting tiers, the first request after a period of inactivity can be slow while the service wakes up. Because each run makes several model calls in sequence, consider a longer request timeout in production.

---

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| Authentication or 401 errors | Missing or invalid API key | Check the key name and value in `.env` or the hosting dashboard |
| Request times out | Several write and review rounds take longer than one call | Increase the server timeout or limit the number of rounds |
| Loop never finishes | Reviewer rarely approves | Add a maximum round limit and relax the reviewer's criteria |
| Module not found | Dependencies not installed | Activate the virtual environment and run `pip install -r requirements.txt` |
| Slow first load on Render | Free-tier service was asleep | Wait for the service to wake up, then retry |

---

## Roadmap

- [ ] Show each round's draft and critique in the interface
- [ ] Configurable tone, length, and audience
- [ ] Set the maximum number of rounds from the UI
- [ ] Streaming updates while the loop runs
- [ ] Save and revisit past posts
- [ ] Automated tests for the loop and API

---

## Contributing

Contributions, issues, and feature requests are welcome.

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push to the branch: `git push origin feature/your-feature`
5. Open a pull request

---

## License

This project is licensed under the MIT License.

---

## Author

**Harshith Viswanath**

- GitHub: [@HarshithViswanath](https://github.com/HarshithViswanath)
- LinkedIn: [https://www.linkedin.com/in/harshith-v-2a81032b3](https://www.linkedin.com/in/harshith-v-2a81032b3)