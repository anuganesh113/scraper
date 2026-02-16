# Newsletter Scraper Architecture SOP

**Version:** 1.0  
**Created:** 2026-02-16T16:10:13+05:45  
**Last Updated:** 2026-02-16T16:10:13+05:45

---

## 🎯 Goal

Scrape AI-related articles from Ben's Bites and The AI Rundown newsletters, filtering for content published within the last 24 hours, and output structured JSON data for dashboard consumption.

---

## 📥 Inputs

### Configuration
- **Source Name:** `"bens_bites"` or `"ai_rundown"`
- **Time Window:** Last 24 hours from current timestamp
- **Output Path:** `.tmp/scraped_data/[source]_[timestamp].json`

### Environment Variables (if needed)
- `USER_AGENT`: Custom user-agent string for requests (default: modern browser UA)

---

## 📤 Outputs

### JSON Structure
```json
{
  "source": "string",
  "scraped_at": "ISO 8601 timestamp",
  "articles": [
    {
      "title": "string",
      "url": "string",
      "summary": "string (optional)",
      "published_date": "ISO 8601 timestamp or string",
      "category": "string (optional)",
      "image_url": "string (optional)"
    }
  ]
}
```

---

## 🛠️ Tool Logic

### Ben's Bites Scraper (`scrape_bens_bites.py`)

**Approach:**
1. **Fetch Archive Page:** GET request to `https://www.bensbites.com/archive`
2. **Parse HTML:** Use BeautifulSoup to extract article listings
3. **Extract Data:**
   - Title: Article headline
   - URL: Link to full post (`/p/[slug]`)
   - Date: Publication timestamp
   - Summary: Excerpt/preview text (if available)
4. **Filter by Date:** Only include articles from last 24 hours
5. **Output JSON:** Write to `.tmp/scraped_data/bens_bites_[timestamp].json`

**HTML Selectors (to be determined during implementation):**
- Archive container: TBD (inspect during build)
- Article items: TBD
- Title: TBD
- URL: TBD
- Date: TBD

**Error Handling:**
- **Network Errors:** Retry up to 3 times with exponential backoff
- **Parsing Errors:** Log error and skip malformed entries
- **No New Articles:** Return empty array with success status

---

### The AI Rundown Scraper (`scrape_ai_rundown.py`)

**Approach:**
1. **Fetch Archive Page:** GET request to `https://www.therundown.ai/archive` (or similar)
2. **Headers Required:**
   ```python
   headers = {
       'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
       'Accept': 'text/html,application/xhtml+xml',
       'Accept-Language': 'en-US,en;q=0.9'
   }
   ```
3. **Parse HTML:** Use BeautifulSoup to extract article listings
4. **Handle Pagination:** Check for "Next" button, scrape first page only initially
5. **Extract Data:**
   - Title: Headline
   - URL: Link to full issue
   - Date: Publication date
   - Author: Rowan Cheung (metadata)
6. **Filter by Date:** Only include articles from last 24 hours
7. **Output JSON:** Write to `.tmp/scraped_data/ai_rundown_[timestamp].json`

**HTML Selectors (to be determined during implementation):**
- Archive container: TBD
- Article items: TBD
- Title: TBD
- URL: TBD
- Date: TBD

**Error Handling:**
- **403 Errors:** Use custom headers and user-agent
- **Rate Limiting:** Add 1-2 second delay between requests
- **Network Errors:** Retry up to 3 times
- **No New Articles:** Return empty array with success status

---

## ⚠️ Edge Cases

### Date Parsing
- **Problem:** Different sources use different date formats
- **Solution:** Use `dateutil.parser.parse()` for flexible parsing
- **Fallback:** If parsing fails, log warning and skip article

### Duplicate Articles
- **Problem:** Same article may appear multiple times
- **Solution:** Use URL as unique identifier, deduplicate by URL

### Missing Data
- **Problem:** Some articles may lack summary or image
- **Solution:** Make these fields optional, use `None` or empty string

### Dynamic Content
- **Problem:** JavaScript-rendered content may not appear in HTML
- **Solution:** 
  - Start with `requests` + `BeautifulSoup`
  - If content is missing, escalate to Playwright (future iteration)

### Anti-Scraping Measures
- **Problem:** Websites may block or rate-limit scrapers
- **Solution:**
  - Use realistic user-agent headers
  - Add delays between requests (1-2 seconds)
  - Respect `robots.txt` (check manually)
  - Implement exponential backoff on errors

---

## 🧪 Testing Strategy

### Unit Tests
- Test date filtering logic (24-hour window)
- Test JSON output structure validation
- Test error handling (network failures, parsing errors)

### Integration Tests
1. **Live Scrape Test:** Run scraper against real websites
2. **Validate Output:** Check JSON structure matches schema
3. **Date Filter Test:** Verify only recent articles are included
4. **Empty Result Test:** Confirm graceful handling when no new articles

### Manual Verification
1. Run scraper: `python tools/scrape_bens_bites.py`
2. Check output file: `.tmp/scraped_data/bens_bites_*.json`
3. Verify article count and dates
4. Spot-check 2-3 articles for accuracy

---

## 📝 Maintenance Notes

### When to Update This SOP
- HTML structure changes on source websites
- New data fields are needed
- Error patterns emerge that require new handling
- Performance optimizations are discovered

### Golden Rule
**Update this SOP BEFORE updating the code.** This document is the source of truth for scraper behavior.

---

## 🔄 Self-Annealing Process

When a scraper fails:

1. **Analyze:** Read error message and stack trace
2. **Diagnose:** Identify root cause (network, parsing, logic)
3. **Patch:** Fix the Python script in `tools/`
4. **Test:** Verify fix works with live data
5. **Document:** Update this SOP with new learning

**Example:**
- **Error:** "KeyError: 'published_date'"
- **Diagnosis:** Date field missing in some articles
- **Fix:** Add try/except for date extraction, use `None` as fallback
- **Update SOP:** Add to "Missing Data" edge case section
