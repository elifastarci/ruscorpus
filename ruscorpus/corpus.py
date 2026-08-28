
import json
import os


def load_raw_documents():
    """
    Load every scraped article out of corpus/raw/ and return them as one list of
    dictionaries.

    Each article was saved as its own file by the scraper (doc_0001.json, doc_0002.json,
    and so on), so this function's job is just to open every one of those files and
    collect what's inside them into a single list that the rest of the project can work
    with as one corpus.

    Takes:   nothing
    Returns: a list of document dictionaries, one per file in corpus/raw/, sorted by
             filename
    """

    # Sorting the filenames
    filenames = sorted(os.listdir("corpus/raw"))

    documents = []
    for filename in filenames:
        filepath = "corpus/raw/" + filename
        with open(filepath, "r", encoding="utf-8") as f:
            document = json.load(f)
        documents.append(document)

    return documents


def save_documents(documents, filename):
    """
    Save a list of document dictionaries to one JSON file, e.g. corpus/processed.json
    or corpus/annotated.json.

    Takes:   documents 
             filename  
    Returns: nothing
    """

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(documents, f, ensure_ascii=False, indent=4)


def load_documents(filename):
    """
    Load a list of document dictionaries back out of one JSON file, e.g.
    corpus/processed.json or corpus/annotated.json.

    Takes:   filename - the path to load from
    Returns: a list of document dictionaries
    """

    with open(filename, "r", encoding="utf-8") as f:
        documents = json.load(f)

    return documents


def filter_documents(documents, source=None, author=None, genre=None, license_name=None):
    """
    Narrow a list of documents down to the ones matching the given metadata.

    This is the brief's requirement to extract or filter texts by source, author, genre
    and licence. Each of the four filters is optional (its default is None, meaning
    "don't filter on this field"), so a caller can filter on just one of them, several
    together, or none at all.


    Takes:   documents     - a list of document dictionaries
             source        - only keep documents whose "source" contains this text
             author        - only keep documents whose "author" contains this text
             genre         - only keep documents whose "genre" contains this text
             license_name  - only keep documents whose "license" contains this text
    Returns: a new list containing only the documents that matched every filter given
    """

    filtered_documents = []

    for document in documents:
        # Each of these four checks skips the document (with continue) as soon as one
        # field fails to match, rather than combining all four into one condition. That
        # keeps each filter easy to read and easy to point out.

        if source is not None and source not in document["source"]:
            continue

        if author is not None and author not in document["author"]:
            continue

        if genre is not None and genre not in document["genre"]:
            continue

        if license_name is not None and license_name not in document["license"]:
            continue

        filtered_documents.append(document)

    return filtered_documents
