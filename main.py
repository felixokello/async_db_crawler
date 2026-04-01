# Author: Felix Okello
# Email: felixokello78@gmail.com
# GitHub: https://github.com/felixokello

import asyncio
import aiohttp
import os
from bs4 import BeautifulSoup
from database import SessionLocal, init_db
from models import Book

# Configuration for Crawler
BASE_URL = "http://books.toscrape.com/catalogue/page-{}.html"
TOTAL_PAGES = 50 
CONCURRENCY_LIMIT = 10 # Control how many concurrent requests hit the server

def parse_html(html_content, base_page_url):
    """
    Parses the HTML and extracts book data. Runs synchronously since parsing is fast.
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    books_data = []

    # Find all book item containers on the page
    articles = soup.find_all('article', class_='product_pod')

    for article in articles:
        # Title is inside an h3 > a
        h3 = article.find('h3')
        if not h3:
            continue
            
        a_tag = h3.find('a')
        title = a_tag.get('title', a_tag.text)
        
        # URL construction
        relative_url = a_tag.get('href', '')
        url = f"http://books.toscrape.com/catalogue/{relative_url}"

        # Price is typically in a p tag with class price_color
        price_tag = article.find('p', class_='price_color')
        price_text = price_tag.text if price_tag else '0.0'
        # Convert '£51.77' -> 51.77
        try:
            price = float(price_text.replace('£', '').replace('Â', '').strip())
        except ValueError:
            price = 0.0

        # Stock status
        stock_tag = article.find('p', class_='instock availability')
        stock_status = stock_tag.text.strip() if stock_tag else "Unknown"

        # Rating is a class on a p tag (e.g., 'star-rating Three')
        rating_tag = article.find('p', class_='star-rating')
        rating = "None"
        if rating_tag and len(rating_tag.get('class', [])) > 1:
            rating = rating_tag['class'][1] # This maps to 'One', 'Two', 'Three', etc.

        books_data.append({
            'title': title,
            'price': price,
            'stock_status': stock_status,
            'rating': rating,
            'url': url
        })

    return books_data

async def fetch_page(session, page_num, semaphore):
    """
    Asynchronously fetches a single page with respect to the semaphore limit.
    """
    url = BASE_URL.format(page_num)
    async with semaphore:
        print(f"[*] Fetching {url} ...")
        try:
            async with session.get(url, timeout=15) as response:
                if response.status == 200:
                    html = await response.text()
                    return parse_html(html, url)
                else:
                    print(f"[!] Failed to fetch {url} (Status: {response.status})")
                    return []
        except Exception as e:
            print(f"[!] Exception fetching {url}: {e}")
            return []

async def run_crawler():
    """
    Main orchestrator for the async crawler pipeline.
    """
    # 1. Initialize the SQLite database tables
    init_db()

    # Semaphore to prevent DDOSing the server
    semaphore = asyncio.Semaphore(CONCURRENCY_LIMIT)
    all_extracted_books = []

    print(f"--- Starting Bulk Asynchronous Crawl: {TOTAL_PAGES} Pages ---")
    
    # 2. Open an aiohttp session and gather responses
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_page(session, page, semaphore) for page in range(1, TOTAL_PAGES + 1)]
        
        # Wait for all 50 concurrent requests to complete
        results = await asyncio.gather(*tasks)
        
        # Flatten the list of lists
        for page_data in results:
            all_extracted_books.extend(page_data)

    print(f"--- Crawl Complete! Extracted {len(all_extracted_books)} records ---")

    # 3. Pipeline Step: Save massive data concurrently into DB
    print("--- Inserting Data into Relational Database ---")
    db_session = SessionLocal()
    
    try:
        # Prevent duplicates using basic logic (A real pipeline uses db MERGE/UPSERT)
        existing_urls_query = db_session.query(Book.url).all()
        existing_urls = {row[0] for row in existing_urls_query}

        new_books = []
        for bd in all_extracted_books:
            if bd['url'] not in existing_urls:
                new_book = Book(
                    title=bd['title'],
                    price=bd['price'],
                    stock_status=bd['stock_status'],
                    rating=bd['rating'],
                    url=bd['url']
                )
                new_books.append(new_book)
        
        if new_books:
            # Bulk save for extreme database ingestion speed
            db_session.bulk_save_objects(new_books)
            db_session.commit()
            print(f"Successfully inserted {len(new_books)} new books into database!")
        else:
            print("No new books to insert (Pipeline ran smoothly).")
            
    except Exception as e:
        print(f"[!] Database error: {e}")
        db_session.rollback()
    finally:
        db_session.close()


if __name__ == "__main__":
    # Windows-specific fix for pure asyncio execution without warnings
    if os.name == 'nt':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    
    # Run the main async routine
    asyncio.run(run_crawler())
