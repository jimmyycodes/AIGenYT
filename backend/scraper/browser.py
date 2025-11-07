import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By

class SeleniumScraper:
    """
    Selenium-based web scraper with headless browser support and user profile.
    """

    def __init__(self, profile_path, headless):
        """
        Initialize the Selenium scraper.

        Args:
            profile_path: Path to Chrome user profile directory
            headless: Whether to run browser in headless mode
        """
        self.profile_path = profile_path
        self.headless = headless
        self.driver = None

    def _setup_driver(self):
        """Configure and initialize the Chrome WebDriver."""
        options = Options()

        # Headless mode
        if self.headless:
            options.add_argument("--headless=new")

        # Use user profile if provided
        if self.profile_path and os.path.exists(self.profile_path):
            options.add_argument(f"--user-data-dir={self.profile_path}")
            print(f"Using Chrome profile: {self.profile_path}")

        # Performance and stability options
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--remote-debugging-port=9222")
        options.add_argument("--start-maximized")
        options.add_argument("--disable-popup-blocking")
        options.add_argument("--disable-notifications")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

        # Initialize driver
        self.driver = webdriver.Chrome(options=options)

        # Set page load timeout
        self.driver.set_page_load_timeout(30)

        # Hide webdriver property
        self.driver.execute_cdp_cmd("Network.setUserAgentOverride", {
            "userAgent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        })
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    def scrape_url(self, url: str, wait_time: int = 20, scroll_page: bool = False) -> str:
        """
        Scrape the entire DOM from a given URL.

        Args:
            url: The URL to scrape
            wait_time: Time to wait for page to load (seconds)
            scroll_page: Whether to scroll through the page (default: False for speed)

        Returns:
            The page source HTML as a string
        """
        try:
            # Setup driver if not already initialized
            if not self.driver:
                self._setup_driver()

            print(f"\n{'='*60}")
            print(f"Navigating to: {url}")
            print(f"{'='*60}\n")

            # Navigate to URL
            self.driver.get(url)

            # Wait for page to load
            WebDriverWait(self.driver, wait_time).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # Additional wait for dynamic content (reduced from 2 to 1)
            time.sleep(1)

            # Only scroll if explicitly requested
            if scroll_page:
                print("Scrolling page to load lazy content...")
                self._scroll_page()

            # Get page source
            page_source = self.driver.page_source

            print(f"\n{'='*60}")
            print(f"Successfully scraped: {url}")
            print(f"Page title: {self.driver.title}")
            print(f"DOM length: {len(page_source)} characters")
            print(f"{'='*60}\n")
            
            return page_source
            
        except TimeoutException:
            print(f"ERROR: Timeout while loading {url}")
            raise
        except WebDriverException as e:
            print(f"ERROR: WebDriver exception: {str(e)}")
            raise
        except Exception as e:
            print(f"ERROR: Unexpected error: {str(e)}")
            raise
    
    def _scroll_page(self, max_scrolls: int = 5):
        """
        Scroll through the page to trigger lazy loading.
        
        Args:
            max_scrolls: Maximum number of scroll iterations (default: 5)
        """
        try:
            # Get scroll height
            last_height = self.driver.execute_script("return document.body.scrollHeight")
            scroll_count = 0
            
            while scroll_count < max_scrolls:
                # Scroll down
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                
                # Wait for new content to load (reduced from 1 to 0.5 seconds)
                time.sleep(0.5)
                
                # Calculate new scroll height
                new_height = self.driver.execute_script("return document.body.scrollHeight")

                # Break if no new content loaded
                if new_height == last_height:
                    break

                last_height = new_height
                scroll_count += 1

            # Scroll back to top
            self.driver.execute_script("window.scrollTo(0, 0);")
            print(f"Completed {scroll_count} scroll iterations")

        except Exception as e:
            print(f"Warning: Error during page scrolling: {str(e)}")

    def close(self):
        """Close the browser and clean up resources."""
        if self.driver:
            self.driver.quit()
            self.driver = None
            print("Browser closed successfully")
    
    def click_button_and_get_video_src(self, button_class: str, video_class: str, wait_time: int = 30) -> str:
        """
        Click a button and extract video source URL.
        
        Args:
            button_class: Class name of the button container
            video_class: Class name of the video player
            wait_time: Time to wait for elements (seconds)
            
        Returns:
            The video source URL
        """
        wait = WebDriverWait(self.driver, wait_time)

        print(f"\n{'='*60}")
        print(f"Looking for button container: {button_class}")
        print(f"{'='*60}\n")

        try:
            # Wait for the button container to be visible
            print("Step 1: Waiting for container...")
            container = wait.until(EC.visibility_of_element_located((By.CLASS_NAME, button_class)))
            print(f"✓ Container found: {container.tag_name}")
            
            # Find the artifact-library inside the container
            print("\nStep 2: Looking for artifact-library...")
            library = self.driver.execute_script(
                "return arguments[0].querySelector('artifact-library')", container
            )
            
            # Check if the library was found
            if not library:
                print("✗ artifact-library not found inside container")
                # Debug: print what's inside the container
                print("\nContainer HTML:")
                print(container.get_attribute('outerHTML')[:500])
                raise Exception("artifact-library not found inside container")
            print(f"✓ artifact-library found: {library.tag_name}")

            # Click the first artifact-library-item
            print("\nStep 3: Looking for first artifact-library-item...")
            first_item = self.driver.execute_script(
                "return arguments[0].querySelector('artifact-library-item')", library
            )

            # Check if the item was found
            if not first_item:
                print("✗ no artifact-library-item found")
                # Debug: count how many items exist
                item_count = self.driver.execute_script(
                    "return arguments[0].querySelectorAll('artifact-library-item').length", library
                )
                print(f"Total artifact-library-item count: {item_count}")
                raise Exception("no artifact-library-item found")
            print(f"✓ artifact-library-item found: {first_item.tag_name}")

            print("\nStep 4: Clicking artifact item...")
            # Scroll element into view first
            self.driver.execute_script("arguments[0].scrollIntoView(true);", first_item)
            time.sleep(0.5)
            
            # Click the item
            try:
                first_item.click()
                print("✓ Clicked using standard click")
            except Exception as e:
                print(f"Standard click failed: {e}")
                print("Trying JavaScript click...")
                self.driver.execute_script("arguments[0].click();", first_item)
                print("✓ Clicked using JavaScript")

            print("\nStep 5: Waiting for video player to load...")
            time.sleep(2)  # Wait for video player to load

            print(f"\nStep 6: Looking for video player: {video_class}")
            # Wait for video player to appear
            player = wait.until(EC.visibility_of_element_located((By.CLASS_NAME, video_class)))
            print(f"✓ Video player found: {player.tag_name}")

            print("\nStep 7: Extracting video src...")
            src = player.get_attribute("src")

            print(f"\n{'='*60}")
            print(f"Video src: {src or 'No src found'}")
            print(f"{'='*60}\n")
            return src or "No src found"
            
        except TimeoutException as e:
            print(f"\n✗ TIMEOUT ERROR: {str(e)}")
            print("Current page title:", self.driver.title)
            print("Current URL:", self.driver.current_url)
            raise
        except Exception as e:
            print(f"\n✗ ERROR: {str(e)}")
            print("Current page title:", self.driver.title)
            print("Current URL:", self.driver.current_url)
            raise

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()