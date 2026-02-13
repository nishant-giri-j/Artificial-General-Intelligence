"""
Web Browsing Capabilities
Allows the AGI to search the web, read pages, and open browsers.
"""

import webbrowser
import requests
from bs4 import BeautifulSoup
from googlesearch import search as google_search_lib
from typing import List, Dict, Optional

class Web:
    """Provides web browsing capabilities"""
    
    def __init__(self):
        print(f"✓ Web capabilities initialized")

    def google_search(self, query: str, num_results: int = 5) -> List[str]:
        """Perform a Google search and return URLs"""
        print(f"🌍 Searching Google for: {query}")
        try:
            results = []
            for url in google_search_lib(query, num=num_results, stop=num_results, pause=2):
                results.append(url)
            
            print(f"  Found {len(results)} results")
            return results
        except Exception as e:
            print(f"❌ Error searching Google: {e}")
            return []

    def read_page(self, url: str) -> str:
        """Read text content from a webpage"""
        print(f"📖 Reading page: {url}")
        try:
            # Fake user agent to avoid blocking
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove scripts and styles
            for script in soup(["script", "style"]):
                script.decompose()
                
            text = soup.get_text()
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            clean_text = '\n'.join(chunk for chunk in chunks if chunk)
            
            # Truncate if too long (5000 chars)
            if len(clean_text) > 5000:
                clean_text = clean_text[:5000] + "\n...[truncated]"
                
            return clean_text
        except Exception as e:
            print(f"❌ Error reading page: {e}")
            return f"Error: {e}"

    def open_browser(self, url: str) -> bool:
        """Open a URL in the user's real browser"""
        print(f"🌐 Opening in real browser: {url}")
        try:
            webbrowser.open(url)
            return True
        except Exception as e:
            print(f"❌ Error opening browser: {e}")
            return False
