"""
Command Line Interface for Job Scraper
Easy-to-use CLI for scraping jobs and querying database
"""

import asyncio
import argparse
from main import JobScraper
from database import Database
from tabulate import tabulate
import sys

class JobScraperCLI:
    def __init__(self):
        self.scraper = JobScraper()
        self.db = Database()
    
    async def scrape(self, url, company_name=None):
        """Scrape a career page"""
        result = await self.scraper.scrape_careers_page(url, company_name)
        
        print("\n" + "="*60)
        print("📊 SCRAPING RESULTS")
        print("="*60)
        print(f"Company: {result.get('company', 'N/A')}")
        print(f"Jobs Found: {result.get('jobs_found', 0)}")
        print(f"New Jobs: {result.get('new_jobs', 0)}")
        print(f"Existing Jobs: {result.get('existing_jobs', 0)}")
        
        if 'error' in result:
            print(f"❌ Error: {result['error']}")
        
        return result
    
    def list_companies(self):
        """List all companies in database"""
        companies = self.db.get_all_companies()
        
        print("\n" + "="*60)
        print("🏢 COMPANIES IN DATABASE")
        print("="*60 + "\n")
        
        if not companies:
            print("No companies found. Scrape some career pages first!")
            return
        
        table_data = []
        for company in companies:
            stats = self.db.get_company_stats(company)
            table_data.append([
                company,
                stats['total_jobs'],
                stats['jobs_last_7_days'],
                stats['last_scraped'] or 'Never'
            ])
        
        headers = ['Company', 'Total Jobs', 'Last 7 Days', 'Last Scraped']
        print(tabulate(table_data, headers=headers, tablefmt='grid'))
    
    def show_jobs(self, company_name, limit=20):
        """Show jobs for a company"""
        jobs = self.db.get_company_jobs(company_name, limit=limit)
        
        print("\n" + "="*60)
        print(f"📋 JOBS AT {company_name.upper()}")
        print("="*60 + "\n")
        
        if not jobs:
            print(f"No jobs found for {company_name}")
            return
        
        table_data = []
        for job in jobs[:limit]:
            table_data.append([
                job['job_id'][:15],
                job['job_name'][:50],
                job['timestamp_scraped'][:19]
            ])
        
        headers = ['Job ID', 'Job Name', 'Scraped At']
        print(tabulate(table_data, headers=headers, tablefmt='grid'))
        print(f"\nShowing {len(table_data)} of {len(jobs)} jobs")
    
    def search_jobs(self, company_name, keyword):
        """Search jobs by keyword"""
        results = self.db.search_jobs(company_name, keyword)
        
        print("\n" + "="*60)
        print(f"🔍 SEARCH RESULTS: '{keyword}' at {company_name}")
        print("="*60 + "\n")
        
        if not results:
            print(f"No jobs found matching '{keyword}'")
            return
        
        table_data = []
        for job in results:
            table_data.append([
                job['job_id'][:15],
                job['job_name'][:50],
                job['timestamp_scraped'][:19]
            ])
        
        headers = ['Job ID', 'Job Name', 'Scraped At']
        print(tabulate(table_data, headers=headers, tablefmt='grid'))
        print(f"\nFound {len(results)} matching jobs")
    
    def show_stats(self, company_name):
        """Show statistics for a company"""
        stats = self.db.get_company_stats(company_name)
        
        print("\n" + "="*60)
        print(f"📊 STATISTICS: {company_name.upper()}")
        print("="*60 + "\n")
        
        print(f"Total Jobs: {stats['total_jobs']}")
        print(f"First Scraped: {stats['first_scraped'] or 'N/A'}")
        print(f"Last Scraped: {stats['last_scraped'] or 'N/A'}")
        print(f"Jobs in Last 7 Days: {stats['jobs_last_7_days']}")
    
    def export_jobs(self, company_name, output_file):
        """Export jobs to CSV"""
        self.db.export_to_csv(company_name, output_file)
        print(f"✅ Jobs exported to {output_file}")
    
    def summary(self):
        """Show database summary"""
        summary = self.db.get_database_summary()
        
        print("\n" + "="*60)
        print("📊 DATABASE SUMMARY")
        print("="*60 + "\n")
        
        if not summary:
            print("Database is empty. Scrape some career pages first!")
            return
        
        table_data = []
        total_jobs = 0
        
        for item in summary:
            table_data.append([
                item['company'],
                item['total_jobs'],
                item['last_scraped'][:19] if item['last_scraped'] else 'Never'
            ])
            total_jobs += item['total_jobs']
        
        headers = ['Company', 'Total Jobs', 'Last Scraped']
        print(tabulate(table_data, headers=headers, tablefmt='grid'))
        print(f"\nTotal: {len(summary)} companies, {total_jobs} jobs")
    
    def cleanup(self, company_name, days=90):
        """Delete old jobs"""
        deleted = self.db.delete_old_jobs(company_name, days)
        print(f"✅ Deleted {deleted} jobs older than {days} days")
    
    def close(self):
        """Cleanup"""
        self.scraper.close()
        self.db.close()


async def main():
    parser = argparse.ArgumentParser(
        description='🤖 Playwright Job Scraper - Scrape job listings from career pages',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Scrape a career page
  python cli.py scrape https://openai.com/careers --name OpenAI
  
  # List all companies
  python cli.py list
  
  # Show jobs for a company
  python cli.py show OpenAI
  
  # Search jobs
  python cli.py search OpenAI "machine learning"
  
  # Show statistics
  python cli.py stats OpenAI
  
  # Export to CSV
  python cli.py export OpenAI jobs.csv
  
  # Show database summary
  python cli.py summary
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Scrape command
    scrape_parser = subparsers.add_parser('scrape', help='Scrape a career page')
    scrape_parser.add_argument('url', help='Career page URL')
    scrape_parser.add_argument('--name', help='Company name (auto-detected if not provided)')
    
    # List command
    subparsers.add_parser('list', help='List all companies')
    
    # Show command
    show_parser = subparsers.add_parser('show', help='Show jobs for a company')
    show_parser.add_argument('company', help='Company name')
    show_parser.add_argument('--limit', type=int, default=20, help='Number of jobs to show')
    
    # Search command
    search_parser = subparsers.add_parser('search', help='Search jobs by keyword')
    search_parser.add_argument('company', help='Company name')
    search_parser.add_argument('keyword', help='Search keyword')
    
    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show company statistics')
    stats_parser.add_argument('company', help='Company name')
    
    # Export command
    export_parser = subparsers.add_parser('export', help='Export jobs to CSV')
    export_parser.add_argument('company', help='Company name')
    export_parser.add_argument('output', help='Output CSV file')
    
    # Summary command
    subparsers.add_parser('summary', help='Show database summary')
    
    # Cleanup command
    cleanup_parser = subparsers.add_parser('cleanup', help='Delete old jobs')
    cleanup_parser.add_argument('company', help='Company name')
    cleanup_parser.add_argument('--days', type=int, default=90, help='Delete jobs older than N days')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    cli = JobScraperCLI()
    
    try:
        if args.command == 'scrape':
            await cli.scrape(args.url, args.name)
        
        elif args.command == 'list':
            cli.list_companies()
        
        elif args.command == 'show':
            cli.show_jobs(args.company, args.limit)
        
        elif args.command == 'search':
            cli.search_jobs(args.company, args.keyword)
        
        elif args.command == 'stats':
            cli.show_stats(args.company)
        
        elif args.command == 'export':
            cli.export_jobs(args.company, args.output)
        
        elif args.command == 'summary':
            cli.summary()
        
        elif args.command == 'cleanup':
            cli.cleanup(args.company, args.days)
    
    finally:
        cli.close()


if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════╗
    ║                                                        ║
    ║         🤖 PLAYWRIGHT JOB SCRAPER CLI 🤖             ║
    ║                                                        ║
    ╚════════════════════════════════════════════════════════╝
    """)
    
    asyncio.run(main())