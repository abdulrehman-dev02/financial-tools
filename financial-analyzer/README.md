# Financial Analyzer

A Python tool that reads a bank transactions CSV, auto-categorizes expenses, stores everything in SQLite, and produces a financial report + SQL insights.

## Features
- Auto-categorizes transactions (Food, Transport, Shopping, Bills, etc.)
- Stores data in a local SQLite database (finance.db)
- Calculates savings rate, total spent, total earned
- Generates an ASCII bar chart by category
- 6 SQL analytical reports (top expenses, daily trends, averages, etc.)

## How to run

pip install pandas
python analyzer.py
python query.py

## Sample output

Total earned :  $  7,500.00
Total spent  :  $  2,374.70
Net savings  :  $  5,125.30
Savings rate :        68.3%

## Tech stack
- Python 3.14
- pandas (CSV reading + analysis)
- SQLite (data persistence + SQL analytics)

## Project status
v1.0 - Local categorization (keyword-based)
v2.0 - Planned: OpenAI-powered catections
