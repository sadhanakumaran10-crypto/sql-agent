# ✦ SanaSQL — AI-Powered Text-to-SQL Agent

<p align="center">
  <img src="assets/sanasql_logo.png" width="130" alt="SanaSQL Logo">
</p>

<p align="center">
  <strong>Ask questions in plain English. SanaSQL handles the SQL.</strong>
</p>

SanaSQL is an AI-powered Text-to-SQL agent that converts natural-language questions into executable SQL queries. It uses Google's Gemini API to generate SQL, validates queries for safety, executes them against SQLite databases, and attempts to repair failed queries automatically.

## 📸 Application Preview

![SanaSQL Dashboard](screenshots/sanasql-dashboard.png)

## 🚀 Features

- **Natural Language to SQL:** Convert everyday questions into SQL queries.
- **AI-Powered SQL Generation:** Uses Google's Gemini API to generate SQL from database schemas.
- **SQL Safety Validation:** Uses SQLGlot to validate queries and block database modifications.
- **Self-Repair Agent:** Detects failed SQL queries and attempts to correct them.
- **Clarification Handling:** Asks follow-up questions when requests are ambiguous.
- **Multiple Databases:** Switch between built-in Chinook and Northwind databases.
- **Custom Database Upload:** Upload your own SQLite databases (`.db`, `.sqlite`, `.sqlite3`).
- **Interactive Dashboard:** Explore query results through a Streamlit web interface.
- **CSV Export:** Download query results as CSV files.
- **Query History:** Review recent questions during a session.
- **Session Usage Limit:** Includes a 10-question demo limit per session.
- **Dark Interface:** Custom-designed dashboard with SanaSQL branding.

## 🗄️ Supported Databases

SanaSQL includes two built-in sample databases:

| Database | Description |
|---|---|
| Chinook | Music store, customers, artists, albums and invoices |
| Northwind | Orders, customers, products and suppliers |

You can also upload your own SQLite database.

**Upload restrictions:**

- Supported formats: `.db`, `.sqlite`, `.sqlite3`
- Maximum file size: 25 MB
- Uploaded databases are validated before use.
- Database connections use read-only mode.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| Google Gemini API | SQL generation |
| SQLite | Database engine |
| SQLGlot | SQL parsing and validation |
| Streamlit | Web interface |
| Pandas | Query result handling |
| Git & GitHub | Version control |

## 🧠 How It Works

1. User enters a question in natural language.
2. SanaSQL retrieves the selected database schema.
3. Gemini generates an SQL query using the schema.
4. SQLGlot validates the generated query.
5. The query executes against the SQLite database.
6. If execution fails, the agent attempts to repair the SQL.
7. Query results are displayed in the Streamlit interface.

## 🏗️ Project Architecture

```text
SanaSQL/
│
├── agent/
│   ├── agent.py       # Agent and self-repair logic
│   ├── executor.py    # Safe SQL execution
│   ├── guard.py       # SQL validation
│   ├── llm.py         # Gemini integration
│   ├── schema.py      # Database schema extraction
│   └── upload.py      # SQLite upload validation
│
├── assets/
│   └── sanasql_logo.png
│
├── screenshots/
│   └── sanasql-dashboard.png
│
├── data/
│   ├── chinook.db
│   └── northwind.db
│
├── eval/
│   ├── questions.py
│   ├── run_eval.py
│   └── check_questions.py
│
├── .streamlit/
│   └── config.toml
│
├── app.py
├── requirements.txt
└── README.md
```

## 📊 Evaluation Results

SanaSQL was evaluated using 30 test questions on the Chinook database.

| Evaluation | Correct | Accuracy |
|---|---:|---:|
| Baseline | 29/30 | 97% |
| With self-repair | 28/30 | 93% |

**Observation:** The self-repair loop did not improve accuracy in this evaluation. This highlights that adding an agentic repair mechanism does not automatically guarantee better results.

### Failure Analysis

Two questions were marked incorrect in the self-repair evaluation.

**1. Incorrect output columns**

Example: Which 5 tracks are the longest?

- Expected: Track name only.
- Predicted: Track name and milliseconds.
- Cause: An unnecessary output column was included.

**2. Incorrect GROUP BY clause**

Example: Which 5 artists have the most tracks?

- Expected: Artist name and track count, grouped correctly.
- Predicted: The generated SQL did not include the artist name in the `GROUP BY` clause.
- Cause: Incomplete grouping logic in the generated SQL.

### Current Limitations

- SQL generation may occasionally include unnecessary columns.
- Grouping queries may require more precise column handling.
- Self-repair does not guarantee improved accuracy.
- Ambiguous questions may require clarification.

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/sadhanakumaran10-crypto/sql-agent.git
cd sql-agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your Gemini API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
```

Never commit your `.env` file or expose your API key publicly.

### 5. Run the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## 💬 Example Questions

Try asking SanaSQL:

**Chinook**

- How many customers are there?
- Show the top 5 artists by number of tracks.
- What is the average track price?
- Which country has the most customers?

**Northwind**

- How many customers are there?
- Show the top 5 products by unit price.
- Which customers have placed the most orders?

**Custom databases**

Upload any supported SQLite database and ask questions about its tables and data.

## 🔒 Safety Measures

- Read-only SQLite connections.
- SQL validation before execution.
- Only SELECT and UNION queries are permitted.
- Query execution timeout.
- Maximum result-row limit.
- Uploaded database size and format validation.

## 🎯 Project Goals

This project explores how AI agents can interact with structured databases using natural language.

It demonstrates:

- LLM-powered SQL generation.
- Database schema understanding.
- Query validation and execution.
- Agent self-repair workflows.
- Evaluation of AI-generated SQL.
- Dynamic support for user-provided databases.

## 👩‍💻 Author

**Sadhana Kumaran**

Engineering Student | AI & Machine Learning Enthusiast

[GitHub Repository](https://github.com/sadhanakumaran10-crypto/sql-agent)

---

<p align="center">
  <strong>✦ SanaSQL — Turning Natural Language into Insights.</strong>
</p>