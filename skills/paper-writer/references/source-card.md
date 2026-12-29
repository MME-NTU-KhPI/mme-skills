# The source card

One file for each cited work. A card records what the work says for this paper, read once, so that a later writer or reviewer reads the work again only where the card does not cover a statement. A reviewer still checks each "was not" statement and each number taken from a work in the work itself, because the card comes from the writer. The cards replace the table "Works to cite" of the paper brief.

## Where it lives, and who writes it

- A folder `cards/` beside the paper brief, one file `<key>.md` for each work; the key is the citation key of the bib file. Like the brief, the cards are working files: they never go into the paper or into a public release.
- The literature writer writes or extends a card each time it reads a work, in the cards folder that the paper brief names; the dispatch gives its path. Another writer that reads a work gives the claim, the quote and the page in its return. The main session writes a card when it checks a reference entry at its source, and adds the readings that the other writers and the reviewers return.
- A reviewer writes no card. A reviewer that reads a work because its card does not cover a statement reports the reading (the claim, the quote, the page) in its return, and the main session adds it to the card.
- A brief that still holds the old table "Works to cite" keeps it. Each work moves to a card at its next reading.

## The form

`scripts/cite_check.py` reads this form, so keep its lines and headings as they are.

```
# <key>

Reference: <authors, year, title, venue>
DOI: <doi or "none">
Read at: <full text | abstract | metadata>
Read on: <YYYY-MM-DD>
Origin: <the country of the publisher; the country of each affiliation of the authors>

## Claims used in the paper
| claim | quote (at most 25 words) | page or section |
|---|---|---|
| <what the paper says the work showed, in one sentence> | <the words of the work, copied> | <p. 5, Sec. 3.2, Table 2> |

## What it did not do
<each thing that a gap sentence of the paper says this work did not do, with the place in the work that shows it (its scope, its assumptions, its test cases); "absent from the full text" only when the full text was read>
```

## The rules of a card

- "Read at" says how far the work was read: the full text, the abstract only, or the metadata only (the record at the DOI or the arXiv number). A claim of the paper never rests on a card read at metadata. A card read at the abstract carries no number and no detail beyond the abstract.
- "Origin" gives the countries for the check C21 (`common.md`, section 8), taken from the work or its record and never from the names of the authors. A work that C21 excludes is not cited and gets no card.
- Each claim that the paper makes about the work has one row, with a quote copied from the work and its page, section, table or figure. A quote is at most 25 words: it proves the claim, it does not copy the work. A quote is never translated or rephrased.
- A number taken from a work stands in its quote, with its unit and its condition.
- "What it did not do" carries the gap sentences of the review (A6, M1). A "was not" statement needs the full text, or a place in the abstract that shows it.
- A direct quotation in the paper is copied from the quote of a card, in the language of the work.

## The check

```
python3 -I scripts/cite_check.py --cards <cards folder> --bib <refs.bib> --claims <claims.md> <chapter files>
```

It reports each citation key without a card or without a bib entry, each card without a "Read at" line or an "Origin" line, each card whose origin C21 excludes, each sentence that cites a card read at metadata, and each direct quotation that no quote of a cited card holds. With `--claims` it writes one entry for each sentence with a citation, followed by the claims of each cited card: the literature reviewer judges each sentence against its card from that list, and reads the work only where the card does not cover the sentence.
