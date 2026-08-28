# Bigram collocations scored with MI, t-score, Dice and log-likelihood.

from nltk.collocations import BigramCollocationFinder
from nltk.metrics import BigramAssocMeasures


def find_collocations(documents, min_freq=5, top_n=20, measure="ll", word=None):
    """
    Score every bigram in the corpus on four association measures at once (MI,
    t-score, Dice, log-likelihood) and print them side by side in one table.

    Built from content_tokens, not tokens - if stop words were left in, the entire top
    of every one of these measures would just be preposition and article pairs like
    "в" next to "и", which says nothing interesting about the corpus. Stripping stop
    words out first is what leaves genuinely meaningful word pairs.

    A minimum frequency threshold is applied before scoring, per collocation tutorial and the project brief. 
    min_freq=5 means a bigram has to have occurred at least five times in the corpus before it is
    scored at all.


    Takes:   documents - a list of document dictionaries, each with a "content_tokens"
                          field
             min_freq  - minimum number of times a bigram must occur to be scored
             top_n     - how many bigrams to print
             measure   - which score to sort the table by: "mi", "t", "dice" or "ll"
             word      - if given, only show bigrams containing this word
    Returns: nothing
    """

    # Pool every document's content_tokens into one list for the whole corpus.
    all_content_tokens = []
    for document in documents:
        for token in document["content_tokens"]:
            all_content_tokens.append(token)

    finder = BigramCollocationFinder.from_words(all_content_tokens)
    bigram_measures = BigramAssocMeasures()

    # finder.ngram_fd holds the raw count for every bigram the finder found.
    surviving_bigrams = []
    for bigram_pair, count in finder.ngram_fd.items():
        if count < min_freq:
            continue

        # If a specific word was asked for, only keep bigrams that contain it.
        if word is not None and word not in bigram_pair:
            continue

        surviving_bigrams.append(bigram_pair)

    # Score every surviving bigram on all four measures at once.
    results = []
    for bigram_pair in surviving_bigrams:
        word1, word2 = bigram_pair

        # MI   = log2((O * N) / (fx * fy))
        mi_score = finder.score_ngram(bigram_measures.pmi, word1, word2)

        # t    = (O - E) / sqrt(O), where E = (fx * fy) / N
        t_score = finder.score_ngram(bigram_measures.student_t, word1, word2)

        # dice = (2 * O) / (fx + fy)
        dice_score = finder.score_ngram(bigram_measures.dice, word1, word2)

        # LL   = 2 * sum(O * log(O / E))
        ll_score = finder.score_ngram(bigram_measures.likelihood_ratio, word1, word2)

        results.append({
            "bigram": bigram_pair,
            "mi": mi_score,
            "t": t_score,
            "dice": dice_score,
            "ll": ll_score,
        })

    # Sorting the table by whichever measure (bigram, mi etc.)was asked for. 
    def get_sort_value(result):
        return result[measure]

    results.sort(key=get_sort_value, reverse=True)

    print("Bigram collocations, sorted by", measure, "(min_freq =", min_freq, ")")
    print("bigram | mi | t | dice | ll")
    for result in results[:top_n]:
        print(result["bigram"], "|", round(result["mi"], 3), "|", round(result["t"], 3), "|", round(result["dice"], 3), "|", round(result["ll"], 3))
