"""
Autonomous Agent for Job Scraping
Runs continuously and scrapes jobs at scheduled times
"""

import json
import schedule
import time
from datetime import datetime
from scraper import scrape_company_jobs
from ai_parser import parse_jobs_with_ai
import os

DATA_FILE = "companies_data.json"

def load_data():
    """Load companies data"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return None

def save_data(data):
    """Save updated data"""
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

def scrape_all_jobs():
    """Main scraping function - called by scheduler"""
    print(f"\n{'='*60}")
    print(f"🤖 AUTONOMOUS SCRAPING STARTED: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")
    
    data = load_data()
    
    if not data:
        print("❌ No data file found. Please run the Streamlit app first.")
        return
    
    if not data["settings"]["scrape_enabled"]:
        print("⏸️  Scraping is disabled in settings.")
        return
    
    companies = data["companies"]
    total_new_jobs = 0
    
    for idx, company in enumerate(companies, 1):
        print(f"\n[{idx}/{len(companies)}] Processing: {company['name']}")
        print(f"📍 URL: {company['career_portal']}")
        
        try:
            # Scrape jobs
            raw_jobs = scrape_company_jobs(
                url=company['career_portal'],
                jobs_selector=company.get('jobs_selector', ''),
                title_selector=company.get('title_selector', ''),
                link_selector=company.get('link_selector', '')
            )
            
            if raw_jobs:
                print(f"   ✓ Found {len(raw_jobs)} job listings")
                
                # Use AI to parse and clean job data
                api_key = data["settings"].get("api_key", "")
                ai_model = data["settings"].get("ai_model", "gemini")
                
                if api_key:
                    parsed_jobs = parse_jobs_with_ai(
                        raw_jobs, 
                        company['name'],
                        api_key,
                        ai_model
                    )
                    
                    # Filter out duplicates
                    existing_titles = {job['title'] for job in company.get('recent_jobs', [])}
                    new_jobs = [job for job in parsed_jobs if job['title'] not in existing_titles]
                    
                    if new_jobs:
                        print(f"   🆕 {len(new_jobs)} new jobs found!")
                        company['recent_jobs'] = new_jobs + company.get('recent_jobs', [])
                        company['recent_jobs'] = company['recent_jobs'][:50]  # Keep last 50
                        total_new_jobs += len(new_jobs)
                    else:
                        print(f"   ℹ️  No new jobs (all previously seen)")
                else:
                    print(f"   ⚠️  No API key - saving raw data")
                    company['recent_jobs'] = raw_jobs[:20]
                
                company['last_scraped'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            else:
                print(f"   ⚠️  No jobs found (check selectors or website structure)")
                
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
        
        # Be respectful - wait between requests
        time.sleep(3)
    
    # Update last scrape time
    data["settings"]["last_scrape"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    save_data(data)
    
    print(f"\n{'='*60}")
    print(f"✅ SCRAPING COMPLETED")
    print(f"📊 Total new jobs found: {total_new_jobs}")
    print(f"⏰ Next scrape scheduled for: {data['settings']['scrape_time']}")
    print(f"{'='*60}\n")

def start_autonomous_agent():
    """Start the autonomous agent with scheduling"""
    print("""
    ╔════════════════════════════════════════════════════════╗
    ║                                                        ║
    ║     🤖 AUTONOMOUS JOB SCRAPING AGENT STARTED 🤖      ║
    ║                                                        ║
    ╚════════════════════════════════════════════════════════╝
    """)
    
    data = load_data()
    
    if not data:
        print("\n❌ ERROR: companies_data.json not found!")
        print("Please run the Streamlit app first: streamlit run app.py")
        return
    
    scrape_time = data["settings"]["scrape_time"]
    print(f"⏰ Scheduled daily scraping at: {scrape_time}")
    print(f"📊 Tracking {len(data['companies'])} companies")
    print(f"🔧 AI Model: {data['settings']['ai_model']}")
    print(f"\n💡 Press Ctrl+C to stop\n")
    
    # Schedule the job
    schedule.every().day.at(scrape_time).do(scrape_all_jobs)
    
    # Also run immediately on start (optional - comment out if not desired)
    print("🚀 Running initial scrape now...\n")
    scrape_all_jobs()
    
    # Keep running
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        print("\n\n⏹️  Agent stopped by user. Goodbye!")

if __name__ == "__main__":
    start_autonomous_agent()