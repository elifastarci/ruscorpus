# Concordance lines (via NLTK) and a hand-written KWIC display.

from nltk.text import Text


def show_concordance(tokens, word, max_hits=25):
    """
    Print concordance lines for one word, using NLTK's own Text.concordance().

    This is NLTK doing the printing, not my own code. Text(tokens) wraps
    a plain token list so it understands .concordance(), which finds every occurrence
    of "word" and prints it centred in a line of surrounding context.

    Takes:   tokens   - a list of tokens to search (usually a whole corpus's tokens,
                        pooled across every document, or one document's)
             word     - the word to look for
             max_hits - the most concordance lines to print, so a very common word
                        doesn't flood the screen
    Returns: nothing
    """

    text = Text(tokens)
    text.concordance(word, lines=max_hits)


def show_kwic(tokens, word, window=5, max_hits=25):
    """
    Print Keyword-In-Context (KWIC) lines for one word, lined up on the keyword.

    Written by hand rather than using .concordance(), because .concordance() doesn't
    give control over the alignment, and KWIC is specifically supposed to have every
    occurrence of the keyword lined up in the same column so the left and right context
    can be scanned like columns rather than read line by line.

    Takes:   tokens   - a list of tokens to search
             word     - the word to look for
             window   - how many tokens of context to show on each side (default 5)
             max_hits - the most KWIC lines to print, so a very common word doesn't
                        flood the screen
    Returns: nothing
    """

    hits_shown = 0

    for index in range(len(tokens)):
        if hits_shown >= max_hits:
            break

        if tokens[index] != word:
            continue

        # Guard the start of the list: if the keyword is near the beginning, 
        # the index won't go negative.
        left_start = index - window
        if left_start < 0:
            left_start = 0

        left_context = tokens[left_start:index]
        right_context = tokens[index + 1:index + 1 + window]

        left_text = " ".join(left_context)
        right_text = " ".join(right_context)

        # Right-align the left side and left-align the right side, both padded to a
        # fixed width, so every keyword lines up in the same column regardless of how
        # much context came before or after it.
        print(left_text.rjust(40), word, right_text.ljust(40))

        hits_shown = hits_shown + 1
