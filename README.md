# MoMo SMS XML Processing App

A full-stack application for processing MoMo SMS XML data with ETL pipeline and web interface.

## Project Structure

```
MoMo-App/
├── README.md
├── .env.example
├── .gitignore
├── requirements.txt
├── index.html
├── web/
│   ├── styles.css
│   ├── chart_handler.js
│   └── assets/
├── data/
│   ├── raw/
│   ├── processed/
│   ├── db.sqlite3
│   └── logs/
│       ├── etl.log
│       └── dead_letter/
├── etl/
│   ├── __init__.py
│   ├── config.py
│   ├── parse_xml.py
│   ├── clean_normalize.py
│   ├── categorize.py
│   ├── load_db.py
│   └── run.py
├── api/
│   ├── __init__.py
│   ├── app.py
│   ├── db.py
│   └── schemas.py
├── scripts/
│   ├── run_etl.sh
│   ├── export_json.sh
│   └── serve_frontend.sh
└── tests/
    ├── test_parse_xml.py
    ├── test_clean_normalize.py
    └── test_categorize.py
```

## Setup Instructions

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and configure your environment variables
4. Run the ETL pipeline: `./scripts/run_etl.sh`
5. Start the API server: `python api/app.py`
6. Open `index.html` in your browser

## Features

- XML parsing and processing
- Data cleaning and normalization
- Categorization and analysis
- Database storage
- Web interface with charts
- RESTful API
