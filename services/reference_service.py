"""
Reference Service
Handles fetching and validating academic references
"""

from openai import OpenAI
import json
import re
import time
import requests
from typing import List, Dict
import os


class ReferenceService:
    """Service for fetching and validating academic references"""
    
    def __init__(self, api_key: str = None, model: str = "gpt-3.5-turbo"):
        self.client = OpenAI(api_key=api_key or os.environ.get('OPENAI_API_KEY'))
        self.model = model
    
    @staticmethod
    def extract_json(text: str) -> dict:
        """Extract and parse first JSON object from model output"""
        try:
            return json.loads(text)
        except Exception:
            pass
        
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise ValueError("No JSON object found")
        return json.loads(match.group(0))
    
    @staticmethod
    def clean_doi(doi_str: str) -> str:
        """Clean and normalize DOI string"""
        doi_str = (doi_str or "").strip()
        for prefix in ("https://doi.org/", "http://doi.org/", "doi.org/"):
            doi_str = doi_str.replace(prefix, "")
        return doi_str.strip().rstrip(".,);]}>\"'")
    
    @staticmethod
    def doi_url(doi: str) -> str:
        """Convert DOI to full URL"""
        return f"https://doi.org/{ReferenceService.clean_doi(doi)}"
    
    def verify_doi(self, doi: str, timeout: int = 10, retries: int = 2) -> bool:
        """
        Verify if DOI link is working
        
        Args:
            doi: The DOI string to verify
            timeout: Request timeout in seconds
            retries: Number of retry attempts
            
        Returns:
            True if DOI is valid and accessible
        """
        url = self.doi_url(doi)
        headers = {"User-Agent": "Mozilla/5.0 (Academic Reference Checker)"}
        
        for attempt in range(retries):
            try:
                response = requests.get(
                    url,
                    allow_redirects=False,
                    timeout=timeout,
                    headers=headers
                )
                
                # 2xx or 3xx means it's working
                if 200 <= response.status_code < 400:
                    return True
                
                # Retry on server errors
                if response.status_code in (408, 429, 500, 502, 503, 504):
                    time.sleep(1.5 ** attempt)
                    continue
                
                return False
                
            except requests.RequestException:
                if attempt < retries - 1:
                    time.sleep(1.5 ** attempt)
                    continue
                return False
        
        return False
    
    def fetch_references_simple(
        self,
        topic: str,
        n_refs: int = 5,
        max_age_years: int = 15
    ) -> List[str]:
        """
        Fetch references using standard OpenAI (no web search)
        Fallback method when web search is not available
        
        Returns:
            List of APA7 formatted reference strings
        """
        prompt = f"""
Return ONLY valid JSON (no markdown, no extra text).

JSON schema:
{{
  "references": [
    {{
      "apa7": "string (full APA 7 reference)",
      "doi": "string (DOI without https://doi.org/ prefix)",
      "url": "string (full https://doi.org/... URL)"
    }}
  ]
}}

Task:
Provide {n_refs + 2} REAL academic references for this topic.

Rules:
- Use APA 7 format
- Prefer peer-reviewed journal articles from last {max_age_years} years
- Each must have a valid DOI
- Format as single line (no line breaks)

TOPIC:
{topic}
""".strip()

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an academic librarian."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=2000
            )
            
            data = self.extract_json(response.choices[0].message.content)
            refs = data.get("references", [])
            
            validated_refs = []
            for ref in refs:
                if not isinstance(ref, dict):
                    continue
                
                apa7 = " ".join(str(ref.get("apa7", "")).split())
                doi = self.clean_doi(str(ref.get("doi", "")))
                
                if not doi:
                    continue
                
                # Build full reference with DOI URL
                doi_link = self.doi_url(doi)
                if "doi.org/" not in apa7.lower():
                    apa7 = f"{apa7} {doi_link}"
                
                validated_refs.append(f"[REF] {apa7}")
                
                if len(validated_refs) >= n_refs:
                    break
            
            return validated_refs
            
        except Exception as e:
            print(f"Error fetching references: {e}")
            return []
    
    def get_references(
        self,
        topic: str,
        n_refs: int = 5,
        max_age_years: int = 15,
        verify_dois: bool = False
    ) -> List[str]:
        """
        Main method to get references
        
        Args:
            topic: Topic or summary to find references for
            n_refs: Number of references needed
            max_age_years: Maximum age of publications
            verify_dois: Whether to verify DOI links (slower but more accurate)
            
        Returns:
            List of APA7 formatted references with [REF] prefix
        """
        # For now, use simple method (web search requires special API access)
        refs = self.fetch_references_simple(topic, n_refs, max_age_years)
        
        if verify_dois:
            # Verify DOI links if requested
            verified_refs = []
            for ref in refs:
                # Extract DOI from reference
                doi_match = re.search(r'10\.\d{4,}/[^\s]+', ref)
                if doi_match:
                    doi = self.clean_doi(doi_match.group(0))
                    if self.verify_doi(doi):
                        verified_refs.append(ref)
                        if len(verified_refs) >= n_refs:
                            break
            return verified_refs
        
        return refs[:n_refs]
