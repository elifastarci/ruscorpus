# Runs spaCy's Russian model over each document to add part-of-speech tags.

import spacy


def annotate_document(document, nlp):
    """
    This function runs spaCy's POS tagger on one document.

    I feed spaCy the document's raw text, not a token list. spaCy does its own
    tokenising as part of its pipeline, so giving it raw text is the normal way
    to use it.

    I only keep alphabetic tokens here (so no punctuation gets tagged), to stay
    consistent with how I cleaned tokens earlier.

    Takes:   document 
             nlp      - the spaCy Russian pipeline, loaded once outside this
                        function 
    Returns: nothing - This updates the document dictionary directly, adding
             "annotations", a list of {"token": ..., "pos": ...} pairs.
    """

    doc = nlp(document["text"])

    annotations = []
    for token in doc:
        if not token.is_alpha:
            continue

        annotations.append({
            "token": token.text.lower(),
            "pos": token.pos_,
        })

    document["annotations"] = annotations


def annotate_documents(documents):
    """
    Run POS tagging over every document in the corpus.

    Takes:   documents 
    Returns: nothing. Each document dictionary is updated in place with "annotations".
    """

    # Loading the model (ru_core_news_sm) once, before the loop, rather than inside it. 
    # Doing it once for the whole corpus instead of once per document is takes much shorter.
    nlp = spacy.load("ru_core_news_sm")

    document_number = 0
    for document in documents:
        annotate_document(document, nlp)

        document_number = document_number + 1

        # Printing a line every twenty documents so it doesn't look frozen
        if document_number % 20 == 0:
            print("Tagged", document_number, "of", len(documents), "documents")
