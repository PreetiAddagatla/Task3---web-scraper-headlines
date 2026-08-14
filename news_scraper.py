import requests
from bs4 import BeautifulSoup
import csv
import json
import argparse
from datetime import datetime
from urllib.parse import urljoin


HEADERS = {
    "User-Agent": "Mozilla/5.0"
}


# Reliable RSS news sources
WEBSITES = [
    {
        "name": "BBC News",
        "url": "https://feeds.bbci.co.uk/news/rss.xml"
    },
    {
        "name": "Hacker News",
        "url": "https://news.ycombinator.com/rss"
    }
]


def fetch_page(url):
    """Fetch webpage/RSS content."""

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=15
        )

        response.raise_for_status()

        return response.text

    except requests.exceptions.RequestException as e:
        print(f"Error fetching {url}: {e}")
        return None


def scrape_headlines(url, source_name):
    """Scrape headlines from an RSS feed."""

    html = fetch_page(url)

    if not html:
        return []

    soup = BeautifulSoup(html, "xml")

    articles = []
    seen_urls = set()

    items = soup.find_all("item")

    for item in items:

        title_tag = item.find("title")
        link_tag = item.find("link")
        date_tag = item.find("pubDate")

        if not title_tag or not link_tag:
            continue

        title = title_tag.get_text(strip=True)
        link = link_tag.get_text(strip=True)

        if not title or not link:
            continue

        if link in seen_urls:
            continue

        seen_urls.add(link)

        published_date = ""

        if date_tag:
            published_date = date_tag.get_text(strip=True)

        articles.append({
            "title": title,
            "url": link,
            "source": source_name,
            "published_date": published_date,
            "scraped_at": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        })

    return articles


def filter_by_keyword(articles, keyword):
    """Filter headlines using a keyword."""

    if not keyword:
        return articles

    keyword = keyword.lower()

    filtered_articles = []

    for article in articles:

        if keyword in article["title"].lower():
            filtered_articles.append(article)

    return filtered_articles


def save_to_csv(articles, filename):
    """Save articles to CSV."""

    if not articles:
        print("No articles available for CSV.")
        return

    try:

        with open(
            filename,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            fieldnames = [
                "title",
                "url",
                "source",
                "published_date",
                "scraped_at"
            ]

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(articles)

        print(f"CSV saved successfully: {filename}")

    except Exception as e:
        print(f"Error saving CSV: {e}")


def save_to_json(articles, filename):
    """Save articles to JSON."""

    if not articles:
        print("No articles available for JSON.")
        return

    try:

        with open(
            filename,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                articles,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(f"JSON saved successfully: {filename}")

    except Exception as e:
        print(f"Error saving JSON: {e}")


def display_articles(articles):
    """Display scraped headlines."""

    print("\n" + "=" * 70)
    print("SCRAPED HEADLINES")
    print("=" * 70)

    if not articles:
        print("No headlines found.")
        return

    for index, article in enumerate(articles, start=1):

        print(f"\n{index}. {article['title']}")
        print(f"   Source : {article['source']}")
        print(f"   URL    : {article['url']}")
        print(f"   Date   : {article['published_date']}")


def main():

    parser = argparse.ArgumentParser(
        description="News Headlines Web Scraper"
    )

    parser.add_argument(
        "--keyword",
        type=str,
        help="Filter headlines by keyword"
    )

    parser.add_argument(
        "--output",
        type=str,
        default="headlines.csv",
        help="CSV output filename"
    )

    parser.add_argument(
        "--json",
        type=str,
        default="headlines.json",
        help="JSON output filename"
    )

    args = parser.parse_args()

    all_articles = []

    print("\nStarting News Scraper...")
    print("-" * 50)

    for website in WEBSITES:

        print(f"Scraping: {website['name']}")

        articles = scrape_headlines(
            website["url"],
            website["name"]
        )

        print(
            f"Found {len(articles)} headlines "
            f"from {website['name']}"
        )

        all_articles.extend(articles)

    # Remove duplicates
    unique_articles = {}

    for article in all_articles:
        unique_articles[article["url"]] = article

    all_articles = list(unique_articles.values())

    # Keyword filtering
    all_articles = filter_by_keyword(
        all_articles,
        args.keyword
    )

    print(f"\nTotal articles: {len(all_articles)}")

    # Display
    display_articles(all_articles)

    # Save files
    save_to_csv(
        all_articles,
        args.output
    )

    save_to_json(
        all_articles,
        args.json
    )

    print("\nScraping completed successfully!")


if __name__ == "__main__":
    main()