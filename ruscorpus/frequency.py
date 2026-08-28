# Word frequency, character frequency, and Type-Token Ratio (TTR).

from nltk import FreqDist


def word_frequency(documents, top_n=20):
    """
    Work out how often each word form appears across the whole corpus, and print the
    most common ones.

    "tokens" (not content_tokens) is used here - lowercased and alphabetic-only, but
    with stop words still in. Frequency counts are meant to reflect the corpus as it
    actually reads, and "и", "в", "не" being extremely frequent is a genuine fact about
    the text, not something to hide. Removing stop words is the right call for collocations
    later, but not here.

    Takes:   documents - a list of document dictionaries, each with a "tokens" field
             top_n     - how many of the most common words to print
    Returns: an NLTK FreqDist built over every token in the corpus
    """

    # Pool every document's tokens into one list first, because word frequency is a
    # corpus-wide question, not a per-document one.
    all_tokens = []
    for document in documents:
        for token in document["tokens"]:
            all_tokens.append(token)

    # FreqDist counts how many times each distinct word form occurs in the list.
    freq = FreqDist(all_tokens)

    print("Top", top_n, "words in the corpus:")
    for word, count in freq.most_common(top_n):
        print(word, "-", count)

    # Frequency per 1,000
    total_words = len(all_tokens)
    top_word, top_count = freq.most_common(1)[0]
    per_thousand = (top_count / total_words) * 1000
    print("Most frequent word '" + top_word + "' occurs", round(per_thousand, 2), "times per 1,000 words")

    return freq


def character_frequency(documents, top_n=20):
    """
    Work out how often each individual character appears across the whole corpus, and
    print the most common ones.


    Takes:   documents - a list of document dictionaries, each with a "tokens" field
             top_n     - how many of the most common characters to print
    Returns: an NLTK FreqDist built over every character in every token in the corpus
    """

    # Loop every token, then every character inside that token, collecting them all
    # into one flat list of single characters.
    all_characters = []
    for document in documents:
        for token in document["tokens"]:
            for character in token:
                all_characters.append(character)

    freq = FreqDist(all_characters)

    print("Top", top_n, "characters in the corpus:")
    for character, count in freq.most_common(top_n):
        print(character, "-", count)

    return freq


def calculate_ttr(tokens):
    """
    Work out the Type-Token Ratio (TTR) for a list of tokens.

    In corpus linguistics a 'token' is every single word occurrence in a text,
    and a 'type' is every distinct word form. If a text has the word "язык" in
    it five times, that is five tokens but only one type.

    TTR = number of types / number of tokens

    A higher TTR means more varied vocabulary. The catch is that TTR falls as a
    text gets longer, because common words keep repeating while new types get
    rarer, so TTR should only be compared between texts of similar length.

    Takes:   tokens - a list of cleaned, lowercased word tokens
    Returns: (number of types, number of tokens, the TTR value)
    """

    # Count the tokens. This is just the length of the list, because every
    # item in the list is one word occurrence.
    number_of_tokens = len(tokens)

    # Stop here if the list is empty, otherwise the division below crashes.
    # This happens when a metadata filter matched no documents at all.
    if number_of_tokens == 0:
        return 0, 0, 0.0

    # Count the types. set() throws away duplicates, so what is left is one
    # entry per distinct word form.
    # Note that these are distinct WORD FORMS, not distinct lemmas. In Russian
    # "язык", "языка" and "языку" count as three types here even though they
    # all belong to one lexeme, because this project does not lemmatise.
    number_of_types = len(set(tokens))

    # Types divided by tokens. The answer is always between 0 and 1.
    ttr = number_of_types / number_of_tokens

    # Print all three numbers rather than just the ratio.
    return number_of_types, number_of_tokens, ttr


def report_ttr(documents):
    """
    Print the TTR for the whole corpus, and then again for every document one by one.


    Takes:   documents - a list of document dictionaries, each with a "tokens" field
    Returns: nothing
    """

    # Corpus-wide figure first: every document's tokens pooled into one list.
    all_tokens = []
    for document in documents:
        for token in document["tokens"]:
            all_tokens.append(token)

    corpus_types, corpus_tokens, corpus_ttr = calculate_ttr(all_tokens)
    print("Corpus-wide: types =", corpus_types, "tokens =", corpus_tokens, "TTR =", round(corpus_ttr, 4))

    # Then the same calculation again, one document at a time.
    print("Per document:")
    for document in documents:
        doc_types, doc_tokens, doc_ttr = calculate_ttr(document["tokens"])
        print(document["doc_id"], "-", document["title"], "- types =", doc_types, "tokens =", doc_tokens, "TTR =", round(doc_ttr, 4))
