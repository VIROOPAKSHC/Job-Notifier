import streamlit as st
import json
import os
from datetime import datetime
import time

# Page configuration
st.set_page_config(
    page_title="AI Companies Job Tracker",
    page_icon="🤖",
    layout="wide"
)

# Initialize session state and data file
DATA_FILE = "companies_data.json"

def load_data():
    """Load companies data from JSON file"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    else:
        # Default companies (MAANG + AI Leaders)
        default_data = {
            "companies": [
                {
                    "id": 1,
                    "name": "Meta (Facebook)",
                    "career_portal": "https://www.metacareers.com/jobs",
                    "description": "Social technology company, leader in AI research",
                    "category": "MAANG",
                    "jobs_selector": "div[class*='job']",
                    "title_selector": "a[class*='title']",
                    "link_selector": "a[href*='/jobs/']",
                    "last_scraped": None,
                    "recent_jobs": []
                },
                {
                    "id": 2,
                    "name": "Apple",
                    "career_portal": "https://jobs.apple.com/en-us/search?team=machine-learning-and-ai",
                    "description": "Technology company with advanced AI/ML initiatives",
                    "category": "MAANG",
                    "jobs_selector": "table.table tbody tr",
                    "title_selector": "a.table--advanced-search__title",
                    "link_selector": "a.table--advanced-search__title",
                    "last_scraped": None,
                    "recent_jobs": []
                },
                {
                    "id": 3,
                    "name": "Amazon",
                    "career_portal": "https://www.amazon.jobs/en/search?base_query=artificial+intelligence",
                    "description": "E-commerce and cloud computing giant with extensive AI",
                    "category": "MAANG",
                    "jobs_selector": "div.job-tile",
                    "title_selector": "h3.job-tile-title",
                    "link_selector": "a.job-tile-link",
                    "last_scraped": None,
                    "recent_jobs": []
                },
                {
                    "id": 4,
                    "name": "Netflix",
                    "career_portal": "https://jobs.netflix.com/search?q=machine%20learning",
                    "description": "Streaming service using AI for recommendations",
                    "category": "MAANG",
                    "jobs_selector": "div[class*='job-card']",
                    "title_selector": "h3[class*='title']",
                    "link_selector": "a[class*='card-link']",
                    "last_scraped": None,
                    "recent_jobs": []
                },
                {
                    "id": 5,
                    "name": "Google",
                    "career_portal": "https://www.google.com/about/careers/applications/jobs/results/?q=AI%20Machine%20Learning",
                    "description": "Technology leader in AI, search, and cloud computing",
                    "category": "MAANG",
                    "jobs_selector": "li[class*='lLd3Je']",
                    "title_selector": "h3[class*='QJPWVe']",
                    "link_selector": "a[class*='WpHeLc']",
                    "last_scraped": None,
                    "recent_jobs": []
                },
                {
                    "id": 6,
                    "name": "Tesla",
                    "career_portal": "https://www.tesla.com/careers/search/?query=AI%20autopilot%20machine%20learning",
                    "description": "Electric vehicles and autonomous driving AI",
                    "category": "Automotive AI",
                    "jobs_selector": "tr.tds-table-row",
                    "title_selector": "a.tds-link",
                    "link_selector": "a.tds-link",
                    "last_scraped": None,
                    "recent_jobs": []
                },
                {
                    "id": 7,
                    "name": "Qualcomm",
                    "career_portal": "https://qualcomm.wd5.myworkdayjobs.com/External/0/refreshFacet/318c8bb6f553100021d223d9780d30be",
                    "description": "Semiconductor and wireless technology with AI chips",
                    "category": "Semiconductor",
                    "jobs_selector": "div[data-automation-id='compositeContainer']",
                    "title_selector": "a[data-automation-id='jobTitle']",
                    "link_selector": "a[data-automation-id='jobTitle']",
                    "last_scraped": None,
                    "recent_jobs": []
                },
                {
                    "id": 8,
                    "name": "OpenAI",
                    "career_portal": "https://openai.com/careers",
                    "description": "Leading AI research and deployment company",
                    "category": "AI Pure Play",
                    "jobs_selector": "div[class*='job']",
                    "title_selector": "h3",
                    "link_selector": "a[href*='/careers/']",
                    "last_scraped": None,
                    "recent_jobs": []
                },
                {
                    "id": 9,
                    "name": "Anthropic",
                    "career_portal": "https://www.anthropic.com/careers",
                    "description": "AI safety and research company",
                    "category": "AI Pure Play",
                    "jobs_selector": "div[class*='opening']",
                    "title_selector": "h3",
                    "link_selector": "a",
                    "last_scraped": None,
                    "recent_jobs": []
                },
                {
                    "id": 10,
                    "name": "Microsoft",
                    "career_portal": "https://careers.microsoft.com/us/en/search-results?keywords=artificial%20intelligence",
                    "description": "Cloud computing and AI leader",
                    "category": "Tech Giant",
                    "jobs_selector": "div[class*='job-result']",
                    "title_selector": "h2[class*='title']",
                    "link_selector": "a[class*='job-link']",
                    "last_scraped": None,
                    "recent_jobs": []
                },
                {
                    "id": 11,
                    "name": "NVIDIA",
                    "career_portal": "https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite",
                    "description": "GPU and AI computing platform leader",
                    "category": "Hardware/AI",
                    "jobs_selector": "div[data-automation-id='compositeContainer']",
                    "title_selector": "a[data-automation-id='jobTitle']",
                    "link_selector": "a[data-automation-id='jobTitle']",
                    "last_scraped": None,
                    "recent_jobs": []
                },
                {
                    "id": 12,
                    "name": "Databricks",
                    "career_portal": "https://www.databricks.com/company/careers/open-positions",
                    "description": "Unified data analytics and AI platform",
                    "category": "Data/AI Platform",
                    "jobs_selector": "div[class*='position']",
                    "title_selector": "h3",
                    "link_selector": "a",
                    "last_scraped": None,
                    "recent_jobs": []
                }
            ],
            "settings": {
                "scrape_time": "09:00",
                "last_scrape": None,
                "scrape_enabled": True,
                "ai_model": "gemini",
                "api_key": ""
            }
        }
        save_data(default_data)
        return default_data

def save_data(data):
    """Save companies data to JSON file"""
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=2)

# Load data
if 'data' not in st.session_state:
    st.session_state.data = load_data()

# Header
st.title("🤖 AI Companies Job Tracker")
st.markdown("### Autonomous job scraping for top AI companies")

# Sidebar - Settings
with st.sidebar:
    st.header("⚙️ Settings")
    
    # AI Model Selection
    ai_model = st.selectbox(
        "Select AI Model",
        ["gemini", "openrouter", "huggingface"],
        index=["gemini", "openrouter", "huggingface"].index(st.session_state.data["settings"]["ai_model"])
    )
    
    api_key = st.text_input(
        "API Key",
        value=st.session_state.data["settings"].get("api_key", ""),
        type="password",
        help="Enter your API key for the selected AI model"
    )
    
    scrape_time = st.time_input(
        "Daily Scrape Time",
        value=datetime.strptime(st.session_state.data["settings"]["scrape_time"], "%H:%M").time()
    )
    
    scrape_enabled = st.checkbox(
        "Enable Automatic Scraping",
        value=st.session_state.data["settings"]["scrape_enabled"]
    )
    
    if st.button("💾 Save Settings"):
        st.session_state.data["settings"]["scrape_time"] = scrape_time.strftime("%H:%M")
        st.session_state.data["settings"]["scrape_enabled"] = scrape_enabled
        st.session_state.data["settings"]["ai_model"] = ai_model
        st.session_state.data["settings"]["api_key"] = api_key
        save_data(st.session_state.data)
        st.success("Settings saved!")
    
    st.divider()
    
    # Statistics
    st.header("📊 Statistics")
    total_companies = len(st.session_state.data["companies"])
    total_jobs = sum(len(c.get("recent_jobs", [])) for c in st.session_state.data["companies"])
    st.metric("Total Companies", total_companies)
    st.metric("Total Jobs Tracked", total_jobs)
    
    if st.session_state.data["settings"]["last_scrape"]:
        st.info(f"Last Scrape: {st.session_state.data['settings']['last_scrape']}")

# Main content tabs
tab1, tab2, tab3, tab4 = st.tabs(["📋 Companies", "➕ Add Company", "🔄 Scrape Jobs", "📖 Setup Guide"])

# Tab 1: Companies List
with tab1:
    st.header("Tracked Companies")
    
    # Filter by category
    categories = list(set(c["category"] for c in st.session_state.data["companies"]))
    selected_category = st.selectbox("Filter by Category", ["All"] + categories)
    
    companies = st.session_state.data["companies"]
    if selected_category != "All":
        companies = [c for c in companies if c["category"] == selected_category]
    
    for company in companies:
        with st.expander(f"**{company['name']}** - {company['category']}", expanded=False):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**Description:** {company['description']}")
                st.markdown(f"**Career Portal:** [{company['career_portal']}]({company['career_portal']})")
                
                if company.get('last_scraped'):
                    st.caption(f"Last scraped: {company['last_scraped']}")
                
                # Show recent jobs
                if company.get('recent_jobs'):
                    st.markdown("**Recent Jobs:**")
                    for job in company['recent_jobs'][:5]:
                        st.markdown(f"- [{job['title']}]({job['link']})")
                else:
                    st.info("No jobs scraped yet")
            
            with col2:
                if st.button("🗑️ Delete", key=f"del_{company['id']}"):
                    st.session_state.data["companies"] = [
                        c for c in st.session_state.data["companies"] 
                        if c["id"] != company["id"]
                    ]
                    save_data(st.session_state.data)
                    st.rerun()

# Tab 2: Add Company
with tab2:
    st.header("Add New Company")
    
    with st.form("add_company_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Company Name *", placeholder="e.g., DeepMind")
            career_portal = st.text_input("Career Portal URL *", placeholder="https://...")
            category = st.text_input("Category", placeholder="e.g., AI Pure Play")
        
        with col2:
            description = st.text_area("Description", placeholder="Brief company description")
        
        st.subheader("Scraping Configuration (CSS Selectors)")
        col3, col4, col5 = st.columns(3)
        
        with col3:
            jobs_selector = st.text_input("Jobs Container", placeholder="div.job-listing")
        with col4:
            title_selector = st.text_input("Job Title", placeholder="h3.job-title")
        with col5:
            link_selector = st.text_input("Job Link", placeholder="a.job-link")
        
        submitted = st.form_submit_button("Add Company")
        
        if submitted:
            if name and career_portal:
                new_company = {
                    "id": max([c["id"] for c in st.session_state.data["companies"]]) + 1,
                    "name": name,
                    "career_portal": career_portal,
                    "description": description,
                    "category": category or "Other",
                    "jobs_selector": jobs_selector,
                    "title_selector": title_selector,
                    "link_selector": link_selector,
                    "last_scraped": None,
                    "recent_jobs": []
                }
                st.session_state.data["companies"].append(new_company)
                save_data(st.session_state.data)
                st.success(f"✅ {name} added successfully!")
                time.sleep(1)
                st.rerun()
            else:
                st.error("Please fill in Company Name and Career Portal URL")

# Tab 3: Scrape Jobs
with tab3:
    st.header("Manual Job Scraping")
    
    st.info("💡 The autonomous agent will scrape jobs automatically. Use this for manual testing.")
    
    selected_companies = st.multiselect(
        "Select companies to scrape",
        options=[c["name"] for c in st.session_state.data["companies"]],
        default=[]
    )
    
    if st.button("🚀 Start Scraping"):
        if not selected_companies:
            st.warning("Please select at least one company")
        else:
            st.warning("⚠️ This is a placeholder. Implement actual scraping in scraper.py")
            st.info("Run the autonomous agent with: `python autonomous_agent.py`")

# Tab 4: Setup Guide
with tab4:
    st.header("📖 Complete Setup Guide")
    
    st.markdown("""
    ## 🎯 Quick Start Guide
    
    ### Step 1: Install Dependencies
    ```bash
    pip install streamlit requests beautifulsoup4 selenium schedule google-generativeai openai
    ```
    
    ### Step 2: Run the Streamlit App
    ```bash
    streamlit run app.py
    ```
    
    ### Step 3: Configure AI Model
    
    #### Option A: Google Gemini (Recommended for Students)
    1. Get free API key: https://makersuite.google.com/app/apikey
    2. Enter in sidebar settings
    3. Free tier: 60 requests/minute
    
    #### Option B: OpenRouter
    1. Sign up: https://openrouter.ai/
    2. Free credits available
    3. Access to multiple models
    
    #### Option C: HuggingFace
    1. Get token: https://huggingface.co/settings/tokens
    2. Use inference API (free tier)
    
    ### Step 4: Set Up Autonomous Agent
    
    See the files: `autonomous_agent.py` and `scraper.py` (provided separately)
    
    ### Step 5: Schedule Automatic Scraping
    
    #### Option A: GitHub Actions (Free, Recommended)
    - Runs in cloud automatically
    - No local computer needed
    
    #### Option B: Local Scheduler
    ```bash
    python autonomous_agent.py
    ```
    
    #### Option C: Cloud Deployment
    - Deploy to Render.com (free tier)
    - Set up cron job
    
    ---
    
    ## 🤖 How the Autonomous Agent Works
    
    1. **Scheduler**: Wakes up at your set time daily
    2. **Scraper**: Visits each company's career page
    3. **AI Parser**: Uses LLM to extract job details intelligently
    4. **Storage**: Saves new jobs to JSON file
    5. **Notification**: Updates the dashboard
    
    The AI agent can handle:
    - Dynamic website structures
    - Different job listing formats
    - New job detection
    - Duplicate removal
    
    ---
    
    ## 📁 File Structure
    ```
    ai-jobs-tracker/
    ├── app.py                  # This Streamlit app
    ├── autonomous_agent.py     # Main scheduler & orchestrator
    ├── scraper.py              # Web scraping logic
    ├── ai_parser.py            # LLM-based job extraction
    ├── companies_data.json     # Data storage
    ├── requirements.txt        # Dependencies
    └── .github/
        └── workflows/
            └── scrape.yml      # GitHub Actions config
    ```
    
    ---
    
    ## 🔧 Troubleshooting
    
    **Issue**: Scraping not working
    - Check if website requires JavaScript rendering (use Selenium)
    - Verify CSS selectors are correct
    - Some sites block automated access
    
    **Issue**: API rate limits
    - Gemini: 60 req/min (free)
    - Add delays between requests
    - Use caching for repeated queries
    
    **Issue**: Missing jobs
    - Website structure may have changed
    - Update CSS selectors
    - Check if site uses dynamic loading
    """)
    
    st.success("✅ Follow the steps above to get your autonomous job tracker running!")

# Footer
st.divider()
st.caption("Made with ❤️ | Autonomous AI Job Tracker | Powered by Streamlit")