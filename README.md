
# Text-to-SQL Agent

A Python-based Text-to-SQL agent that converts natural-language questions into SQLite queries using the Chinook music-store database.

## Features

- Converts natural-language questions into SQL.
- Uses the Gemini API for SQL generation.
- Validates SQL queries to allow only safe SELECT statements.
- Includes a self-repair loop for failed SQL queries.
- Asks clarification questions when user requests are ambiguous.
- Provides a Streamlit web interface to interact with the agent.
- Supports multiple SQLite databases:
  - Chinook (Music Store)
  - Northwind (Orders and Products)
- Users can switch databases through the Streamlit dropdown.
- Tested simple queries, sorting, aggregation, and multi-table joins on both databases.

## Evaluation Results

| Evaluation | Score | Accuracy |
|---|---:|---:|
| Baseline | 29/30 | 97% |
| With self-repair | 28/30 | 93% |

The self-repair loop did not improve accuracy in this evaluation.

## Failure Analysis

Two questions were marked incorrect in the repair evaluation.

### 1. Extra output columns

**Example:** Which 5 tracks are the longest?

- Expected SQL returns only the track name.
- Predicted SQL returns the track name and milliseconds.
- Cause: The agent included an unnecessary output column.

**Category:** Incorrect output columns.

### 2. Missing secondary sorting

**Example:** Which 5 artists have the most tracks?

- Expected SQL sorts by track count descending and artist name ascending.
- Predicted SQL sorts only by track count descending.
- Cause: The agent omitted the secondary alphabetical sorting condition.

**Category:** Missing tie-breaker in sorting.

## Limitations

- SQL generation can occasionally include unnecessary columns.
- Ranking queries may miss secondary sorting conditions.
- Self-repair does not guarantee improved accuracy.
- Ambiguous questions require clarification from the user.
