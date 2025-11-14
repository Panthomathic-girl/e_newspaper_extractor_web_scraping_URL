import argparse
import logging
import sys
from src.config import load_config
from src.scraper import ImageScraper
from src.downloader import ImageDownloader
from src.utils import setup_logging, validate_url

def main():
    # Set up argument parser
    parser = argparse.ArgumentParser(description="Scrape e-newspaper content images from a URL")
    parser.add_argument("--url", type=str, help="URL of the e-newspaper (overrides config)")
    args = parser.parse_args()

    # Set up logging
    setup_logging()
    logger = logging.getLogger(__name__)
    print("Starting e-newspaper image scraper")
    logger.info("Starting e-newspaper image scraper")

    try:
        # Load configuration
        config = load_config()
        target_url = args.url if args.url else config.get("url")
        
        if not target_url:
            print("Error: No URL provided in config or command line")
            logger.error("No URL provided in config or command line")
            sys.exit(1)

        # Validate URL
        if not validate_url(target_url):
            print(f"Error: Invalid URL: {target_url}")
            logger.error(f"Invalid URL: {target_url}")
            sys.exit(1)

        print(f"Scraping e-newspaper content from: {target_url}")
        logger.info(f"Scraping e-newspaper content from: {target_url}")

        # Initialize scraper and downloader
        scraper = ImageScraper(target_url)
        downloader = ImageDownloader(config.get("output_dir", "output/images"))

        # Scrape image URLs
        print("Starting image scraping...")
        logger.info("Starting image scraping")
        image_urls = scraper.scrape_images()

        if not image_urls:
            print("Warning: No e-newspaper images found on the page")
            logger.warning("No e-newspaper images found on the page")
            sys.exit(0)

        print(f"Found {len(image_urls)} e-newspaper images")
        logger.info(f"Found {len(image_urls)} e-newspaper images")

        # Download images
        print("Starting image download...")
        logger.info(f"Starting download of {len(image_urls)} images")
        downloader.download_images(image_urls)

        print("E-newspaper image scraping and downloading completed successfully")
        logger.info("E-newspaper image scraping and downloading completed successfully")

    except Exception as e:
        print(f"Error: An error occurred: {str(e)}")
        logger.error(f"An error occurred: {str(e)}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()