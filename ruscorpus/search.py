# Keyword search, regular expression search, and part-of-speech search.

import re


def keyword_search(documents, word):
    """
    Find every document containing an exact word, and print the sentences it appears in.

    Comparison is done with == after lowercasing both sides, so the search is not
    case-sensitive, but it does require an exact match: "язык" will not match "языка"
    or "языку". 

    Takes:   documents - a list of document dictionaries, each with "tokens" and
                          "sentences" fields
             word      - the exact word to search for
    Returns: nothing
    """

    word_lower = word.lower()

    for document in documents:
        hit_count = 0
        for token in document["tokens"]:
            if token == word_lower:
                hit_count = hit_count + 1

        if hit_count == 0:
            continue

        print(document["doc_id"], "-", document["title"], "-", hit_count, "hits")

        for sentence in document["sentences"]:
            if word_lower in sentence.lower():
                print("   ", sentence)


def regex_search(documents, pattern):
    """
    Find every token across the corpus matching a regular expression, and print which
    document each match came from.

    Since this project doesn't lemmatise, a regular expression from the start 
    of a word is how it finds every inflected form built on one stem instead. 
    or example the pattern "^книг" matches "книга", "книги", "книге",
    "книгу" and "книгой" - five different word forms of the same lexeme, caught by one
    pattern instead of five separate keyword searches.

    Takes:   documents - a list of document dictionaries, each with a "tokens" field
             pattern   - a regular expression to search for within each token
    Returns: nothing
    """

    for document in documents:
        matches = []
        for token in document["tokens"]:
            if re.search(pattern, token):
                matches.append(token)

        if len(matches) == 0:
            continue

        print(document["doc_id"], "-", document["title"], "-", matches)


def annotation_search(documents, pos, max_hits=25):
    """
    Find every token tagged with a given part-of-speech across the corpus, and print
    the token, its tag and which document it came from.


    A common tag like NOUN can match tens of thousands of tokens across the corpus, so
    max_hits limits how many of them get printed.

    Takes:   documents - a list of document dictionaries, each with an "annotations"
                          field
             pos       - the POS tag to search for, e.g. "NOUN"
             max_hits  - the most matches to print, so a common tag doesn't flood the
                         screen
    Returns: nothing
    """

    hits_shown = 0

    for document in documents:
        for annotation in document["annotations"]:
            if hits_shown >= max_hits:
                return

            if annotation["pos"] == pos:
                print(annotation["token"], "-", annotation["pos"], "-", document["doc_id"])
                hits_shown = hits_shown + 1
