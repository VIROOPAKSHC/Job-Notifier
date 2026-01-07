"""
Intelligent Job Extractor
Uses multiple strategies to detect and extract job listings from any career page
"""

import re
from urllib.parse import urljoin
import hashlib

class JobExtractor:
    def __init__(self):
        # Common CSS selectors used by career pages
        self.common_selectors = [
            # Generic job listing containers

    ### NEED INTELLIGENCE TO UNDERSTAND WHAT ARE REALLY RELEVANT AS JOB LISTING CONTAINERS ###
            "div[class*='job']",
            "div[class*='position']",
            "div[class*='opening']",
            "div[class*='career']",
            "li[class*='job']",
            "tr[class*='job']",
            "article[class*='job']",
            
            # Specific platforms
            "div[data-qa='job-list-item']",  # Workday
            "div[class*='job-tile']",  # Various
            "div[class*='JobCard']",  # Greenhouse, Lever
            "a[class*='job-link']",
            "div[id*='job']",
        ]
    
    ### CANT PUT A PREDEFINED SET, NEED INTELLIGENCE HERE ###

        # Keywords that indicate job-related links
        self.job_keywords = [
            'engineer', 'developer', 'scientist', 'researcher', 'analyst',
            'designer', 'manager', 'director', 'specialist', 'coordinator',
            'intern', 'associate', 'senior', 'junior', 'lead', 'principal',
            'architect', 'consultant', 'technician', 'administrator'
        ]
    
    async def extract_jobs_from_page(self, page, base_url):
        """
        Main extraction method - tries multiple strategies
        """
        jobs = []
        
        # Strategy 1: Common job listing patterns
        jobs = await self._extract_with_selectors(page, base_url)
        if jobs:
            return jobs
        
        # Strategy 2: Find job links by URL patterns
        jobs = await self._extract_by_url_patterns(page, base_url)
        if jobs:
            return jobs
        
        # Strategy 3: Find links with job-related text
        jobs = await self._extract_by_text_content(page, base_url)
        if jobs:
            return jobs
        
        return jobs
    
    async def _extract_with_selectors(self, page, base_url):
        """Try common CSS selectors"""
        jobs = []
        seen_ids = set()
        
        for selector in self.common_selectors:
            try:
                elements = await page.query_selector_all(selector)
                
                ### HOW IS THIS HEURISTIC PERFECT? OR EVEN NEARLY PERFECT? NEED INTELLIGENCE HERE ###
                if len(elements) < 3:  # Need at least 3 jobs for valid pattern
                    continue
                
                ### WHY ARE WE LIMITING TO 50? WHAT IF THERE ARE MORE? NEED INTELLIGENCE HERE ###
                for elem in elements[:50]:  # Limit to 50
                    job = await self._extract_job_from_element(elem, base_url)
                    if job and job['job_id'] not in seen_ids:
                        jobs.append(job)
                        seen_ids.add(job['job_id'])
                
                ### WHY ARE WE RETURNING IF WE FOUND A VALID PATTERN? NEED INTELLIGENCE HERE ###
                if len(jobs) >= 5:  # Found valid pattern
                    print(f"✅ Extracted {len(jobs)} jobs using selector: {selector}")
                    return jobs ## COMMENT OUT ##
                else:
                    jobs = []  # Reset if not enough jobs
                    
            except Exception as e:
                continue
        
        return jobs
    
    async def _extract_job_from_element(self, elem, base_url):
        """Extract job details from a single element"""
        try:
            # Try to find link within element
            link = await elem.query_selector('a[href]')
            if not link:
                # Element itself might be a link
                tag = await elem.evaluate('el => el.tagName')
                if tag.lower() == 'a':
                    link = elem
                else:
                    return None
            
            # Get job URL
            href = await link.get_attribute('href')
            if not href:
                return None
            
            # Make URL absolute
            if href.startswith('/'):
                url = urljoin(base_url, href)
            elif not href.startswith('http'):
                return None
            else:
                url = href
            
            # Get job title
            title = await elem.inner_text()
            title = title.strip()
            
            # Clean up title (remove extra whitespace, newlines)
            title = ' '.join(title.split())
            
            # Validate title length
            if len(title) < 5 or len(title) > 200:
                return None
            
            # Skip navigation-like links
            nav_keywords = ['view all', 'see all', 'show more', 'load more', 'back to', 'home']
            if any(keyword in title.lower() for keyword in nav_keywords):
                return None
            
            # Generate job ID
            job_id = self._extract_job_id_from_url(url, title)
            
            return {
                'job_id': job_id,
                'job_name': title,
                'url': url
            }
            
        except Exception as e:
            return None
    
    async def _extract_by_url_patterns(self, page, base_url):
        """Extract by looking for job-specific URL patterns"""
        jobs = []
        seen_ids = set()
        
        ### NOT SURE IF THEY ARE REAL OR EFFECTIVE, NEED INTELLIGENCE TO IDENTIFY RELEVANCE ###
        # URL patterns that indicate job listings
        url_patterns = [
            r'/job[s]?/',
            r'/position[s]?/',
            r'/opening[s]?/',
            r'/career[s]?/',
            r'/role[s]?/',
            r'/vacancy/',
            r'/vacancies/',
        ]
        
        # Get all links
        links = await page.query_selector_all('a[href]')
        
        for link in links[:100]:  # Limit to 100
            try:
                href = await link.get_attribute('href')
                text = await link.inner_text()
                text = text.strip()
                
                if not href or not text:
                    continue
                
                # Check if URL matches job patterns
                if any(re.search(pattern, href, re.IGNORECASE) for pattern in url_patterns):
                    # Make URL absolute
                    if href.startswith('/'):
                        url = urljoin(base_url, href)
                    elif not href.startswith('http'):
                        continue
                    else:
                        url = href
                    
                    # Clean title
                    title = ' '.join(text.split())
                    
                    # Validate
                    if len(title) < 5 or len(title) > 200:
                        continue
                    
                    # Generate ID
                    job_id = self._extract_job_id_from_url(url, title)
                    
                    if job_id not in seen_ids:
                        jobs.append({
                            'job_id': job_id,
                            'job_name': title,
                            'url': url
                        })
                        seen_ids.add(job_id)
                        
            except:
                continue
        
        if len(jobs) >= 3:
            print(f"✅ Extracted {len(jobs)} jobs by URL patterns")
            return jobs
        
        return []
    
    async def _extract_by_text_content(self, page, base_url):
        """Extract by looking for job-related text in links"""
        jobs = []
        seen_ids = set()
        
        # Get all links
        links = await page.query_selector_all('a[href]')
        
        for link in links[:150]:  # Check more links
            try:
                href = await link.get_attribute('href')
                text = await link.inner_text()
                text = text.strip().lower()
                
                if not href or not text:
                    continue
                
                # Check if text contains job keywords
                if any(keyword in text for keyword in self.job_keywords):
                    # Make URL absolute
                    if href.startswith('/'):
                        url = urljoin(base_url, href)
                    elif not href.startswith('http'):
                        continue
                    else:
                        url = href
                    
                    # Get original (non-lowercased) text
                    title = await link.inner_text()
                    title = ' '.join(title.strip().split())
                    
                    # Validate
                    if len(title) < 10 or len(title) > 200:
                        continue
                    
                    # Skip if it's just a keyword (too short)
                    if title.lower() in self.job_keywords:
                        continue
                    
                    # Generate ID
                    job_id = self._extract_job_id_from_url(url, title)
                    
                    if job_id not in seen_ids:
                        jobs.append({
                            'job_id': job_id,
                            'job_name': title,
                            'url': url
                        })
                        seen_ids.add(job_id)
                        
            except:
                continue
        
        if len(jobs) >= 3:
            print(f"✅ Extracted {len(jobs)} jobs by text content")
            return jobs
        
        return []
    
    def _extract_job_id_from_url(self, url, title):
        """Extract or generate unique job ID"""
        # Pattern 1: Numeric IDs in URL
        patterns = [
            r'/job[s]?/(\d+)',
            r'/position[s]?/(\d+)',
            r'/opening[s]?/(\d+)',
            r'job[_-]?id[=:](\d+)',
            r'position[_-]?id[=:](\d+)',
            r'id[=:](\d+)',
            r'/(\d{5,})',  # Any 5+ digit number
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url, re.IGNORECASE)
            if match:
                return match.group(1)
        
        # Pattern 2: Alphanumeric codes
        patterns = [
            r'/job[s]?/([a-zA-Z0-9\-_]+)',
            r'/position[s]?/([a-zA-Z0-9\-_]+)',
            r'/opening[s]?/([a-zA-Z0-9\-_]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url, re.IGNORECASE)
            if match:
                code = match.group(1)
                # Exclude common words
                if code.lower() not in ['apply', 'details', 'view', 'info']:
                    return code
        
        # Pattern 3: Last meaningful path segment
        path_parts = url.split('/')
        for part in reversed(path_parts):
            # Clean part
            part = re.sub(r'\.(html?|php|aspx?)$', '', part, re.IGNORECASE)
            part = re.sub(r'[?#].*$', '', part)
            
            if part and len(part) > 3 and len(part) < 50:
                if not part.lower() in ['job', 'jobs', 'position', 'positions', 'career', 'careers']:
                    return part
        
        # Fallback: Generate hash from URL + title
        unique_str = url + title
        return hashlib.md5(unique_str.encode()).hexdigest()[:12]
    
    def _clean_job_title(self, title):
        """Clean and normalize job title"""
        # Remove extra whitespace
        title = ' '.join(title.split())
        
        # Remove common prefixes/suffixes
        remove_patterns = [
            r'^Apply\s+for\s+',
            r'^Job:\s+',
            r'^Position:\s+',
            r'\s+-\s+Apply\s*$',
            r'\s+-\s+View\s+Details\s*$',
        ]
        
        for pattern in remove_patterns:
            title = re.sub(pattern, '', title, flags=re.IGNORECASE)
        
        return title.strip()


# Testing
if __name__ == "__main__":
    print("Job Extractor module - use with Playwright page object")
    print("Example:")
    print("  extractor = JobExtractor()")
    print("  jobs = await extractor.extract_jobs_from_page(page, base_url)")