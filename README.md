# AI Catalog Onboarding System 🚀

**Capstone Project for the Kaggle 5-Day AI Agents Intensive with Google**

## 💡 Problem Statement

Creating product listings for an online store is repetitive and time-consuming. For every new product, content managers typically prepare SEO descriptions, metadata, and tags while trying to keep a consistent writing style across the catalog.

This project demonstrates how that workflow can be automated using a simple multi-agent architecture built with the Google Gemini API, FastMCP, and reusable Agent Skills.

---

## 🧠 Project Overview

The application accepts structured product information, generates SEO content, validates the generated result, and stores the approved product in a catalog.

The implementation focuses on demonstrating practical agent engineering concepts from the course while keeping the overall architecture intentionally simple and easy to follow.

---

## ✨ Features

- Structured input validation with Pydantic
- MCP-based catalog access
- Coordinator-driven workflow
- Dedicated SEO Agent
- Dedicated Quality Validator Agent
- Automatic retry mechanism
- JSON catalog storage

---

# 🤖 Agent Roles

### Coordinator

The coordinator controls the entire workflow.

Its responsibilities are:

- validate incoming data using Pydantic;
- load catalog context through FastMCP;
- invoke the specialized agent roles;
- manage the validation loop;
- save the final product.

The coordinator itself does not generate content. It orchestrates the execution flow.

---

### SEO Agent

The SEO Agent receives structured product information together with the existing catalog.

Its responsibilities are:

- generate SEO descriptions;
- generate meta titles;
- generate product tags;
- use available catalog context when present.

The agent follows instructions stored in `skills/generate-seo/SKILL.md`.

---

### Quality Validator Agent

The Quality Validator reviews the generated content.

Its responsibilities are:

- verify quality constraints;
- detect forbidden marketing buzzwords;
- provide feedback when validation fails;
- approve or reject generated content.

The validation rules are defined in `skills/validate-content/SKILL.md`.

---

# 🧩 Architecture

The system consists of four main parts:

- **Coordinator** responsible for orchestration.
- **Specialized Agent Skills** responsible for generation and validation.
- **FastMCP** providing access to the product catalog.
- **Gemini API** performing reasoning and text generation.

```text
                 User Input
                      │
                      ▼
           Pydantic Validation
                      │
                      ▼
                Coordinator
                      │
      ┌───────────────┴───────────────┐
      │                               │
      ▼                               ▼
  SEO Agent                  Quality Validator
      │                               ▲
      ▼                               │
   Gemini API ────────────────────────┘
      │
      ▼
 FastMCP (read/save catalog)
      │
      ▼
 products.json
```

---

# 🏗️ Design Decisions

## Structured Input Validation

Incoming product data is validated with Pydantic before reaching the language model.

This prevents malformed input and ensures the LLM always receives a predictable schema.

---

## MCP-Based Storage

The coordinator never reads or writes the catalog directly.

Instead, all storage operations go through FastMCP tools.

This keeps business logic independent from the storage implementation.

---

## Specialized Agent Roles

Instead of asking one prompt to generate and validate content simultaneously, the workflow separates these responsibilities into two dedicated agent roles:

- SEO Agent
- Quality Validator Agent

This keeps each model invocation focused on a single task.

---

## Bounded Evaluation Loop

The Generator and Validator communicate through a retry loop.

To prevent infinite execution, the system limits retries using:

```python
MAX_RETRIES = 3
```

If validation still fails after the retry limit, the coordinator accepts the best available version and completes the workflow.

---

# 📊 Example Workflow

### Input

`products.json` starts as an empty catalog.

```json
[]
```

### Execution

1. Pydantic validates the input.
2. The coordinator loads catalog context through FastMCP.
3. The SEO Agent generates product content.
4. The Quality Validator reviews the generated output.
5. If necessary, the coordinator requests another generation attempt.
6. The approved product is stored using the MCP `save_product()` tool.

### Output

```json
[
  {
    "title": "Ultra Wireless Gaming Mouse G20",
    "brand": "RazerTech",
    "seo_description": "<p>Cut the cord and secure the win with the <strong>Ultra Wireless Gaming Mouse G20</strong>...</p>",
    "meta_title": "Ultra Wireless Gaming Mouse G20 | RazerTech",
    "tags": [
      "mouse",
      "wireless",
      "gaming"
    ]
  }
]
```

---

# 📂 Repository Structure

```text
.
├── app.py
├── server.py
├── products.json
├── README.md
├── skills/
│   ├── generate-seo/
│   │   └── SKILL.md
│   └── validate-content/
│       └── SKILL.md
└── docs/
    ├── 01_initial_state.png
    ├── 02_agent_trajectory.png
    └── 03_final_output.png
```

### Main Files

| File | Purpose |
|------|---------|
| `app.py` | Coordinator, orchestration loop, validation and execution flow |
| `server.py` | FastMCP server exposing catalog tools |
| `products.json` | Local product catalog |
| `skills/` | Agent Skill definitions |
| `docs/` | Demo screenshots showing the application workflow |

---

# 🎓 Course Concepts Demonstrated

| Course Day | Demonstrated Concept |
|------------|----------------------|
| Day 1 | Pydantic guardrails for structured input validation |
| Day 2 | FastMCP tools for storage abstraction |
| Day 3 | Agent Skills for reusable domain behavior |
| Day 4 | Generator–Validator evaluation loop |
| Day 5 | Simple orchestration with bounded execution |

---

# 🚀 Quick Start

## Install dependencies

```bash
pip install mcp pydantic google-genai python-dotenv
```

## Configure environment

Create a `.env` file:

```env
GEMINI_API_KEY=your_api_key_here
```

## Run the project

```bash
python app.py
```

---

# 📸 Demo Walkthrough

1. Initial State (Empty Product Catalog)
![Initial State](docs/01_initial_state.png)

2. Agent Trajectory & Multi-Agent Execution Loop
![Agent Trajectory](docs/02_agent_trajectory.png)

3. Final Output (Updated Product Catalog)
![Final Output](docs/03_final_output.png)

---

# 📌 Notes

This project was created as the capstone submission for the **Kaggle 5-Day AI Agents Intensive with Google**.

The goal of this project is to demonstrate the core agent engineering concepts introduced throughout the course in a compact, easy-to-understand implementation.:

- structured validation;
- reusable Agent Skills;
- MCP tool integration;
- multi-agent orchestration;
- bounded evaluation loops;
- clear separation of responsibilities.