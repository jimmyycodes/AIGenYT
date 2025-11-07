"""
Content discovery module using the Selenium scraper.
"""
import os
import sys
# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scraper.browser import SeleniumScraper
from config import CHROME_PROFILE_PATH

if __name__ == "__main__":
    # Example usage - browser stays open
    test_url = "https://notebooklm.google.com/notebook/9fd011a7-66c7-4451-8e21-91abd31b2fcf"
    
    # Don't use 'with' statement to keep browser open
    scraper = SeleniumScraper(
        profile_path=CHROME_PROFILE_PATH,
        headless=False
    )
    
    # Scrape the page first (fast - no scrolling)
    page_source = scraper.scrape_url(test_url, scroll_page=False)
    print(f"\nScraping completed! Content length: {len(page_source)} characters")
    
    # Click button and get video source
    video_src = scraper.click_button_and_get_video_src(
        button_class="artifact-library-container",
        video_class="video-player"
    )

    print(f"\n✅ Video Source URL: {video_src}")
    
    print("\nBrowser is staying open. Press Enter to close it...")
    
    # Keep the script running so browser stays open
    input()
    
    # Close browser when user presses Enter
    scraper.close()