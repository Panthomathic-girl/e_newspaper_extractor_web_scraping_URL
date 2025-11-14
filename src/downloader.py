import os
import requests
import logging
from urllib.parse import urlparse
from src.utils import create_directory

class ImageDownloader:
    """
    Class to download and save images locally.
    """
    def __init__(self, output_dir):
        self.output_dir = output_dir
        self.logger = logging.getLogger(__name__)
        create_directory(self.output_dir)

    def download_images(self, image_urls):
        """
        Download images from the provided URLs and save them locally.
        
        Args:
            image_urls (set): Set of image URLs to download
        """
        for idx, url in enumerate(image_urls, 1):
            try:
                # Get filename from URL
                parsed_url = urlparse(url)
                filename = os.path.basename(parsed_url.path)
                if not filename:
                    filename = f"image_{idx}.jpg"
                
                file_path = os.path.join(self.output_dir, filename)

                # Download image
                headers = {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                }
                response = requests.get(url, headers=headers, timeout=10, stream=True)
                response.raise_for_status()

                # Save image
                with open(file_path, "wb") as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                self.logger.info(f"Downloaded {filename} from {url}")

            except requests.RequestException as e:
                self.logger.error(f"Error downloading {url}: {str(e)}")
            except Exception as e:
                self.logger.error(f"Error saving image from {url}: {str(e)}")