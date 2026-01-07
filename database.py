"""
Database module for storing job listings
Creates separate tables for each company
"""

import sqlite3
from datetime import datetime
import re

class Database:
    def __init__(self, db_path="jobs.db"):
        """Initialize database connection"""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        
        # Create master table to track all companies
        self._create_companies_table()
        
        print(f"✅ Database connected: {db_path}")
    
    def _create_companies_table(self):
        """Create master table to track all companies"""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_name TEXT UNIQUE NOT NULL,
                table_name TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_scraped TIMESTAMP,
                total_jobs INTEGER DEFAULT 0
            )
        """)
        self.conn.commit()
    
    def create_company_table(self, company_name):
        """
        Create a table for a specific company
        Table schema: job_id, job_name, url, timestamp_scraped, last_updated
        """
        # Sanitize company name for table name
        table_name = self._sanitize_table_name(company_name)
        
        # Create table with proper schema
        self.cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT UNIQUE NOT NULL,
                job_name TEXT NOT NULL,
                url TEXT,
                timestamp_scraped TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create index on job_id for faster lookups
        self.cursor.execute(f"""
            CREATE INDEX IF NOT EXISTS idx_{table_name}_job_id 
            ON {table_name}(job_id)
        """)
        
        self.conn.commit()
        
        # Register company in master table
        self.cursor.execute("""
            INSERT OR IGNORE INTO companies (company_name, table_name)
            VALUES (?, ?)
        """, (company_name, table_name))
        self.conn.commit()
        
        print(f"✅ Table created/verified: {table_name}")
        
        return table_name
    
    def insert_job(self, company_name, job_id, job_name, url=""):
        """
        Insert or update a job posting
        Returns True if new job, False if existing job updated
        """
        table_name = self._sanitize_table_name(company_name)
        
        # Check if job already exists
        self.cursor.execute(f"""
            SELECT id FROM {table_name} WHERE job_id = ?
        """, (job_id,))
        
        existing = self.cursor.fetchone()
        
        if existing:
            # Update existing job
            self.cursor.execute(f"""
                UPDATE {table_name}
                SET job_name = ?,
                    url = ?,
                    last_updated = CURRENT_TIMESTAMP
                WHERE job_id = ?
            """, (job_name, url, job_id))
            self.conn.commit()
            return False  # Existing job
        else:
            # Insert new job
            self.cursor.execute(f"""
                INSERT INTO {table_name} (job_id, job_name, url)
                VALUES (?, ?, ?)
            """, (job_id, job_name, url))
            self.conn.commit()
            
            # Update company stats
            self._update_company_stats(company_name)
            
            return True  # New job
    
    def get_company_jobs(self, company_name, limit=None):
        """Get all jobs for a company"""
        table_name = self._sanitize_table_name(company_name)
        
        query = f"""
            SELECT job_id, job_name, url, timestamp_scraped, last_updated
            FROM {table_name}
            ORDER BY timestamp_scraped DESC
        """
        
        if limit:
            query += f" LIMIT {limit}"
        
        try:
            self.cursor.execute(query)
            jobs = self.cursor.fetchall()
            
            return [
                {
                    'job_id': job[0],
                    'job_name': job[1],
                    'url': job[2],
                    'timestamp_scraped': job[3],
                    'last_updated': job[4]
                }
                for job in jobs
            ]
        except sqlite3.OperationalError:
            # Table doesn't exist
            return []
    
    def get_recent_jobs(self, company_name, days=7):
        """Get jobs scraped in the last N days"""
        table_name = self._sanitize_table_name(company_name)
        
        self.cursor.execute(f"""
            SELECT job_id, job_name, url, timestamp_scraped, last_updated
            FROM {table_name}
            WHERE timestamp_scraped >= datetime('now', '-{days} days')
            ORDER BY timestamp_scraped DESC
        """)
        
        jobs = self.cursor.fetchall()
        
        return [
            {
                'job_id': job[0],
                'job_name': job[1],
                'url': job[2],
                'timestamp_scraped': job[3],
                'last_updated': job[4]
            }
            for job in jobs
        ]
    
    def search_jobs(self, company_name, keyword):
        """Search jobs by keyword in job name"""
        table_name = self._sanitize_table_name(company_name)
        
        self.cursor.execute(f"""
            SELECT job_id, job_name, url, timestamp_scraped, last_updated
            FROM {table_name}
            WHERE job_name LIKE ?
            ORDER BY timestamp_scraped DESC
        """, (f'%{keyword}%',))
        
        jobs = self.cursor.fetchall()
        
        return [
            {
                'job_id': job[0],
                'job_name': job[1],
                'url': job[2],
                'timestamp_scraped': job[3],
                'last_updated': job[4]
            }
            for job in jobs
        ]
    
    def get_all_companies(self):
        """Get list of all companies"""
        self.cursor.execute("""
            SELECT company_name, total_jobs, last_scraped
            FROM companies
            ORDER BY company_name
        """)
        
        return [row[0] for row in self.cursor.fetchall()]
    
    def get_company_stats(self, company_name):
        """Get statistics for a company"""
        table_name = self._sanitize_table_name(company_name)
        
        self.cursor.execute(f"""
            SELECT 
                COUNT(*) as total_jobs,
                MIN(timestamp_scraped) as first_scraped,
                MAX(timestamp_scraped) as last_scraped,
                COUNT(CASE WHEN timestamp_scraped >= datetime('now', '-7 days') THEN 1 END) as jobs_last_7_days
            FROM {table_name}
        """)
        
        stats = self.cursor.fetchone()
        
        return {
            'total_jobs': stats[0],
            'first_scraped': stats[1],
            'last_scraped': stats[2],
            'jobs_last_7_days': stats[3]
        }
    
    def delete_old_jobs(self, company_name, days=90):
        """Delete jobs older than N days"""
        table_name = self._sanitize_table_name(company_name)
        
        self.cursor.execute(f"""
            DELETE FROM {table_name}
            WHERE timestamp_scraped < datetime('now', '-{days} days')
        """)
        
        deleted_count = self.cursor.rowcount
        self.conn.commit()
        
        # Update company stats
        self._update_company_stats(company_name)
        
        return deleted_count
    
    def _update_company_stats(self, company_name):
        """Update statistics in companies table"""
        table_name = self._sanitize_table_name(company_name)
        
        self.cursor.execute(f"""
            SELECT COUNT(*) FROM {table_name}
        """)
        
        total_jobs = self.cursor.fetchone()[0]
        
        self.cursor.execute("""
            UPDATE companies
            SET total_jobs = ?,
                last_scraped = CURRENT_TIMESTAMP
            WHERE company_name = ?
        """, (total_jobs, company_name))
        
        self.conn.commit()
    
    def _sanitize_table_name(self, name):
        """Sanitize name for use as SQL table name"""
        # Remove special characters
        name = re.sub(r'[^a-zA-Z0-9_]', '_', name)
        # Remove consecutive underscores
        name = re.sub(r'_+', '_', name)
        # Remove leading/trailing underscores
        name = name.strip('_')
        # Ensure starts with letter
        if name and not name[0].isalpha():
            name = 'company_' + name
        return name.lower() or 'unknown_company'
    
    def export_to_csv(self, company_name, output_file):
        """Export company jobs to CSV"""
        import csv
        
        jobs = self.get_company_jobs(company_name)
        
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['job_id', 'job_name', 'url', 'timestamp_scraped', 'last_updated'])
            writer.writeheader()
            writer.writerows(jobs)
        
        print(f"✅ Exported {len(jobs)} jobs to {output_file}")
    
    def get_database_summary(self):
        """Get summary of entire database"""
        self.cursor.execute("""
            SELECT company_name, table_name, total_jobs, last_scraped
            FROM companies
            ORDER BY total_jobs DESC
        """)
        
        companies = self.cursor.fetchall()
        
        summary = []
        for company in companies:
            summary.append({
                'company': company[0],
                'table': company[1],
                'total_jobs': company[2],
                'last_scraped': company[3]
            })
        
        return summary
    
    def close(self):
        """Close database connection"""
        self.conn.close()
        print("✅ Database connection closed")


# Example usage and testing
if __name__ == "__main__":
    # Test database
    db = Database("test_jobs.db")
    
    # Create a company table
    db.create_company_table("OpenAI")
    
    # Insert some test jobs
    db.insert_job("OpenAI", "job_001", "Senior ML Engineer", "https://openai.com/job/001")
    db.insert_job("OpenAI", "job_002", "Research Scientist", "https://openai.com/job/002")
    db.insert_job("OpenAI", "job_003", "Software Engineer", "https://openai.com/job/003")
    
    # Try to insert duplicate (should update)
    db.insert_job("OpenAI", "job_001", "Senior ML Engineer - Updated", "https://openai.com/job/001")
    
    # Get all jobs
    jobs = db.get_company_jobs("OpenAI")
    print(f"\nTotal jobs: {len(jobs)}")
    for job in jobs:
        print(f"  - {job['job_name']} (ID: {job['job_id']})")
    
    # Get stats
    stats = db.get_company_stats("OpenAI")
    print(f"\nStats: {stats}")
    
    # Search
    results = db.search_jobs("OpenAI", "Engineer")
    print(f"\nSearch results for 'Engineer': {len(results)} jobs")
    
    # Summary
    summary = db.get_database_summary()
    print(f"\nDatabase summary:")
    for item in summary:
        print(f"  {item['company']}: {item['total_jobs']} jobs")
    
    db.close()