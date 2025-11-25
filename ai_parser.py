"""
AI Parser Module
Uses LLMs to intelligently parse and clean job data
"""

import json
import time

def parse_jobs_with_ai(raw_jobs, company_name, api_key, model="gemini"):
    """
    Use AI to parse and clean job listings
    
    Args:
        raw_jobs: List of raw job dictionaries
        company_name: Name of the company
        api_key: API key for the AI model
        model: Which AI model to use (gemini, openrouter, huggingface)
    
    Returns:
        List of cleaned and validated job dictionaries
    """
    
    if model == "gemini":
        return parse_with_gemini(raw_jobs, company_name, api_key)
    elif model == "openrouter":
        return parse_with_openrouter(raw_jobs, company_name, api_key)
    elif model == "huggingface":
        return parse_with_huggingface(raw_jobs, company_name, api_key)
    else:
        # Return raw jobs if no AI available
        return raw_jobs

def parse_with_gemini(raw_jobs, company_name, api_key):
    """Parse jobs using Google Gemini"""
    try:
        import google.generativeai as genai
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-pro')
        
        # Prepare prompt
        jobs_text = "\n".join([f"{i+1}. Title: {job['title']}, Link: {job['link']}" 
                               for i, job in enumerate(raw_jobs[:20])])
        
        prompt = f"""
You are a job data parser. Clean and validate these job listings from {company_name}.

Tasks:
1. Remove duplicate or near-duplicate jobs
2. Filter out non-job links (navigation, general info pages)
3. Standardize job titles
4. Ensure links are valid
5. Keep only AI/ML/Tech related positions if possible

Raw Jobs:
{jobs_text}

Return ONLY a JSON array of jobs in this format:
[
  {{"title": "Clean Job Title", "link": "https://..."}}
]

Do not include any explanation, only the JSON array.
"""
        
        response = model.generate_content(prompt)
        result_text = response.text.strip()
        
        # Extract JSON from response
        if "```json" in result_text:
            result_text = result_text.split("```json")[1].split("```")[0].strip()
        elif "```" in result_text:
            result_text = result_text.split("```")[1].split("```")[0].strip()
        
        parsed_jobs = json.loads(result_text)
        
        print(f"   🤖 AI parsed {len(parsed_jobs)} valid jobs")
        return parsed_jobs
        
    except ImportError:
        print("   ⚠️  google-generativeai not installed. Install with: pip install google-generativeai")
        return raw_jobs
    except json.JSONDecodeError as e:
        print(f"   ⚠️  AI returned invalid JSON: {str(e)}")
        return raw_jobs
    except Exception as e:
        print(f"   ⚠️  Gemini error: {str(e)}")
        return raw_jobs

def parse_with_openrouter(raw_jobs, company_name, api_key):
    """Parse jobs using OpenRouter (access to multiple models)"""
    try:
        import requests
        
        jobs_text = "\n".join([f"{i+1}. Title: {job['title']}, Link: {job['link']}" 
                               for i, job in enumerate(raw_jobs[:20])])
        
        prompt = f"""
You are a job data parser. Clean and validate these job listings from {company_name}.

Tasks:
1. Remove duplicate or near-duplicate jobs
2. Filter out non-job links
3. Standardize job titles
4. Keep only AI/ML/Tech positions if possible

Raw Jobs:
{jobs_text}

Return ONLY a JSON array: [{{"title": "...", "link": "..."}}]
"""
        
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "google/gemini-flash-1.5",  # Free model
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=30
        )
        
        response.raise_for_status()
        result = response.json()
        result_text = result['choices'][0]['message']['content'].strip()
        
        # Extract JSON
        if "```json" in result_text:
            result_text = result_text.split("```json")[1].split("```")[0].strip()
        elif "```" in result_text:
            result_text = result_text.split("```")[1].split("```")[0].strip()
        
        parsed_jobs = json.loads(result_text)
        
        print(f"   🤖 AI parsed {len(parsed_jobs)} valid jobs")
        return parsed_jobs
        
    except Exception as e:
        print(f"   ⚠️  OpenRouter error: {str(e)}")
        return raw_jobs

def parse_with_huggingface(raw_jobs, company_name, api_key):
    """Parse jobs using HuggingFace Inference API"""
    try:
        import requests
        
        jobs_text = "\n".join([f"{i+1}. Title: {job['title']}, Link: {job['link']}" 
                               for i, job in enumerate(raw_jobs[:15])])  # Smaller limit for free tier
        
        prompt = f"""Clean these {company_name} jobs. Remove duplicates. Return JSON array only: [{{"title":"...","link":"..."}}]

Jobs:
{jobs_text}

JSON:"""
        
        # Using a free text generation model
        API_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2"
        
        headers = {"Authorization": f"Bearer {api_key}"}
        
        response = requests.post(
            API_URL,
            headers=headers,
            json={
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 1000,
                    "temperature": 0.3
                }
            },
            timeout=30
        )
        
        response.raise_for_status()
        result = response.json()
        
        if isinstance(result, list) and len(result) > 0:
            result_text = result[0].get('generated_text', '')
            
            # Extract JSON from the generated text
            if '[' in result_text and ']' in result_text:
                json_start = result_text.find('[')
                json_end = result_text.rfind(']') + 1
                json_text = result_text[json_start:json_end]
                
                parsed_jobs = json.loads(json_text)
                print(f"   🤖 AI parsed {len(parsed_jobs)} valid jobs")
                return parsed_jobs
        
        return raw_jobs
        
    except Exception as e:
        print(f"   ⚠️  HuggingFace error: {str(e)}")
        return raw_jobs

def simple_deduplication(jobs):
    """
    Simple rule-based deduplication without AI
    Use this as fallback if no API key is provided
    """
    seen_titles = set()
    unique_jobs = []
    
    for job in jobs:
        title_lower = job['title'].lower().strip()
        
        # Skip if we've seen similar title
        if title_lower in seen_titles:
            continue
        
        # Skip very short or very long titles
        if len(title_lower) < 10 or len(title_lower) > 150:
            continue
        
        # Skip navigation-like titles
        skip_keywords = ['view all', 'see all', 'more jobs', 'back to', 'home', 'login']
        if any(keyword in title_lower for keyword in skip_keywords):
            continue
        
        seen_titles.add(title_lower)
        unique_jobs.append(job)
    
    return unique_jobs

# Test function
if __name__ == "__main__":
    # Test with sample data
    test_jobs = [
        {"title": "Senior ML Engineer", "link": "https://example.com/job1"},
        {"title": "Senior ML Engineer", "link": "https://example.com/job1"},  # Duplicate
        {"title": "AI Researcher", "link": "https://example.com/job2"},
    ]
    
    print("Testing simple deduplication:")
    result = simple_deduplication(test_jobs)
    print(f"Input: {len(test_jobs)} jobs")
    print(f"Output: {len(result)} jobs")
    for job in result:
        print(f"  - {job['title']}")