# Front matter: title, abstract, keywords

Read `common.md` first. This brief serves the pair `paper-front-writer` and `paper-front-reviewer`.

## 1. What it is for, and where it stands

The front matter is what a reader sees before deciding to read on, and what the mentor reads first. It is written last, when the other chapters are final, because every word and number in it must stand in the body. All 12 reference papers have an abstract (one calls it "Summary"), and 11 have keywords.

## 2. What the writer needs and returns

Needs, from the paper brief: the venue with its abstract limit and keyword form; the aim, the tasks and the novelty; the glossary; the facts ledger; the finished chapters. Returns the title (or three candidates, when the authors have not chosen one), the abstract and the keywords, as `common.md`, section 12, says. The authors, their order and their affiliation are the authors' decision: never set the order; take them from the paper brief. The affiliation comes from the paper brief, in the form of the venue (the street address where the venue asks), with ORCID as the venue asks.

## 3. The moves

**Title.** A noun phrase of 12 to 16 words with no verb, no colon and no acronym: object, effect, purpose. "Modeling Bass Guitar String Vibration with Frequency- and Fret-Dependent Damping for Real-Time Sound Generation" (VIB p. 1); "Application of computational intelligence methods for the heterogeneous material stress state evaluation" (HAIT 2022). List several candidate titles first, and let the authors pick one.

**Abstract.** The order of IMRAD (M64, 2026-12-28): what the object is and why it matters, in one sentence or in the first half of one; the aim; the method in a few steps; the main results; the conclusion. The last sentence is a conclusion: what the results show, and the use that follows. The relevance is stated as a fact, not as a gap in the works of others. The model papers open on the aim itself, and the comment of the mentor outranks them where the reader of the venue does not know the object.

- It opens on the aim: "This paper investigates the influence of non-uniform fiber distribution on the effective elastic properties of unidirectional fiber-reinforced composites." (P37 p. 1); "This paper presents a data-driven computational approach for identifying and reconstructing the actual yield surfaces of polycrystalline materials." (P9 p. 1); "This work is devoted to the creation of a surrogate model" (HAIT p. 1).
- The method steps are in the present passive: "Based on the obtained statistical characteristics, regular and stochastic representative volume element (RVE) models are generated." (P37 p. 1)
- A journal abstract gives one to three numbers with their units; a workshop abstract may give none. A number appears with its condition: "demonstrates good agreement between the synthesized and original signals for the spectrum-driven method (Q = 0.031–0.057)" (VIB p. 1).
- It closes on the use: "The proposed approach can be used to improve the realism of micromechanical composite models" (P37 p. 1).

**Keywords.** 5 to 8 terms, from general to specific; the separator follows the venue (commas in CEUR and LNCS, semicolons in HAIT and MDPI).

## 4. The rules of this part

- The abstract states no gap and cites nothing. It must stand by itself, without the body and the reference list.
- Length by venue: LNCS 150 to 250 words, CEUR about 160 to 220, MDPI about 230, HAIT up to 450 (`common.md`, section 9); another venue's limit stands in the paper brief. Count each "%" as a word when the count is close to the limit.
- A method name gets its one plain sentence here too, or the abstract avoids the name (M21). A solver is named by its type (M22). A reference model is named by what it is, never "untrained" (M33).
- The quantity that the model predicts is named with its use in a few words; its short name alone ("the six unit-strain stress fields") is not understood by a reader who has not read the Introduction (M23).
- Every number of the abstract stands in the body with the same value, unit, data set and condition; the abstract adds no result and no claim that the body lacks.
- The words of the title are the words of the body: the LNCS paper has "Adaptive" in its title and "smart" in its body, which a reviewer marks.
- No "novel", no booster, no "we" (`common.md`, section 5).
- A claim of speed in the abstract rests on the full cost of the learned model (R3), or the abstract makes no claim of speed.

## 5. What the reviewer checks

- **B2.** The title is a noun phrase of 12 to 16 words with no colon.
- **B3.** The abstract gives the relevance, the aim, the method steps, the main results with numbers and, as its last sentence, the conclusion with the use (M64); it has the venue's length, no gap sentence and no citation.
- Each number and each name in the abstract and the title is found in the body and in the facts ledger, with the same value, unit, data set and condition (C4, C9). List every one that is not.
- The keywords: 5 to 8, general to specific, the venue's separator; each is a term that the body uses.
- The common checks of `common.md`, section 11.

## 6. What belongs elsewhere

The gap and the need belong to the Introduction. The tasks and the novelty sentence belong to the Problem statement. The limits belong to the Discussion and the Conclusions; the abstract may name the one condition under which its main number holds.
