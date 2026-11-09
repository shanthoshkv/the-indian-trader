---
name: book-notes
description: "Writes book documents with no calculator — trading mandate, thesis memo, short case, pair note, IC note, research-paper note. Limits and cases come from the user; no buy or sell call."
---

# Book notes

These notes have no calculator. A limit, a case, or a hedge ratio the user did not supply stays blank. None ends in a buy or a sell. Not investment advice.

## Pick the note

| User asks for | Reference | Checker |
| --- | --- | --- |
| Trading mandate, book mandate | `references/mandate.md` | none |
| Investment thesis, thesis memo | `references/thesis-memo.md` | `check-brief --kind thesis` |
| Short case, short thesis | `references/short-case.md` | `check-brief --kind short` |
| Pair note, pair trade | `references/pair-note.md` | none |
| Investment committee, IC note | `references/ic-note.md` | `check-brief --kind ic` |
| Research paper, hedge fund paper | `references/paper-note.md` | none |

Open the reference and follow it. Order of a full book: mandate → thesis → short case → book-risk → position-size → risk-gate → IC note. BLOCK from risk-gate stops the chain.
