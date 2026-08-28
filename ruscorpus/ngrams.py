# Unigrams, bigrams and trigrams over the corpus.

from nltk import FreqDist
from nltk import bigrams, trigrams


def unigram_frequency(documents, top_n=20, use_all_tokens=False):
    """
    Count how often each single word (unigram) appears across the corpus and print the
    most common ones.

    Defaults to content_tokens (stop words removed), because a plain unigram count over
    every token would just be dominated by "и", "в", "не" etc.

    Takes:   documents      - a list of document dictionaries
             top_n          - how many of the most common unigrams to print
             use_all_tokens - False (default) uses content_tokens; True uses tokens
    Returns: an NLTK FreqDist over the chosen token list
    """

    # Pool every document's tokens into one list for the whole corpus.
    all_tokens = []
    for document in documents:
        if use_all_tokens:
            token_list = document["tokens"]
        else:
            token_list = document["content_tokens"]

        for token in token_list:
            all_tokens.append(token)

    freq = FreqDist(all_tokens)

    print("Top", top_n, "unigrams:")
    for unigram, count in freq.most_common(top_n):
        print(unigram, "-", count)

    return freq


def bigram_frequency(documents, top_n=20, use_all_tokens=False):
    """
    Count how often each adjacent pair of words (bigram) appears across the corpus and
    print the most common ones.

    Same content_tokens-by-default reasoning as unigram_frequency() above.

    Takes:   documents      - a list of document dictionaries
             top_n          - how many of the most common bigrams to print
             use_all_tokens - False (default) uses content_tokens; True uses tokens
    Returns: an NLTK FreqDist over the bigrams built from the chosen token list
    """

    all_tokens = []
    for document in documents:
        if use_all_tokens:
            token_list = document["tokens"]
        else:
            token_list = document["content_tokens"]

        for token in token_list:
            all_tokens.append(token)

    # bigrams() pairs up each token with the one right after it.
    bigram_list = list(bigrams(all_tokens))
    freq = FreqDist(bigram_list)

    print("Top", top_n, "bigrams:")
    for bigram, count in freq.most_common(top_n):
        print(bigram, "-", count)

    return freq


def trigram_frequency(documents, top_n=20, use_all_tokens=False):
    """
    Count how often each run of three consecutive words (trigram) appears across the
    corpus and print the most common ones.

    Same content_tokens-by-default reasoning as unigram_frequency() above.

    Takes:   documents      - a list of document dictionaries
             top_n          - how many of the most common trigrams to print
             use_all_tokens - False (default) uses content_tokens; True uses tokens
    Returns: an NLTK FreqDist over the trigrams built from the chosen token list
    """

    all_tokens = []
    for document in documents:
        if use_all_tokens:
            token_list = document["tokens"]
        else:
            token_list = document["content_tokens"]

        for token in token_list:
            all_tokens.append(token)

    trigram_list = list(trigrams(all_tokens))
    freq = FreqDist(trigram_list)

    print("Top", top_n, "trigrams:")
    for trigram, count in freq.most_common(top_n):
        print(trigram, "-", count)

    return freq
