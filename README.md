# High-Concurrency Asynchronous Database Pipeline 🚀

**Author:** Felix Okello  
**Email:** [felixokello78@gmail.com](mailto:felixokello78@gmail.com)  
**GitHub:** [https://github.com/felixokello](https://github.com/felixokello)

## Overview

This project demonstrates an enterprise-grade web scraping architectural pipeline using **Python, `asyncio`, `aiohttp`, and SQLAlchemy**. 

Instead of sequentially fetching pages and writing to a flat `.csv` or `.xlsx` file, this crawler is designed to scale dynamically:
1. It executes highly concurrent asynchronous HTTP requests to fetch thousands of pages in seconds.
2. It respects server limits using `asyncio.Semaphore` logic.
3. It creates an explicit mathematical mapping of scraped objects using an Object Relational Mapper (ORM - SQLAlchemy) and safely commits bulk records into a structured SQLite Database.

This foundation ensures extremely fast data extraction that can plug directly into heavy data pipelines (such as MySQL or PostgreSQL) for machine learning analytics. 

## Features

- **Blazing Fast Concurrent Execution:** Utilizes Python's `asyncio` and `aiohttp` libraries.
- **Robust Schema Definition:** Uses SQLAlchemy declarative models for data validation.
- **Automatic De-duplication:** Filters out redundant URLs before bulk database ingestion.
- **Relational Map Engine:** Plugs instantly into SQL servers to bypass single-threaded file-writing bottlenecks.

## Installation & Usage

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Database Crawler Pipeline:**
   ```bash
   python main.py
   ```

3. **Output:**
   - The program will dynamically create `scraper_data.db` (an SQLite Database file).
   - Watch the console output to observe massive speed improvements during page iteration.

## Architectural Notes

When migrating this project to a Production server environment, you simply change the database string in `database.py` to target your AWS/GCP SQL instance:
```python
engine = create_engine('postgresql://user:pass@localhost/enterprise_data')
```
No other logic inside the ingestion pipeline has to change!
