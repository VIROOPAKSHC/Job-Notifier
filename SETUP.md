# 🤖 Playwright Job Scraper - Setup Guide

Complete guide to set up and use the Playwright-based job scraper with SQL database.

---

## 📋 Table of Contents
1. [Quick Start](#quick-start)
2. [Installation](#installation)
3. [Usage Examples](#usage-examples)
4. [Database Schema](#database-schema)
5. [Project Structure](#project-structure)
6. [Advanced Usage](#advanced-usage)
7. [Troubleshooting](#troubleshooting)

---

## 🚀 Quick Start

### 3-Step Setup

```bash
# 1. Install dependencies
pip install playwright tabulate
playwright install chromium

# 2. Run the scraper
python main.py

# 3. Check the database
python cli.py summary
```

That's it! The scraper will create a SQL database (`jobs.db`) and scrape example companies.

---

## 💻 Installation

### Step 1: Install Python Dependencies

```bash
pip install playwright tabulate
```

### Step 2: Install Playwright Browsers

```bash
playwright install chromium
```

This downloads the Chromium browser (~100MB). You can also install other browsers:

```bash
# Install all browsers (optional)
playwright install

# Or just Firefox
playwright install firefox

# Or just WebKit
playwright install webkit
```

### Step 3: Verify Installation

```bash
python -c "from playwright.sync_api import sync_playwright; print('✅ Playwright installed')"
```

---

## 📖 Usage Examples

### Option 1: Using Python Script

```python
import asyncio
from main import JobScraper

async def scrape_example():
    scraper = JobScraper()
    
    # Scrape a career page
    result = await scraper.scrape_careers_page(
        url='https://openai.com/careers',
        company_name='OpenAI'
    )
    
    print(f"Found {result['jobs_found']} jobs")
    
    # Get jobs from database
    jobs = scraper.get_company_jobs('OpenAI')
    for job in jobs[:5]:
        print(f"- {job['job_name']}")
    
    scraper.close()

asyncio.run(scrape_example())
```

### Option 2: Using Command Line Interface

```bash
# Scrape a career page
python cli.py scrape https://openai.com/careers --name OpenAI

# List all companies
python cli.py list

# Show jobs for a company
python cli.py show OpenAI

# Show first 50 jobs
python cli.py show OpenAI --limit 50

# Search jobs by keyword
python cli.py search OpenAI "machine learning"

# Show company statistics
python cli.py stats OpenAI

# Export jobs to CSV
python cli.py export OpenAI openai_jobs.csv

# Show database summary
python cli.py summary

# Delete jobs older than 90 days
python cli.py cleanup OpenAI --days 90
```

### Option 3: Batch Scraping

Create a file `companies.txt`:
```
https://openai.com/careers,OpenAI
https://www.anthropic.com/careers,Anthropic
https://www.google.com/about/careers/applications/jobs/results,Google
```

Then scrape all:
```python
import asyncio
from main import JobScraper

async def batch_scrape():
    scraper = JobScraper()
    
    with open('companies.txt', 'r') as f:
        for line in f:
            url, name = line.strip().split(',')
            print(f"\nScraping {name}...")
            await scraper.scrape_careers_page(url, name)
    
    scraper.close()

asyncio.run(batch_scrape())
```

---

## 🗄️ Database Schema

### Companies Table (Master Table)
```sql
CREATE TABLE companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT UNIQUE NOT NULL,
    table_name TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_scraped TIMESTAMP,
    total_jobs INTEGER DEFAULT 0
);
```

### Individual Company Tables
Each company gets its own table (e.g., `openai`, `google`, `tesla`):

```sql
CREATE TABLE {company_name} (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id TEXT UNIQUE NOT NULL,        -- Unique job identifier
    job_name TEXT NOT NULL,              -- Job title
    url TEXT,                            -- Job posting URL
    timestamp_scraped TIMESTAMP,         -- When first scraped
    last_updated TIMESTAMP               -- When last seen/updated
);
```

### Why Separate Tables?

- **Performance**: Faster queries per company
- **Organization**: Easy to manage company-specific data
- **Flexibility**: Each company can have custom fields if needed
- **Clarity**: Clear separation of data

### Querying the Database

```python
from database import Database

db = Database()

# Get all jobs for OpenAI
jobs = db.get_company_jobs('OpenAI')

# Search for ML jobs
ml_jobs = db.search_jobs('OpenAI', 'machine learning')

# Get recent jobs (last 7 days)
recent = db.get_recent_jobs('OpenAI', days=7)

# Get statistics
stats = db.get_company_stats('OpenAI')
print(f"Total jobs: {stats['total_jobs']}")

db.close()
```

---

## 📂 Project Structure

```
playwright-job-scraper/
├── main.py                 # Main scraper with Playwright
├── database.py             # SQL database handler
├── job_extractor.py        # Intelligent job detection
├── cli.py                  # Command-line interface
├── requirements.txt        # Python dependencies
├── jobs.db                 # SQLite database (auto-created)
├── SETUP.md               # This file
└── README.md              # Project overview
```

### File Descriptions

**main.py**
- Core scraper using Playwright
- Handles browser automation
- Coordinates extraction and storage
- Auto-detects company names
- Manages scrolling and dynamic content

**database.py**
- SQL database operations
- Creates and manages tables
- Insert/update/query operations
- Export to CSV
- Statistics and analytics

**job_extractor.py**
- Intelligent job detection
- Multiple extraction strategies
- CSS selector patterns
- URL pattern matching
- Text content analysis

**cli.py**
- User-friendly command-line interface
- Easy scraping commands
- Database queries
- Export functionality

---

## 🎯 Advanced Usage

### Custom Scraping Logic

```python
from main import JobScraper
from playwright.async_api import async_playwright

async def custom_scrape():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # Visible browser
        page = await browser.new_page()
        
        await page.goto('https://example.com/careers')
        
        # Wait for specific element
        await page.wait_for_selector('.job-listing', timeout=10000)
        
        # Custom extraction
        jobs = await page.query_selector_all('.job-card')
        for job in jobs:
            title = await job.query_selector('.title')
            print(await title.inner_text())
        
        await browser.close()

asyncio.run(custom_scrape())
```

### Scheduled Scraping

Using `schedule` library:

```python
import schedule
import time
import asyncio
from main import JobScraper

def job():
    scraper = JobScraper()
    asyncio.run(scraper.scrape_careers_page(
        'https://openai.com/careers',
        'OpenAI'
    ))
    scraper.close()

# Run every day at 9 AM
schedule.every().day.at("09:00").do(job)

while True:
    schedule.run_pending()
    time.sleep(60)
```

### GitHub Actions (Cloud Scraping)

Create `.github/workflows/scrape.yml`:

```yaml
name: Daily Job Scraper

on:
  schedule:
    - cron: '0 9 * * *'  # 9 AM UTC daily
  workflow_dispatch:

jobs:
  scrape:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install playwright tabulate
          playwright install chromium --with-deps
      
      - name: Run scraper
        run: python main.py
      
      - name: Commit database
        run: |
          git config --local user.email "action@github.com"
          git config --local user.name "GitHub Action"
          git add jobs.db
          git commit -m "Update jobs - $(date)" || exit 0
          git push
```

### Database Backup

```python
import shutil
from datetime import datetime

# Backup database
backup_name = f"jobs_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
shutil.copy('jobs.db', f'backups/{backup_name}')
print(f"✅ Backup created: {backup_name}")
```

### Export to Different Formats

```python
from database import Database
import json
import pandas as pd

db = Database()

# Export to JSON
jobs = db.get_company_jobs('OpenAI')
with open('openai_jobs.json', 'w') as f:
    json.dump(jobs, f, indent=2)

# Export to Excel (requires pandas and openpyxl)
df = pd.DataFrame(jobs)
df.to_excel('openai_jobs.xlsx', index=False)

db.close()
```

---

## 🔧 Troubleshooting

### Issue: "Playwright not installed"

**Solution:**
```bash
pip install playwright
playwright install chromium
```

### Issue: "Browser not found"

**Solution:**
```bash
# Install browsers with dependencies
playwright install chromium --with-deps

# On Linux, you might need additional packages
sudo apt-get update
sudo apt-get install -y libnss3 libatk-bridge2.0-0 libxcomposite1 libxdamage1
```

### Issue: "No jobs found"

**Possible causes:**
1. **Website structure changed** - Career pages update frequently
2. **JavaScript-heavy site** - May need longer wait times
3. **Rate limiting** - Add delays between requests

**Solutions:**
```python
# Add longer wait time
await page.wait_for_timeout(5000)  # Wait 5 seconds

# Wait for specific selector
await page.wait_for_selector('.job-listing', timeout=15000)

# Enable debug mode (visible browser)
browser = await p.chromium.launch(headless=False)
```

### Issue: "Database locked"

**Solution:**
```python
# Close all database connections
db.close()

# Or use context manager
from database import Database

with Database() as db:
    jobs = db.get_company_jobs('OpenAI')
# Automatically closes
```

### Issue: "SSL Certificate Error"

**Solution:**
```python
# Launch browser with ignore HTTPS errors
context = await browser.new_context(
    ignore_https_errors=True
)
```

### Issue: "Timeout errors"

**Solution:**
```python
# Increase timeout
await page.goto(url, timeout=60000)  # 60 seconds

# Or set globally
page.set_default_timeout(60000)
```

### Issue: "Memory usage too high"

**Solution:**
```python
# Close browser between scrapes
await browser.close()

# Use headless mode
browser = await p.chromium.launch(headless=True)

# Limit concurrent scrapes
# Don't scrape too many companies simultaneously
```

---

## 📊 Performance Tips

### 1. Use Headless Mode
```python
browser = await p.chromium.launch(headless=True)
# 40% faster, less memory
```

### 2. Disable Images/CSS (if not needed)
```python
context = await browser.new_context(
    bypass_csp=True,
    java_script_enabled=True
)
await context.route("**/*.{png,jpg,jpeg,gif,svg,css}", lambda route: route.abort())
```

### 3. Batch Database Operations
```python
# Good: Batch insert
jobs = [...]  # List of jobs
for job in jobs:
    db.insert_job(company, job['id'], job['name'])
db.conn.commit()  # Single commit

# Bad: Individual commits
for job in jobs:
    db.insert_job(...)
    db.conn.commit()  # Multiple commits
```

### 4. Use Connection Pooling
For high-volume scraping, consider PostgreSQL instead of SQLite.

---

## 🎓 Best Practices

### 1. Respect Robots.txt
```python
import requests

def check_robots(url):
    robots_url = url.split('/')[0:3].join('/') + '/robots.txt'
    response = requests.get(robots_url)
    # Parse and check if allowed
```

### 2. Add Delays
```python
import random

# Random delay between requests
await asyncio.sleep(random.uniform(2, 5))
```

### 3. User-Agent Rotation
```python
user_agents = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64)...',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)...',
]

context = await browser.new_context(
    user_agent=random.choice(user_agents)
)
```

### 4. Error Handling
```python
try:
    result = await scraper.scrape_careers_page(url, name)
except Exception as e:
    print(f"Error scraping {name}: {e}")
    # Log error, retry, or skip
```

### 5. Data Validation
```python
def validate_job(job):
    if not job.get('job_id'):
        return False
    if len(job.get('job_name', '')) < 5:
        return False
    return True

# Use before inserting
if validate_job(job):
    db.insert_job(...)
```

---

## 📞 Support

### Common Commands Reference

```bash
# Installation
pip install playwright tabulate
playwright install chromium

# Scraping
python cli.py scrape <URL> --name <CompanyName>

# Viewing Data
python cli.py list                          # List companies
python cli.py show <Company>                # Show jobs
python cli.py search <Company> <Keyword>    # Search jobs
python cli.py stats <Company>               # Show stats
python cli.py summary                       # Database summary

# Maintenance
python cli.py cleanup <Company> --days 90   # Delete old jobs
python cli.py export <Company> output.csv   # Export to CSV
```

### Database Inspection

```bash
# Open database with sqlite3
sqlite3 jobs.db

# SQLite commands
.tables                    # List all tables
.schema companies          # Show schema
SELECT * FROM companies;   # Query companies
.quit                      # Exit
```

---

## ✅ Verification Checklist

- [ ] Python 3.8+ installed
- [ ] Playwright installed (`pip install playwright`)
- [ ] Chromium browser installed (`playwright install chromium`)
- [ ] Files saved: main.py, database.py, job_extractor.py, cli.py
- [ ] Test scrape works: `python cli.py scrape https://openai.com/careers --name OpenAI`
- [ ] Database created: `jobs.db` exists
- [ ] Can query jobs: `python cli.py show OpenAI`

---

## 🎉 You're Ready!

Your Playwright job scraper is fully set up. Start scraping with:

```bash
python cli.py scrape https://your-company.com/careers --name "Company Name"
```

The scraper will:
- ✅ Use Playwright to load the page (handles JavaScript)
- ✅ Automatically detect job listings
- ✅ Extract job IDs, names, and URLs
- ✅ Store in SQL database with timestamps
- ✅ Track each company in separate table
- ✅ Prevent duplicates automatically

Happy scraping! 🚀