# The command line entry point: argparse subcommands wiring together every module above.

import argparse
import json

from ruscorpus.corpus import load_raw_documents, load_documents, save_documents, filter_documents
from ruscorpus.scraper import crawl_wikipedia
from ruscorpus.preprocess import load_stopwords, preprocess_document
from ruscorpus.annotate import annotate_documents
from ruscorpus.frequency import word_frequency, character_frequency, calculate_ttr
from ruscorpus.ngrams import unigram_frequency, bigram_frequency, trigram_frequency
from ruscorpus.collocations import find_collocations
from ruscorpus.concordance import show_concordance, show_kwic
from ruscorpus.search import keyword_search, regex_search, annotation_search


def add_filter_arguments(subparser):
    """
    Add the four metadata filter options (--genre, --author, --source, --license) to
    one subcommand's parser.


    Takes:   subparser - one subcommand's argparse parser
    Returns: nothing. The four options are added onto subparser directly.
    """

    subparser.add_argument("--genre", default=None, help="only include documents whose genre contains this text")
    subparser.add_argument("--author", default=None, help="only include documents whose author contains this text")
    subparser.add_argument("--source", default=None, help="only include documents whose source contains this text")
    subparser.add_argument("--license", default=None, help="only include documents whose license contains this text")


def load_filtered_documents(args):
    """
    Load the full annotated corpus and narrow it down with whichever filter options
    were given on the command line.

    corpus/annotated.json is read here for every read only command (stats, frequency,
    ngrams, collocations, concordance, kwic, search).

    Takes:   args - the parsed command-line arguments, with .genre, .author, .source
                    and .license attributes
    Returns: the filtered list of document dictionaries
    """

    documents = load_documents("corpus/annotated.json")

    documents = filter_documents(
        documents,
        source=args.source,
        author=args.author,
        genre=args.genre,
        license_name=args.license,
    )

    return documents


def run_scrape():
    """
    The "scrape" subcommand: crawls the categories in data/seed_categories.json and
    saves the raw articles to corpus/raw/.
    """

    print("Scraping Russian Wikipedia categories listed in data/seed_categories.json...")

    with open("data/seed_categories.json", "r", encoding="utf-8") as f:
        seed_categories = json.load(f)

    crawl_wikipedia(seed_categories)

    print("Scrape finished. Raw articles saved to corpus/raw/.")


def run_preprocess():
    """
    The "preprocess" subcommand: tokenises and cleans every raw document, and saves
    the result to corpus/processed.json.
    """

    documents = load_raw_documents()
    print("Preprocessing", len(documents), "documents...")

    stopwords = load_stopwords()

    total_sentences = 0
    total_tokens = 0
    total_content_tokens = 0
    for document in documents:
        preprocess_document(document, stopwords)
        total_sentences = total_sentences + len(document["sentences"])
        total_tokens = total_tokens + len(document["tokens"])
        total_content_tokens = total_content_tokens + len(document["content_tokens"])

    save_documents(documents, "corpus/processed.json")

    print("Sentences:", total_sentences)
    print("Tokens after cleaning:", total_tokens)
    print("Tokens after stop word removal:", total_content_tokens)
    print("Preprocessing finished. Saved corpus/processed.json for", len(documents), "documents.")


def run_annotate():
    """
    The "annotate" subcommand: runs POS tagging over the processed corpus, and saves
    the result to corpus/annotated.json.
    """

    documents = load_documents("corpus/processed.json")
    print("Annotating", len(documents), "documents with part-of-speech tags...")

    annotate_documents(documents)

    save_documents(documents, "corpus/annotated.json")

    print("Annotation finished. Saved corpus/annotated.json for", len(documents), "documents.")


def run_stats(args):
    """
    The "stats" subcommand: prints corpus wide summary counts (documents, sentences,
    tokens, types, TTR, genres) for whichever documents survive the filter options.
    """

    documents = load_filtered_documents(args)
    print("Computing stats across", len(documents), "documents...")

    all_tokens = []
    total_sentences = 0
    genres_seen = []
    for document in documents:
        total_sentences = total_sentences + len(document["sentences"])

        for token in document["tokens"]:
            all_tokens.append(token)

        if document["genre"] not in genres_seen:
            genres_seen.append(document["genre"])

    number_of_types, number_of_tokens, ttr = calculate_ttr(all_tokens)

    print("Documents:", len(documents))
    print("Sentences:", total_sentences)
    print("Tokens:", number_of_tokens)
    print("Types:", number_of_types)
    print("TTR:", round(ttr, 4))
    print("Genres:", genres_seen)


def run_frequency(args):
    """
    The "frequency" subcommand: prints word frequency, or character frequency if
    --characters was given.
    """

    documents = load_filtered_documents(args)
    print("Computing frequency across", len(documents), "documents...")

    if args.characters:
        character_frequency(documents, top_n=args.top)
    else:
        word_frequency(documents, top_n=args.top)


def run_ngrams(args):
    """
    The "ngrams" subcommand: prints unigrams, bigrams or trigrams depending on --size.
    """

    documents = load_filtered_documents(args)
    print("Computing", args.size, "- grams across", len(documents), "documents...")

    if args.size == 1:
        unigram_frequency(documents, top_n=args.top)
    elif args.size == 2:
        bigram_frequency(documents, top_n=args.top)
    elif args.size == 3:
        trigram_frequency(documents, top_n=args.top)


def run_collocations(args):
    """
    The "collocations" subcommand: prints the bigram collocation table.
    """

    documents = load_filtered_documents(args)
    print("Computing collocations across", len(documents), "documents...")

    find_collocations(documents, min_freq=args.min_freq, top_n=args.top, measure=args.measure, word=args.word)


def run_concordance(args):
    """
    The "concordance" subcommand: prints NLTK concordance lines for --word.
    """

    documents = load_filtered_documents(args)
    print("Searching for concordance lines for '" + args.word + "' across", len(documents), "documents...")

    all_tokens = []
    for document in documents:
        for token in document["tokens"]:
            all_tokens.append(token)

    show_concordance(all_tokens, args.word)


def run_kwic(args):
    """
    The "kwic" subcommand: prints hand aligned Keyword-In-Context lines for --word.
    """

    documents = load_filtered_documents(args)
    print("Searching for KWIC lines for '" + args.word + "' across", len(documents), "documents...")

    all_tokens = []
    for document in documents:
        for token in document["tokens"]:
            all_tokens.append(token)

    show_kwic(all_tokens, args.word, window=args.window, max_hits=args.max_hits)


def run_search(args):
    """
    The "search" subcommand: keyword, regular expression or part-of-speech search,
    depending on which of --keyword, --regex or --pos was given.
    """

    documents = load_filtered_documents(args)
    print("Searching across", len(documents), "documents...")

    if args.keyword is not None:
        keyword_search(documents, args.keyword)
    elif args.regex is not None:
        regex_search(documents, args.regex)
    elif args.pos is not None:
        annotation_search(documents, args.pos)
    else:
        print("Give one of --keyword, --regex or --pos.")


def main():
    """
    Build the argparse command line and dispatch to whichever run_* function matches
    the subcommand that was typed.
    """

    parser = argparse.ArgumentParser(description="A command-line toolkit for a Russian Wikipedia corpus.")
    subparsers = parser.add_subparsers(dest="command")

    # scrape: crawls Wikipedia and builds the raw corpus.
    subparsers.add_parser("scrape", help="crawl Russian Wikipedia and save the raw articles")

    # preprocess: sentences, tokens, stop word removal.
    subparsers.add_parser("preprocess", help="tokenise and clean the raw corpus")

    # annotate: POS tagging.
    subparsers.add_parser("annotate", help="run POS tagging over the processed corpus")

    # stats: corpus wide summary counts.
    stats_parser = subparsers.add_parser("stats", help="print corpus-wide summary counts")
    add_filter_arguments(stats_parser)

    # frequency: word frequency, or character frequency with --characters.
    frequency_parser = subparsers.add_parser("frequency", help="print word or character frequency")
    frequency_parser.add_argument("--top", type=int, default=20, help="how many results to print")
    frequency_parser.add_argument("--characters", action="store_true", help="show character frequency instead of word frequency")
    add_filter_arguments(frequency_parser)

    # ngrams: unigrams, bigrams or trigrams, chosen with --size.
    ngrams_parser = subparsers.add_parser("ngrams", help="print the most common unigrams, bigrams or trigrams")
    ngrams_parser.add_argument("--size", type=int, default=1, choices=[1, 2, 3], help="1 for unigrams, 2 for bigrams, 3 for trigrams")
    ngrams_parser.add_argument("--top", type=int, default=20, help="how many results to print")
    add_filter_arguments(ngrams_parser)

    # collocations: MI, t-score, Dice, log-likelihood, all four printed together.
    collocations_parser = subparsers.add_parser("collocations", help="print bigram collocations scored on four measures")
    collocations_parser.add_argument("--top", type=int, default=20, help="how many bigrams to print")
    collocations_parser.add_argument("--min-freq", type=int, default=5, help="minimum bigram frequency to be scored")
    collocations_parser.add_argument("--measure", default="ll", choices=["mi", "t", "dice", "ll"], help="which measure to sort the table by")
    collocations_parser.add_argument("--word", default=None, help="only show bigrams containing this word")
    add_filter_arguments(collocations_parser)

    # concordance: NLTK's own Text.concordance().
    concordance_parser = subparsers.add_parser("concordance", help="print concordance lines for a word")
    concordance_parser.add_argument("--word", required=True, help="the word to look for")
    add_filter_arguments(concordance_parser)

    # kwic: the hand written Keyword-In-Context display.
    kwic_parser = subparsers.add_parser("kwic", help="print Keyword-In-Context lines for a word")
    kwic_parser.add_argument("--word", required=True, help="the word to look for")
    kwic_parser.add_argument("--window", type=int, default=5, help="how many tokens of context on each side")
    kwic_parser.add_argument("--max-hits", type=int, default=25, help="the most KWIC lines to print")
    add_filter_arguments(kwic_parser)

    # search: keyword, regex or POS search - one of --keyword, --regex, --pos.
    search_parser = subparsers.add_parser("search", help="keyword, regular expression or part-of-speech search")
    search_parser.add_argument("--keyword", default=None, help="search for an exact word")
    search_parser.add_argument("--regex", default=None, help="search for tokens matching this regular expression")
    search_parser.add_argument("--pos", default=None, help="search for tokens tagged with this part-of-speech")
    add_filter_arguments(search_parser)

    args = parser.parse_args()

    # I check each subcommand one by one with if/elif, and call the matching
    # run_* function.
    if args.command == "scrape":
        run_scrape()
    elif args.command == "preprocess":
        run_preprocess()
    elif args.command == "annotate":
        run_annotate()
    elif args.command == "stats":
        run_stats(args)
    elif args.command == "frequency":
        run_frequency(args)
    elif args.command == "ngrams":
        run_ngrams(args)
    elif args.command == "collocations":
        run_collocations(args)
    elif args.command == "concordance":
        run_concordance(args)
    elif args.command == "kwic":
        run_kwic(args)
    elif args.command == "search":
        run_search(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
