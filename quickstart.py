#!/usr/bin/env python3
"""
Quick Start Script for Playwright Job Scraper
Interactive setup and first scrape
"""

import subprocess
import sys
import os

def print_header():
    print("""
    ╔════════════════════════════════════════════════════════╗
    ║                                                        ║
    ║     🤖 PLAYWRIGHT JOB SCRAPER - QUICK START 🤖       ║
    ║                                                        ║
    ╚════════════════════════════════════════════════════════╝
    """)

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    print(f"📋 Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher required!")
        print("   Please upgrade Python: https://www.python.org/downloads/")
        return False
    
    print("✅ Python version compatible")
    return True

def install_dependencies():
    """Install required packages"""
    print("\n" + "="*60)
    print("📦 Installing dependencies...")
    print("="*60 + "\n")
    
    packages = ['playwright', 'tabulate']
    
    for package in packages:
        print(f"Installing {package}...")
        try:
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install', package, '--quiet'
            ])
            print(f"✅ {package} installed")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {package}")
            return False
    
    return True

def install_playwright_browser():
    """Install Playwright Chromium browser"""
    print("\n" + "="*60)
    print("🌐 Installing Chromium browser...")
    print("="*60 + "\n")
    
    print("This will download ~100MB. Please wait...")
    
    try:
        subprocess.check_call([
            sys.executable, '-m', 'playwright', 'install', 'chromium'
        ])
        print("✅ Chromium browser installed")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install browser")
        return False

def check_files():
    """Check if all required files are present"""
    print("\n" + "="*60)
    print("📁 Checking project files...")
    print("="*60 + "\n")
    
    required_files = [
        'main.py',
        'database.py',
        'job_extractor.py',
        'cli.py'
    ]
    
    missing = []
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - MISSING")
            missing.append(file)
    
    if missing:
        print(f"\n⚠️  Missing files: {', '.join(missing)}")
        print("Please download all files from the artifacts.")
        return False
    
    return True

def run_test_scrape():
    """Run a test scrape"""
    print("\n" + "="*60)
    print("🚀 Running test scrape...")
    print("="*60 + "\n")
    
    print("This will scrape OpenAI's career page as a test.")
    response = input("Continue? (y/n): ").lower()
    
    if response != 'y':
        print("Skipped test scrape.")
        return
    
    print("\nStarting scrape (this may take 10-20 seconds)...\n")
    
    try:
        # Import here to ensure dependencies are installed
        import asyncio
        from main import JobScraper
        
        async def test():
            scraper = JobScraper()
            result = await scraper.scrape_careers_page(
                'https://openai.com/careers',
                'OpenAI'
            )
            scraper.close()
            return result
        
        result = asyncio.run(test())
        
        print("\n" + "="*60)
        print("📊 TEST RESULTS")
        print("="*60)
        print(f"✅ Success!")
        print(f"   Company: {result.get('company')}")
        print(f"   Jobs found: {result.get('jobs_found', 0)}")
        print(f"   New jobs: {result.get('new_jobs', 0)}")
        
        print("\n✅ Database created: jobs.db")
        print("✅ OpenAI table created with jobs")
        
    except Exception as e:
        print(f"\n❌ Test scrape failed: {str(e)}")
        print("This might be okay - you can still use the scraper!")

def show_next_steps():
    """Display next steps"""
    print("\n" + "="*60)
    print("🎉 SETUP COMPLETE!")
    print("="*60 + "\n")
    
    print("📖 Next Steps:\n")
    
    print("1️⃣  Scrape a career page:")
    print("   python cli.py scrape https://company.com/careers --name \"Company\"\n")
    
    print("2️⃣  View scraped jobs:")
    print("   python cli.py show OpenAI\n")
    
    print("3️⃣  Search for specific jobs:")
    print("   python cli.py search OpenAI \"machine learning\"\n")
    
    print("4️⃣  Export to CSV:")
    print("   python cli.py export OpenAI jobs.csv\n")
    
    print("5️⃣  See all commands:")
    print("   python cli.py --help\n")
    
    print("="*60)
    print("📚 Documentation:")
    print("   • Full guide: See SETUP.md")
    print("   • Examples: See README.md")
    print("="*60 + "\n")
    
    print("💡 Tips:")
    print("   • Jobs are stored in jobs.db SQLite database")
    print("   • Each company gets its own table")
    print("   • Run scrapes daily to track new jobs")
    print("   • Database automatically prevents duplicates")
    print("\n✨ Happy job hunting! ✨\n")

def main():
    print_header()
    
    # Step 1: Check Python
    if not check_python_version():
        sys.exit(1)
    
    # Step 2: Check files
    if not check_files():
        print("\n⏸️  Setup paused. Please add missing files and run again.")
        sys.exit(1)
    
    # Step 3: Install dependencies
    print("\n" + "="*60)
    response = input("Install dependencies? (y/n): ").lower()
    if response == 'y':
        if not install_dependencies():
            print("\n❌ Installation failed. Please install manually:")
            print("   pip install playwright tabulate")
            sys.exit(1)
        
        if not install_playwright_browser():
            print("\n❌ Browser installation failed. Please install manually:")
            print("   playwright install chromium")
            sys.exit(1)
    else:
        print("⏭️  Skipped installation (assuming already installed)")
    
    # Step 4: Test scrape
    print("\n" + "="*60)
    response = input("Run test scrape? (y/n): ").lower()
    if response == 'y':
        run_test_scrape()
    else:
        print("⏭️  Skipped test scrape")
    
    # Step 5: Show next steps
    show_next_steps()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Setup cancelled by user. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        print("Please report this issue with the error details.")
        sys.exit(1)