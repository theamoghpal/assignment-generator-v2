"""
Content Generation Service
Handles article generation and citation insertion
"""

from openai import OpenAI
import json
import re
from typing import Dict, List
import os


class ContentService:
    """Service for generating academic content with citations"""
    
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
            raise ValueError("No JSON object found in model output")
        return json.loads(match.group(0))
    
    def generate_content(self, question: str, word_count: int = 1000) -> Dict[str, str]:
        """
        Generate article content with summary
        
        Args:
            question: The topic/question to write about
            word_count: Target word count for article
            
        Returns:
            dict with 'article' and 'summary_150_words' keys
        """
        prompt = f"""
Return ONLY valid JSON (no markdown, no extra text).

JSON schema:
{{
  "article": "string",
  "summary_150_words": "string (<=150 words)"
}}

Task:
Write the answer for the below question in simple words, paragraph form, around {word_count} words.
- Use headings on their own line like: "H1: ..." and "H2: ..."
- Keep body text in normal paragraphs.
Then provide a standalone summary in <=150 words.

QUESTION:
{question}
""".strip()

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert academic writer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=3000
        )
        
        data = self.extract_json(response.choices[0].message.content)
        
        # Trim summary to 150 words
        words = data["summary_150_words"].split()
        if len(words) > 150:
            data["summary_150_words"] = " ".join(words[:150])
        
        return data
    
    def add_citations(self, article: str, references: List[str]) -> str:
        """
        Add APA7 in-text citations to article
        
        Args:
            article: The article text with H1:/H2: headings
            references: List of APA7 formatted references
            
        Returns:
            Article with citations inserted
        """
        refs_block = "\n".join(references)
        
        prompt = f"""
Return ONLY valid JSON (no markdown, no extra text).

JSON schema:
{{
  "article_with_citations": "string"
}}

Task:
You will receive:
1) An article formatted with lines that may include:
   - "Title: ..."
   - "H1: ..."
   - "H2: ..."
2) A list of references (APA 7 style, each on its own line).

Your job:
- Rewrite ONLY the BODY PARAGRAPHS by inserting APA 7 in-text parenthetical citations after every 40-50 words.
- Use ONLY the provided references for citations.
- Use correct APA 7 in-text style, e.g. (Smith, 2021) / (Smith & Lee, 2020) / (Smith et al., 2019).
- Keep the SAME headings and title exactly as they appear.
- Do not add a References section in the output.
- Keep wording simple and natural; write in paragraph form.

ARTICLE:
{article}

REFERENCES (APA 7):
{refs_block}
""".strip()

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert at academic citations."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=4000
        )
        
        data = self.extract_json(response.choices[0].message.content)
        return data["article_with_citations"].strip()
