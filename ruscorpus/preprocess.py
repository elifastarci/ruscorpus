
import json
from nltk.tokenize import word_tokenize, sent_tokenize


def load_stopwords():
    """
    Load the Russian stop word list from data/stopwords_ru.json.

    The list is kept in its own JSON file, written by hand.

    Takes:   nothing
    Returns: a list of Russian stop words
    """

    with open("data/stopwords_ru.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    return data["stopwords"]


def preprocess_document(document, stopwords):
    """
    Turn one raw scraped document into sentences, tokens and content tokens (tokens
    with stop words removed), and add all three onto the document.

    The steps:
    1. Split into sentences first, worked out from punctuation (full stops, question marks
       and so on).
    2. Split into raw word tokens.
    3. Lowercase each token and keep only the alphabetic ones, so "Язык", "язык" and
       "язык25" don't get counted as different things later, and stray numbers or
       punctuation left over from tokenising don't get treated as words.
    4. Remove stop words from that cleaned list to get content_tokens.


    Takes:   document  
             stopwords 
    Returns: the raw token count (before lowercasing and cleaning). The document
             dictionary itself is updated in place with "sentences", "tokens" and
             "content_tokens".
    """

    text = document["text"]

    # Step 1: sentences, split before the punctuation gets pulled apart by tokenising.
    sentences = sent_tokenize(text)

    # Step 2: raw word tokens, punctuation and all.
    raw_tokens = word_tokenize(text)

    # Step 3: lowercase, alphabetic-only tokens. Written as a plain loop with .append(),
    # the same cleaning pattern as the intro notebook.
    tokens = []
    for raw_token in raw_tokens:
        lowered_token = raw_token.lower()
        if lowered_token.isalpha():
            tokens.append(lowered_token)

    # Step 4: content tokens, the same list with stop words taken out.
    content_tokens = []
    for token in tokens:
        if token not in stopwords:
            content_tokens.append(token)

    document["sentences"] = sentences
    document["tokens"] = tokens
    document["content_tokens"] = content_tokens

    return len(raw_tokens)
