# ruscorpus

A command-line Python package that scrapes a corpus of articles from Russian Wikipedia
and analyses them: word and character frequency, Type-Token Ratio, part-of-speech
tagging, n-grams, bigram collocations, concordance/KWIC, and keyword/regex/POS search.

Built for the Corpus Linguistics with Python course, University of Konstanz,
MA Speech and Language Processing, SS 2026/27.

## 1. Project overview

ruscorpus builds a Russian language corpus by crawling a set of Russian Wikipedia
categories, then runs a standard set of corpus linguistic analyses over it; all from
the command line, all in Python, with no external NLP APIs or LLMs embedded.

The toolkit is organised as one module per job:

| Module | Job |
|---|---|
| `scraper.py` | Scrapes articles and crawls categories |
| `corpus.py` | Loads and filters the corpus by metadata |
| `preprocess.py` | Sentence/word tokenisation and stop word removal |
| `annotate.py` | Part-of-speech tagging with spaCy |
| `frequency.py` | Word frequency, character frequency, TTR |
| `ngrams.py` | Unigrams, bigrams, trigrams |
| `collocations.py` | Bigram collocations: MI, t-score, Dice, log-likelihood |
| `concordance.py` | Concordance and KWIC |
| `search.py` | Keyword, regex and POS search |
| `cli.py` | The single command-line entry point wiring everything together |

## 2. Data collection approach

The corpus is built by crawling five Russian Wikipedia categories, each tagged with a
genre label:

| Category | Genre |
|---|---|
| Категория:Языки_России | linguistics |
| Категория:История_России | history |
| Категория:Физическая_география | geography |
| Категория:Химия | science |
| Категория:Романы_на_русском_языке | literature |

For each category page, every article link is pulled out with `soup.select("div.mw-category a")`, skipping any link whose href contains a colon. Each article is then scraped individually: the title comes from `h1#firstHeading`, and the body text comes from every `<p>` tag that is a direct child of a `<section>` inside `div mw-parser-output`.

The crawl target is split evenly across the five categories (roughly 24,000 tokens
each), rather than one stopping point. An early version stopped the whole crawl
once 120,000 tokens were reached in total, and because the first category alone was
large enough to hit that on its own, every document ended up tagged `linguistics` and
the genre filter had nothing to filter on. Splitting the target per category is what
gets a genuinely mixed genre corpus instead.

One request per second (`time.sleep(1)`) is used throughout, to be polite to
Wikipedia's servers.

## 3. System architecture and design decisions

- **Pipeline, not one whole body.** `scrape → preprocess → annotate` writes three
  successive JSON files (`corpus/raw/*.json` → `corpus/processed.json` →
  `corpus/annotated.json`), each a strict superset of the last. Every analysis command
  (`stats`, `frequency`, `ngrams`, `collocations`, `concordance`, `kwic`, `search`)
  reads `corpus/annotated.json`, so there is one file every read command
  agrees on.
- **`tokens` vs `content_tokens`.** Every processed document keeps two token lists:
  `tokens` (lowercased, alphabetic-only, stop words still in) and `content_tokens`
  (the same, with stop words removed). Frequency, TTR, concordance and KWIC run on
  `tokens`, because removing "и", "в", "не" etc. would make the context unreadable and would misrepresent how often they actually occur. Collocations and the default n-gram
  commands run on `content_tokens`, because leaving stop words in would put nothing but
  preposition and article pairs at the top of every collocation table.
- **No lemmatisation.** Only POS tagging was implemented. 
- **Metadata filtering is one function.** `filter_documents()` in `corpus.py` is the
  single place every `--genre`/`--author`/`--source`/`--license` filter goes through,
  used identically by all seven read only CLI subcommands.

## 4. Instalation

```bash
pip install -r requirements.txt
python -m spacy download ru_core_news_sm
```

**Character print issue:** Cyrillic output needs UTF-8 mode, or the terminal will crash trying to print it. Set this once per terminal session before running anything:

```bash
set PYTHONUTF8=1
```

## 5. Usage instructions

Everything runs through one entry point:

```bash
python -m ruscorpus.cli <command> [options]
```

Building the corpus (run once, in order):

```bash
python -m ruscorpus.cli scrape
python -m ruscorpus.cli preprocess
python -m ruscorpus.cli annotate
```

Every analysis command accepts the same four filter options, all going through
`filter_documents()`:

```
--genre linguistics               --author "Wikipedia contributors" (redundant)
--source wikipedia (redundant)    --license "CC BY-SA" (redundant)
```

## 6. Example commands

```bash
python -m ruscorpus.cli stats
python -m ruscorpus.cli frequency --top 20
python -m ruscorpus.cli frequency --top 20 --characters

python -m ruscorpus.cli ngrams --size 1 --top 20
python -m ruscorpus.cli ngrams --size 2 --top 20
python -m ruscorpus.cli ngrams --size 3 --top 20

python -m ruscorpus.cli collocations --top 20 --min-freq 5 --measure ll
python -m ruscorpus.cli collocations --word язык

python -m ruscorpus.cli concordance --word язык
python -m ruscorpus.cli kwic --word язык --window 5 --max-hits 30

python -m ruscorpus.cli search --keyword язык
python -m ruscorpus.cli search --regex "^язык"
python -m ruscorpus.cli search --pos NOUN

python -m ruscorpus.cli stats --genre geography
```

## 7. Example outputs

Real terminal output from my own run.

`python -m ruscorpus.cli stats`

```
Computing stats across 108 documents...
Documents: 108
Sentences: 5179
Tokens: 85100
Types: 24657
TTR: 0.2897
Genres: ['linguistics', 'history', 'geography', 'science', 'literature']
```

`python -m ruscorpus.cli frequency --top 10`

```
Computing frequency across 108 documents...
Top 10 words in the corpus:
в - 4084
и - 3164
на - 1372
с - 988
к - 562
по - 534
что - 492
не - 469
из - 441
году - 431
Most frequent word 'в' occurs 47.99 times per 1,000 words
```

`python -m ruscorpus.cli ngrams --size 2 --top 10`

```
Computing 2 - grams across 108 documents...
Top 10 bigrams:
('азербайджанский', 'язык') - 65
('азербайджанского', 'языка') - 54
('то', 'время') - 45
('xix', 'века') - 42
('азербайджанском', 'языке') - 41
('xx', 'века') - 34
('таким', 'образом') - 30
('во', 'время') - 28
('коэффициент', 'разделения') - 22
('декабря', 'года') - 21
```

`python -m ruscorpus.cli collocations --top 10 --min-freq 5 --measure ll` (sorted by
log-likelihood - meaningful, frequent pairs) versus `--measure mi` (sorted by
mutual information - rare pairs that just happen to always occur together):

```
Bigram collocations, sorted by ll (min_freq = 5 )
bigram | mi | t | dice | ll
('азербайджанский', 'язык') | 7.436 | 8.016 | 0.396 | 608.378
('азербайджанского', 'языка') | 7.976 | 7.319 | 0.425 | 556.073
('таким', 'образом') | 10.139 | 5.472 | 0.706 | 425.553
...

Bigram collocations, sorted by mi (min_freq = 5 )
('наши', 'дни') | 13.683 | 2.236 | 1.0 | 104.846
('лингва', 'франка') | 13.42 | 2.449 | 1.0 | 123.627
('террасное', 'земледелие') | 13.42 | 2.236 | 0.909 | 99.439
...
```

`python -m ruscorpus.cli kwic --word язык --window 5 --max-hits 5`

```
Searching for KWIC lines for 'язык' across 108 documents...
 со статьёй конституции является русский язык республики входящие в состав россии     
     выбор языка обучения статья русский язык в обязательном порядке преподается во   
алтайской уральской енисейской айнской нивхский язык является изолированным после каждого языка
             живых языка и мёртвых всего язык всего живых языка всего живых           
        данному языку является ли данный язык родным или изучен дополнительно или     
```

`python -m ruscorpus.cli search --regex "^язык"` - one pattern catching every
inflected form built on the same stem, in place of a lemmatiser:

```
doc_0001 - Языки России - ['языки', 'языки', 'языковым', 'языками', 'языка', 'языков', ...]
doc_0002 - Государственные и официальные языки в субъектах Российской Федерации - ['языком', 'язык', 'языки', ...]
```

`python -m ruscorpus.cli stats --genre geography`

```
Computing stats across 36 documents...
Documents: 36
Sentences: 948
Tokens: 14999
Types: 5735
TTR: 0.3824
Genres: ['geography']
```

## 8. Corpus description

- **Articles:** 108
- **Tokens (raw `word_tokenize` output, punctuation included):** 116,487
- **Tokens (cleaned - lowercased, alphabetic only):** 85,100
- **Types:** 24,657
- **Corpus-wide TTR:** 0.2897
- **Genres:** linguistics, history, geography, science, literature
- **Collected:** 25 August 2026
- **Source and licence:** Russian Wikipedia, text licensed CC BY-SA 4.0. This
  applies to the corpus text in `corpus/`; the source code in this repository is
  licensed separately under MIT (see LICENSE).

## 9. Challenges faced

- **Wikipedia's HTML.** I had to learn HTML basics in order to comprehend the example 
  code in the class. Then I used online sources to adjust the scraper for Russian 
  wikipedia. The scraper was originally written to select `div.mw-parser-output > p` 
  for the article body. On the live site this matched zero paragraphs. Wikipedia now 
  publishes every section of an article in a `<section>` tag, so real paragraphs sit 
  one level deeper (`div.mw-parser-output section > p`).
- **Cyrillic encoding.** Every file is opened with `encoding="utf-8"`, every
  `json.dump()` uses `ensure_ascii=False`, and every scraped string is passed through
  `unicodedata.normalize("NFC", ...)` at scrape time, since Cyrillic can be represented
  in more than one equivalent way at the character level. On Windows, the terminal
  itself also needs `PYTHONUTF8=1` set, or printing Cyrillic crashes with a
  `UnicodeEncodeError`, the default console can't display it.
- **`word_tokenize` wasn't built for Russian.** It handles Cyrillic acceptably because
  it splits on whitespace and punctuation rather than doing anything language specific,
  but it isn't a Russian aware tokeniser the way spaCy's `ru_core_news_sm` is.
- **No lemmatisation.** Russian nouns take six cases and adjectives agree in case,
  number and gender, so one lexeme surfaces as many different word forms. Since this
  toolkit doesn't lemmatise, type counts are counts of word forms, not lexemes, and TTR
  is higher than a lemma based TTR would be. `regex_search()` is how the toolkit works
  around this in practice: a pattern like `^язык` catches every inflected form built on
  one stem (`язык`, `языка`, `языке`, `языков`, `языками`, ...) in place of a
  lemma based search.
