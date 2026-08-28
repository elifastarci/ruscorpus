
import requests
from bs4 import BeautifulSoup
from nltk.tokenize import word_tokenize
import json
import time
import unicodedata

HEADERS = {"User-Agent": "Mozilla/5.0"}


def scrape_article(url, genre):
    """
    This function downloads one Russian Wikipedia article and turns it into a
    plain dictionary, the same shape I use everywhere else in this project when
    reading and writing JSON.

    Takes:   url   - the full Wikipedia article URL to fetch
             genre - a label saying which topic category this article came from,
                
    Returns: a dictionary with title, source, author, year, genre, license and
             text. 
    """

    # Fetch the page. headers=HEADERS makes the request look like it's coming from a
    # normal browser rather than a script.
    response = requests.get(url, headers=HEADERS)

    # Parse the HTML so specific elements can be pulled out of it.
    soup = BeautifulSoup(response.text, "html.parser")

    # The article title lives in Wikipedia's page heading, which always has this id.
    title_tag = soup.select_one("h1#firstHeading")
    title = title_tag.get_text(strip=True)

    # The article text sits inside <p> tags, inside div.mw-parser-output. But
    # Wikipedia now wraps each section of the article in a <section> tag, so
    # the actual paragraphs are one level deeper: div.mw-parser-output > section > p.
    paragraph_tags = soup.select("div.mw-parser-output section > p")

    # Build up the article text one paragraph at a time.
    paragraphs = []
    for paragraph_tag in paragraph_tags:

        paragraph_text = paragraph_tag.get_text(separator=" ", strip=True)

        if paragraph_text == "":
            continue

        paragraphs.append(paragraph_text)

    # Join the surviving paragraphs into one block of text, one paragraph per line.
    text = "\n".join(paragraphs)

    # Cyrillic can be represented in more than one way at the character level. Normalising to NFC here, at scrape time, means every document is
    # stored the same way, so later comparisons (frequency counts, search) aren't comparing
    # two different encodings of the same text.
    title = unicodedata.normalize("NFC", title)
    text = unicodedata.normalize("NFC", text)

    # Wikipedia articles are written and edited collectively by many people, so there is
    # no single named author - "Wikipedia contributors" is the standard way to attribute
    # this kind of collective authorship.
    author = "Wikipedia contributors"

    # The brief asks for a year, but Russian Wikipedia articles don't show a single
    # "publication year" on the page itself, since they're edited continuously. Using the
    # year the page was retrieved is the honest choice.
    year = time.strftime("%Y")

    # Russian Wikipedia's own text is published under this licence.
    license_name = "CC BY-SA 4.0"

    article = {
        "title": title,
        "source": url,
        "author": author,
        "year": year,
        "genre": genre,
        "license": license_name,
        "text": text,
    }

    return article


def get_category_article_links(category_url):
    """
    Fetch one Russian Wikipedia category page and pull out the links to the articles
    listed on it.

    Takes:   category_url - the full URL of one Wikipedia category page
    Returns: a list of full article URLs found on that category page
    """

    response = requests.get(category_url, headers=HEADERS)
    soup = BeautifulSoup(response.text, "html.parser")

    # The category listing lives inside div.mw-category.
    link_tags = soup.select("div.mw-category a")

    article_urls = []
    for link_tag in link_tags:
        href = link_tag.get("href")

        if href is None:
            continue

       
        if ":" in href:
            continue

        full_url = "https://ru.wikipedia.org" + href
        article_urls.append(full_url)

    return article_urls


def crawl_wikipedia(seed_categories, target_token_count=120000):
    """
    Crawl a list of Wikipedia categories, scraping every article link found on each
    category page and saving each one as its own JSON file in corpus/raw/.

    Some of these categories have well over a hundred articles in them, and scraping
    every single one across every category would take far longer than needed. So the
    target token count is split evenly across the categories, and each category stops
    once it has contributed its share. 

    Takes:   seed_categories    - a list of {"url": ..., "genre": ...} dictionaries,
                                   one per category page to crawl, loaded from
                                   data/seed_categories.json
             target_token_count - stop once roughly this many tokens have been saved,
                                   split evenly across the categories
    Returns: nothing. Each article is saved to corpus/raw/doc_NNNN.json as it is
             scraped, and a line is printed for every article (or skip) so a crawl
             that takes a few minutes doesn't look like it has frozen.
    """

    # Split the target evenly so every genre gets roughly the same amount of text,
    # instead of whichever category happens to be crawled first taking all of it.
    target_tokens_per_category = target_token_count // len(seed_categories)

    doc_number = 1
    running_token_count = 0

    for category in seed_categories:
        category_url = category["url"]
        genre = category["genre"]

        print("Category:", category_url, "(genre:", genre, ")")

        article_urls = get_category_article_links(category_url)

        category_token_count = 0

        for article_url in article_urls:
            # Check this category's own share of the target before scraping the next
            # article, so the crawl moves on to the next genre once this one has
            # contributed enough.
            if category_token_count >= target_tokens_per_category:
                print("Reached this category's share of the target, moving on.")
                break

            # One dead or oddly-formatted page shouldn't take down a crawl that would
            # otherwise collect a hundred good articles. Anything that goes wrong for a
            # single URL (a network error, a page with none of the expected elements)
            # gets printed and skipped, rather than crashing the whole run.
            try:
                article = scrape_article(article_url, genre)
            except Exception as error:
                print("Skipping (failed):", article_url, "-", error)
                continue

            # Zero-padded to four digits, so the saved files sort in the same order
            # they were scraped in: doc_0001.json, doc_0002.json, ... doc_0100.json.
            doc_id = "doc_" + str(doc_number).zfill(4)
            article["doc_id"] = doc_id

            filename = "corpus/raw/" + doc_id + ".json"
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(article, f, ensure_ascii=False, indent=4)

            article_token_count = len(word_tokenize(article["text"]))
            category_token_count = category_token_count + article_token_count
            running_token_count = running_token_count + article_token_count

            print(doc_id, "-", article["title"], "-", article_token_count, "tokens - running total:", running_token_count)

            doc_number = doc_number + 1

            # Being polite to Wikipedia's servers: one request per second
            time.sleep(1)
