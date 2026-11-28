| # | Reviewer | Blocker | Where applied |
|---|---|---|---|
| 1 | ASTRA | Item 4, bounded memory and local disk. A verified partition can move right after a checkpoint, so a later fold may need to read it. The fetch rule allowed fetching a cold partition only to confirm a possible repeat. It must also allow fetching one when a checkpoint folds new keys into it. | 5.5 "What is kept locally": the sentence beginning "A cold index partition is fetched" is replaced with the reviewer's text. |
