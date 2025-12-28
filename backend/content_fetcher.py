import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import logging
from urllib.parse import urljoin, urlparse
from retry import retry
from config import Config

logger = logging.getLogger(__name__)

class ContentFetcher:
    """
    Class to fetch and parse content from the deployed book website.
    """

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    @retry(max_attempts=3, delay=1.0, backoff=2.0, exceptions=(requests.RequestException,))
    def fetch_page(self, url: str) -> Optional[str]:
        """
        Fetch a single page from the book website.

        Args:
            url: URL of the page to fetch

        Returns:
            HTML content of the page or None if failed
        """
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            logger.info(f"Successfully fetched page: {url}")
            return response.text
        except requests.RequestException as e:
            logger.error(f"Failed to fetch page {url}: {str(e)}")
            raise

    def parse_book_structure(self, base_url: str) -> List[str]:
        """
        Parse the book website structure to get all page URLs.

        Args:
            base_url: Base URL of the book website

        Returns:
            List of URLs to all pages in the book
        """
        # For now, we'll implement a basic approach to find all internal links
        # In a real implementation, this might parse a sitemap or navigation structure
        urls = set()

        # Try to use the configured sitemap URL first if available
        sitemap_url = getattr(Config, 'SITEMAP_URL', urljoin(base_url, 'sitemap.xml'))

        try:
            sitemap_content = self.fetch_page(sitemap_url)
            if sitemap_content:
                urls.update(self._extract_urls_from_sitemap(sitemap_content, base_url))
        except:
            logger.info(f"No sitemap found at {sitemap_url}, using alternative approach")

        # If no sitemap, try to get URLs from the main page
        if not urls:
            main_page_content = self.fetch_page(base_url)
            if main_page_content:
                urls.update(self._extract_urls_from_page(main_page_content, base_url))

        # Add the base URL itself if it's not already included
        urls.add(base_url)

        return list(urls)

    def _extract_urls_from_sitemap(self, sitemap_content: str, base_url: str) -> List[str]:
        """
        Extract URLs from sitemap XML content.

        Args:
            sitemap_content: XML content of the sitemap
            base_url: Base URL for relative URL resolution

        Returns:
            List of extracted URLs
        """
        soup = BeautifulSoup(sitemap_content, 'xml')
        urls = []

        for url_elem in soup.find_all('url'):
            loc_elem = url_elem.find('loc')
            if loc_elem:
                url = loc_elem.text.strip()
                # Only include URLs that are part of our book site
                if url.startswith(base_url):
                    urls.append(url)

        return urls

    def _extract_urls_from_page(self, page_content: str, base_url: str) -> List[str]:
        """
        Extract URLs from a page's HTML content.

        Args:
            page_content: HTML content of the page
            base_url: Base URL for relative URL resolution

        Returns:
            List of extracted URLs
        """
        soup = BeautifulSoup(page_content, 'html.parser')
        urls = set()

        # Find all links
        for link in soup.find_all('a', href=True):
            href = link['href']
            full_url = urljoin(base_url, href)

            # Only include URLs that are part of our book site
            if full_url.startswith(base_url):
                urls.add(full_url)

        # Also look for other common content containers in Docusaurus sites
        content_containers = soup.find_all(['article', 'main', 'div'],
                                         class_=lambda x: x and
                                         ('markdown' in x or 'doc' in x or 'content' in x))

        for container in content_containers:
            for link in container.find_all('a', href=True):
                href = link['href']
                full_url = urljoin(base_url, href)

                if full_url.startswith(base_url):
                    urls.add(full_url)

        return list(urls)

    def extract_content_from_html(self, html_content: str, url: str) -> Dict[str, any]:
        """
        Extract clean text content and metadata from HTML.

        Args:
            html_content: HTML content to extract from
            url: URL of the page being processed

        Returns:
            Dictionary containing content and metadata
        """
        soup = BeautifulSoup(html_content, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Try to find the main content area (common in Docusaurus sites)
        content_elem = soup.find('main') or soup.find('article') or soup.find('div', class_='container')

        if not content_elem:
            # If no specific content area found, use body
            content_elem = soup.find('body')

        # Extract text content
        if content_elem:
            content = content_elem.get_text(separator=' ', strip=True)
        else:
            content = soup.get_text(separator=' ', strip=True)

        # Clean up excessive whitespace
        content = ' '.join(content.split())

        # Extract title
        title_elem = soup.find('title')
        title = title_elem.get_text().strip() if title_elem else 'Untitled'

        # Extract chapter/section title (look for h1, h2 tags)
        chapter_title = title
        h1_elem = soup.find('h1')
        if h1_elem:
            chapter_title = h1_elem.get_text().strip()
        else:
            h2_elem = soup.find('h2')
            if h2_elem:
                chapter_title = h2_elem.get_text().strip()

        # Extract section title if available
        section_title = ''
        h2_elem = soup.find('h2')
        if h2_elem and h2_elem != soup.find('h1'):
            section_title = h2_elem.get_text().strip()
        else:
            h3_elem = soup.find('h3')
            if h3_elem:
                section_title = h3_elem.get_text().strip()

        # Prepare metadata
        metadata = {
            'source_url': url,
            'chapter_title': chapter_title,
            'section_title': section_title,
            'page_title': title,
            'content_length': len(content),
            'extracted_at': None  # Will be set by caller
        }

        return {
            'content': content,
            'metadata': metadata
        }

    def fetch_all_book_content(self) -> List[Dict[str, any]]:
        """
        Fetch all content from the book website.

        Returns:
            List of dictionaries containing content and metadata for each page
        """
        logger.info(f"Starting to fetch all content from: {Config.BOOK_BASE_URL}")

        # Get all page URLs
        page_urls = self.parse_book_structure(Config.BOOK_BASE_URL)
        logger.info(f"Found {len(page_urls)} pages to process")

        all_content = []

        for i, url in enumerate(page_urls, 1):
            logger.info(f"Processing page {i}/{len(page_urls)}: {url}")

            try:
                html_content = self.fetch_page(url)
                if html_content:
                    content_data = self.extract_content_from_html(html_content, url)
                    content_data['metadata']['chunk_index'] = i
                    content_data['metadata']['extracted_at'] = None  # Will be set to current time

                    all_content.append(content_data)
                    logger.info(f"Successfully processed page: {url}")
                else:
                    logger.warning(f"Could not fetch content for page: {url}")
            except Exception as e:
                logger.error(f"Failed to process page {url}: {str(e)}")
                continue

        logger.info(f"Successfully fetched content from {len(all_content)} out of {len(page_urls)} pages")
        return all_content