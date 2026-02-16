"""
Ben's Bites Newsletter Scraper

Scrapes recent AI articles from Ben's Bites (Substack) newsletter archive.
Filters for articles published within the last 24 hours.

Architecture SOP: architecture/newsletter_scraper.md
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from dateutil import parser as date_parser
import json
import os
import sys
from typing import List, Dict, Optional
import time

# Configuration
SOURCE_NAME = "bens_bites"
ARCHIVE_URL = "https://www.bensbites.com/archive"
OUTPUT_DIR = ".tmp/scraped_data"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# Time window: last 24 hours
TIME_WINDOW_HOURS = 24


def get_headers() -> Dict[str, str]:
    """Return HTTP headers for requests."""
    return {
        'User-Agent': USER_AGENT,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
    }


def fetch_archive_page(url: str, max_retries: int = 3) -> Optional[str]:
    """
    Fetch the archive page HTML with retry logic.
    
    Args:
        url: Archive page URL
        max_retries: Maximum number of retry attempts
        
    Returns:
        HTML content as string, or None if failed
    """
    for attempt in range(max_retries):
        try:
            print(f"Fetching {url} (attempt {attempt + 1}/{max_retries})...")
            response = requests.get(url, headers=get_headers(), timeout=10)
            response.raise_for_status()
            print(f"✓ Successfully fetched archive page ({len(response.text)} bytes)")
            return response.text
        except requests.RequestException as e:
            print(f"✗ Error fetching page: {e}")
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                print(f"  Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                print(f"✗ Failed after {max_retries} attempts")
                return None


def parse_date(date_string: str) -> Optional[datetime]:
    """
    Parse date string into datetime object.
    
    Args:
        date_string: Date string in various formats
        
    Returns:
        datetime object or None if parsing fails
    """
    try:
        return date_parser.parse(date_string)
    except (ValueError, TypeError) as e:
        print(f"  Warning: Could not parse date '{date_string}': {e}")
        return None


def is_within_time_window(article_date: datetime, hours: int = TIME_WINDOW_HOURS) -> bool:
    """
    Check if article date is within the specified time window.
    
    Args:
        article_date: Article publication date
        hours: Time window in hours
        
    Returns:
        True if within window, False otherwise
    """
    cutoff_date = datetime.now(article_date.tzinfo) - timedelta(hours=hours)
    return article_date >= cutoff_date


def scrape_bens_bites(html: str) -> List[Dict]:
    """
    Parse Ben's Bites archive HTML and extract article data.
    
    Args:
        html: Archive page HTML content
        
    Returns:
        List of article dictionaries
    """
    soup = BeautifulSoup(html, 'html.parser')
    articles = []
    
    # Find all article entries in the archive
    # Substack typically uses <div class="post-preview"> or similar
    # We'll try multiple selectors to be robust
    
    article_elements = (
        soup.find_all('div', class_='post-preview') or
        soup.find_all('div', class_='post') or
        soup.find_all('article') or
        soup.find_all('div', class_='archive-item')
    )
    
    print(f"Found {len(article_elements)} potential article elements")
    
    for idx, element in enumerate(article_elements):
        try:
            # Extract title
            title_elem = (
                element.find('h2') or
                element.find('h3') or
                element.find('a', class_='post-preview-title') or
                element.find('a')
            )
            
            if not title_elem:
                continue
                
            title = title_elem.get_text(strip=True)
            
            # Extract URL
            link_elem = element.find('a', href=True)
            if not link_elem:
                continue
                
            url = link_elem['href']
            if url.startswith('/'):
                url = f"https://www.bensbites.com{url}"
            
            # Extract date
            date_elem = (
                element.find('time') or
                element.find('span', class_='post-date') or
                element.find('div', class_='date')
            )
            
            published_date = None
            if date_elem:
                date_string = date_elem.get('datetime') or date_elem.get_text(strip=True)
                published_date = parse_date(date_string)
            
            # Extract summary (optional)
            summary_elem = (
                element.find('p', class_='post-preview-description') or
                element.find('div', class_='subtitle') or
                element.find('p')
            )
            summary = summary_elem.get_text(strip=True) if summary_elem else None
            
            # Extract image (optional)
            image_elem = element.find('img')
            image_url = image_elem.get('src') if image_elem else None
            
            # Build article object
            article = {
                'title': title,
                'url': url,
                'summary': summary,
                'published_date': published_date.isoformat() if published_date else None,
                'category': None,  # Not available in archive listing
                'image_url': image_url
            }
            
            # Filter by date if available
            if published_date:
                if is_within_time_window(published_date):
                    articles.append(article)
                    print(f"  ✓ [{idx+1}] {title[:60]}... (within 24h)")
                else:
                    print(f"  ✗ [{idx+1}] {title[:60]}... (too old)")
            else:
                # If no date, include it (better to have false positives)
                articles.append(article)
                print(f"  ? [{idx+1}] {title[:60]}... (no date, including anyway)")
                
        except Exception as e:
            print(f"  Error parsing article {idx+1}: {e}")
            continue
    
    return articles


def save_output(articles: List[Dict], source: str) -> str:
    """
    Save scraped articles to JSON file.
    
    Args:
        articles: List of article dictionaries
        source: Source name
        
    Returns:
        Output file path
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{source}_{timestamp}.json"
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    output = {
        'source': source,
        'scraped_at': datetime.now().isoformat(),
        'articles': articles
    }
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Saved {len(articles)} articles to {filepath}")
    return filepath


def main():
    """Main execution function."""
    print("=" * 60)
    print("Ben's Bites Newsletter Scraper")
    print("=" * 60)
    print(f"Source: {SOURCE_NAME}")
    print(f"Time Window: Last {TIME_WINDOW_HOURS} hours")
    print(f"Archive URL: {ARCHIVE_URL}")
    print("=" * 60)
    print()
    
    # Fetch archive page
    html = fetch_archive_page(ARCHIVE_URL)
    if not html:
        print("✗ Failed to fetch archive page. Exiting.")
        sys.exit(1)
    
    # Scrape articles
    print("\nParsing articles...")
    articles = scrape_bens_bites(html)
    
    if not articles:
        print("\n⚠ No articles found within the time window.")
        # Still save empty result
        save_output([], SOURCE_NAME)
    else:
        print(f"\n✓ Found {len(articles)} articles within last {TIME_WINDOW_HOURS} hours")
        
        # Save output
        output_path = save_output(articles, SOURCE_NAME)
        
        # Print summary
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"Total articles scraped: {len(articles)}")
        print(f"Output file: {output_path}")
        print("=" * 60)


if __name__ == "__main__":
    main()
