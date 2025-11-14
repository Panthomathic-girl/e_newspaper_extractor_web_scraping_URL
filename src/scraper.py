import logging
from bs4 import BeautifulSoup
from src.utils import validate_url
from urllib.parse import urljoin
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class ImageScraper:
    """
    Class to scrape e-newspaper content images using Selenium.
    """
    def __init__(self, url):
        self.url = url
        self.logger = logging.getLogger(__name__)

    def scrape_images(self):
        """
        Scrape e-newspaper content images from the webpage.
        
        Returns:
            set: Set of unique image URLs
        """
        try:
            # Validate URL
            if not validate_url(self.url):
                self.logger.error(f"Invalid URL: {self.url}")
                print(f"Invalid URL: {self.url}")
                return set()

            # Set up Selenium
            options = Options()
            options.add_argument("--headless")  # Run in headless mode
            options.add_argument("--disable-gpu")
            options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
            driver = webdriver.Chrome(options=options)

            self.logger.info(f"Loading e-newspaper page: {self.url}")
            print(f"Loading e-newspaper page: {self.url}")
            driver.get(self.url)

            # Attempt to select an edition (e.g., Delhi) if needed
            try:
                # Adjust selector based on site structure (inspect page)
                edition_button = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "a[href*='delhi'], a[href*='edition']"))
                )
                edition_button.click()
                self.logger.info("Clicked on an edition (e.g., Delhi)")
                print("Clicked on an edition (e.g., Delhi)")
            except Exception as e:
                self.logger.info(f"No edition selection needed or failed: {str(e)}")
                print(f"No edition selection needed or failed: {str(e)}")

            # Wait for content to load
            try:
                WebDriverWait(driver, 15).until(
                    EC.presence_of_element_located((By.TAG_NAME, "img"))
                )
                self.logger.info("Page content loaded")
                print("Page content loaded")
            except Exception as e:
                self.logger.warning(f"Timeout waiting for images: {str(e)}")
                print(f"Timeout waiting for images: {str(e)}")

            # Get page source and parse
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, "html.parser")
            img_tags = soup.find_all("img")

            self.logger.info(f"Found {len(img_tags)} <img> tags")
            print(f"Found {len(img_tags)} <img> tags")

            # Log all image sources for debugging
            print("Inspecting all <img> src URLs:")
            for img in img_tags:
                src = img.get("src", "")
                self.logger.debug(f"Image src: {src}")
                print(f"Image src: {src}")

            # Collect image URLs
            image_urls = set()
            for img in img_tags:
                src = img.get("src")
                if not src:
                    continue

                # Handle relative URLs
                if src.startswith("/"):
                    src = urljoin(self.url, src)

                # Validate URL and check for image formats
                if not validate_url(src) or not src.lower().endswith((".jpg", ".jpeg", ".png", ".gif")):
                    continue

                # Relaxed filtering: Include images likely to be e-newspaper content
                # - Check for keywords in URL or class (e.g., 'page', 'epaper')
                # - Include larger images
                if any(keyword in src.lower() for keyword in ["page", "epaper", "news", "article"]) or \
                   any(keyword in " ".join(img.get("class", [])).lower() for keyword in ["page", "epaper", "content"]):
                    image_urls.add(src)
                    self.logger.debug(f"Found e-newspaper image: {src}")
                elif img.get("width") and int(img.get("width", 0)) > 200:  # Lowered threshold
                    image_urls.add(src)
                    self.logger.debug(f"Found large image: {src}")
                else:
                    image_urls.add(src)  # Include all valid images as fallback
                    self.logger.debug(f"Found fallback image: {src}")

            # Check for PDF links as a fallback
            pdf_urls = [a.get("href") for a in soup.find_all("a") if a.get("href", "").endswith(".pdf")]
            if pdf_urls:
                self.logger.info(f"Found {len(pdf_urls)} PDF links: {pdf_urls}")
                print(f"Found {len(pdf_urls)} PDF links: {pdf_urls}")
                # Note: PDF handling requires additional logic (see below)

            driver.quit()
            self.logger.info(f"Scraped {len(image_urls)} e-newspaper image URLs")
            print(f"Scraped {len(image_urls)} e-newspaper image URLs")
            if not image_urls and img_tags:
                print("No images matched e-newspaper criteria. Check logged <img> src URLs above or try a specific edition URL (e.g., https://epaper.patrika.com/delhi/2025-11-11).")
            return image_urls

        except Exception as e:
            self.logger.error(f"Error during scraping: {str(e)}", exc_info=True)
            print(f"Error during scraping: {str(e)}")
            return set()