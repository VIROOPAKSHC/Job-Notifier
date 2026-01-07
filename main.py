"""
Playwright Job Scraper
Scrapes job listings from career pages and stores them in SQL database
"""

import asyncio
from playwright.async_api import async_playwright
from datetime import datetime
import re
from database import Database
from job_extractor import JobExtractor

class JobScraper:
    def __init__(self, db_path="jobs.db"):
        """Initialize scraper with database"""
        self.db = Database(db_path)
        self.extractor = JobExtractor()
    
    async def scrape_careers_page(self, url: str, company_name: str = None):
        """
        Scrape jobs from a careers page URL
        
        Args:
            url: Career page URL
            company_name: Company name (auto-detected if not provided)
        
        Returns:
            dict with scraping results
        """
        print(f"\n{'='*60}")
        print(f"🚀 Starting scrape: {url}")
        print(f"{'='*60}\n")
        
        async with async_playwright() as p:
            # Launch browser (headless mode)
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            page = await context.new_page()
            
            try:
                # Navigate to page
                print(f"📡 Loading page...")
                await page.goto(url, wait_until='networkidle', timeout=30000)
                await asyncio.sleep(2)  # Wait for dynamic content
                
                # Auto-detect company name if not provided
                if not company_name:
                    company_name = await self._detect_company_name(page, url)
                
                print(f"🏢 Company: {company_name}")
                
                # Create table for company if it doesn't exist
                self.db.create_company_table(company_name)
                
                # Scroll to load all jobs (for infinite scroll pages)
                await self._scroll_page(page)
                
                # Extract jobs using multiple methods
                jobs = await self._extract_jobs(page, url)
                
                if not jobs:
                    print("⚠️  No jobs found. Page might use unusual structure.")
                    return {
                        'company': company_name,
                        'url': url,
                        'jobs_found': 0,
                        'new_jobs': 0,
                        'existing_jobs': 0,
                        'timestamp': datetime.now().isoformat()
                    }
                
                print(f"✅ Found {len(jobs)} job listings")
                
                # Store jobs in database
                new_count, existing_count = self._store_jobs(company_name, jobs)
                
                print(f"\n📊 Results:")
                print(f"   • Total jobs scraped: {len(jobs)}")
                print(f"   • New jobs added: {new_count}")
                print(f"   • Already existing: {existing_count}")
                
                return {
                    'company': company_name,
                    'url': url,
                    'jobs_found': len(jobs),
                    'new_jobs': new_count,
                    'existing_jobs': existing_count,
                    'timestamp': datetime.now().isoformat()
                }
                
            except Exception as e:
                print(f"❌ Error scraping {url}: {str(e)}")
                return {
                    'company': company_name,
                    'url': url,
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                }
                
            finally:
                await browser.close()
    
    async def _detect_company_name(self, page, url):
        """Auto-detect company name from page or URL"""
        try:
            # Try to get from page title
            title = await page.title()
            if title:
                # Extract company name from title
                # e.g., "Careers at OpenAI" -> "OpenAI"
                for keyword in [' - Careers', ' Careers', ' - Jobs', ' Jobs', ' | ']:
                    if keyword in title:
                        name = title.split(keyword)[0].strip()
                        if name and len(name) < 50:
                            return self._sanitize_table_name(name)
            
            # Try to get from meta tags
            company_meta = await page.query_selector('meta[property="og:site_name"]')
            if company_meta:
                name = await company_meta.get_attribute('content')
                if name:
                    return self._sanitize_table_name(name)
            
            # Fallback: extract from URL domain
            domain = url.split('/')[2].replace('www.', '')
            name = domain.split('.')[0].title()
            return self._sanitize_table_name(name)
            
        except:
            # Last resort: use domain
            domain = url.split('/')[2].replace('www.', '')
            return self._sanitize_table_name(domain.split('.')[0])
    
    def _sanitize_table_name(self, name):
        """Sanitize company name for SQL table name"""
        # Remove special characters, keep only alphanumeric and underscores
        name = re.sub(r'[^a-zA-Z0-9_]', '_', name)
        # Remove consecutive underscores
        name = re.sub(r'_+', '_', name)
        # Remove leading/trailing underscores
        name = name.strip('_')
        # Ensure it starts with a letter
        if name and not name[0].isalpha():
            name = 'company_' + name
        return name or 'unknown_company'
    
    async def _scroll_page(self, page):
        """Scroll page to load dynamic content"""
        try:
            # Scroll down in chunks to trigger lazy loading
            for _ in range(5):
                await page.evaluate('window.scrollBy(0, window.innerHeight)')
                await asyncio.sleep(0.5)
            
            # Scroll back to top
            await page.evaluate('window.scrollTo(0, 0)')
            await asyncio.sleep(0.5)
            
        except Exception as e:
            print(f"⚠️  Scroll error (non-critical): {str(e)}")
    
    async def _extract_jobs(self, page, base_url):
        """Extract jobs using multiple detection methods"""
        # Get page content
        content = await page.content()
        
        # Method 1: Use JobExtractor with intelligent detection
        jobs = await self.extractor.extract_jobs_from_page(page, base_url)
        
        if jobs:
            return jobs
        
        # Method 2: Fallback - look for links with job keywords
        jobs = await self._extract_jobs_from_links(page, base_url)
        
        return jobs
    
    async def _extract_jobs_from_links(self, page, base_url):
        """Fallback method: extract from links containing job keywords"""
        jobs = []
        seen_ids = set()
        
        # Get all links
        links = await page.query_selector_all('a[href]')
        
        for link in links[:100]:  # Limit to first 100 links
            try:
                href = await link.get_attribute('href')
                text = await link.inner_text()
                text = text.strip()
                
                if not href or not text:
                    continue
                
                # Check if link looks like a job posting
                job_keywords = ['/job/', '/position/', '/opening/', '/career/', '/role/']
                if any(keyword in href.lower() for keyword in job_keywords):
                    # Make URL absolute
                    if href.startswith('/'):
                        from urllib.parse import urljoin
                        href = urljoin(base_url, href)
                    elif not href.startswith('http'):
                        continue
                    
                    # Generate job ID from URL
                    job_id = self._generate_job_id(href, text)
                    
                    if job_id not in seen_ids and len(text) > 5 and len(text) < 200:
                        jobs.append({
                            'job_id': job_id,
                            'job_name': text,
                            'url': href
                        })
                        seen_ids.add(job_id)
                        
            except:
                continue
        
        return jobs
    
    def _generate_job_id(self, url, title):
        """Generate unique job ID from URL and title"""
        # Try to extract ID from URL
        id_patterns = [
            r'/job[s]?/(\d+)',
            r'/position[s]?/(\d+)',
            r'/opening[s]?/(\d+)',
            r'job[_-]id[=:](\d+)',
            r'id[=:](\d+)',
        ]
        
        for pattern in id_patterns:
            match = re.search(pattern, url, re.IGNORECASE)
            if match:
                return match.group(1)
        
        # Fallback: create ID from URL path
        path_parts = url.split('/')
        for part in reversed(path_parts):
            if part and len(part) < 50 and not part.startswith('http'):
                # Remove common extensions
                part = re.sub(r'\.(html|htm|php|aspx?)$', '', part)
                if part:
                    return part
        
        # Last resort: hash of title
        import hashlib
        return hashlib.md5(title.encode()).hexdigest()[:12]
    
    def _store_jobs(self, company_name, jobs):
        """Store jobs in database and return counts"""
        new_count = 0
        existing_count = 0
        
        for job in jobs:
            was_new = self.db.insert_job(
                company_name,
                job['job_id'],
                job['job_name'],
                job.get('url', '')
            )
            
            if was_new:
                new_count += 1
            else:
                existing_count += 1
        
        return new_count, existing_count
    
    def get_company_jobs(self, company_name):
        """Get all jobs for a company"""
        return self.db.get_company_jobs(company_name)
    
    def get_all_companies(self):
        """Get list of all companies in database"""
        return self.db.get_all_companies()
    
    def close(self):
        """Close database connection"""
        self.db.close()


async def main():
    """Example usage"""
    scraper = JobScraper()
    
    # Example: Scrape multiple companies
    companies = [
        {
            'name': 'OpenAI',
            'url': 'https://openai.com/careers'
        },
        {
            'name': 'Anthropic', 
            'url': 'https://www.anthropic.com/careers'
        },
        {
            'name': 'Google',
            'url': 'https://www.google.com/about/careers/applications/jobs/results/?q=machine%20learning'
        }
    ]
    
    for company in companies:
        result = await scraper.scrape_careers_page(
            url=company['url'],
            company_name=company['name']
        )
        
        print(f"\n✅ Completed: {result}")
        print("-" * 60)
    
    # Display results
    print("\n" + "="*60)
    print("📋 DATABASE SUMMARY")
    print("="*60 + "\n")
    
    all_companies = scraper.get_all_companies()
    for company in all_companies:
        jobs = scraper.get_company_jobs(company)
        print(f"{company}: {len(jobs)} jobs")
    
    scraper.close()


if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════╗
    ║                                                        ║
    ║         🤖 PLAYWRIGHT JOB SCRAPER 🤖                  ║
    ║                                                        ║
    ╚════════════════════════════════════════════════════════╝
    """)
    
    asyncio.run(main())