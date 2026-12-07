# SalesAnalyzer

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://salesanalyzer-3dz2jrvtdqvsuqmzs7evtb.streamlit.app/)

**Live Demo:** https://salesanalyzer-3dz2jrvtdqvsuqmzs7evtb.streamlit.app/

A Python-based sales analysis project with a command-line interface (CLI) and an interactive Streamlit dashboard.

It analyzes product sales, calculates revenue, ranks products, and provides daily and monthly sales summaries.

## Features

### Command-line analysis
- Read and validate product and sales data from CSV files.
- Calculate total and average revenue.
- Identify best-selling products.
- Rank products by revenue and quantity.
- Generate sales reports.
- Calculate daily and monthly revenue.
- Identify the best-performing sales day and month.
- Export reports, rankings, and summaries.

### Interactive dashboard
- Display key sales performance indicators.
- Filter sales by date range and product.
- Visualize monthly revenue trends.
- Compare product revenue and units sold.
- Display monthly product leaders.
- Review filtered sales transactions.
## Dashboard Screenshots

### Sales Performance Overview
![SalesAnalyzer Dashboard](screenshots/dashboard-overview.png)

### Product Revenue and Units Sold
![Product Analysis](screenshots/product-analysis.png)

### Monthly Product Leaders
![Monthly Product Leaders](screenshots/monthly-leaders.png)

### Sales Transactions
![Sales Transactions](screenshots/sales-transactions.png)

## Technology Stack

- Python
- Pandas
- Streamlit
- CSV
- unittest

## Project Structure


SalesAnalyzer/
├── app.py
├── sales_analyzer.py
├── products.csv
├── sales.csv
├── requirements.txt
├── screenshots/
│   ├── dashboard-overview.png
│   ├── product-analysis.png
│   ├── monthly-leaders.png
│   └── sales-transactions.png
├── test_sales_analyzer.py
└── .gitignore


## Installation

### 1. Clone the repository

Replace `<repository-url>` with your actual GitHub repository URL.

    git clone https://github.com/sulthoma/SalesAnalyzer.git
    cd SalesAnalyzer

### 2. Create a virtual environment

    python -m venv venv

Activate it in Git Bash:

    source venv/Scripts/activate

### 3. Install dependencies
     python -m pip install -r requirements.txt

## Running the Project

### Streamlit Dashboard

    streamlit run app.py

### Command-Line Interface

Run the default product analysis:

    python sales_analyzer.py

Generate a report and product ranking:

    python sales_analyzer.py products.csv report.txt ranking.csv

Generate a daily sales summary:

    python sales_analyzer.py --daily sales.csv daily_sales_summary.csv

Generate a monthly sales summary:

    python sales_analyzer.py --monthly sales.csv monthly_sales_summary.csv

Note: Daily and monthly analysis options also execute the default product analysis before processing the selected sales file.

## Running Tests

    python -m unittest -v

## Dependencies

- Streamlit 1.65.0
- Pandas 2.3.3
