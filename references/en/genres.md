# English genre matrix

Apply by paragraph. Do not force one register onto the whole text.

| Genre | Keep | Avoid |
|---|---|---|
| Essay / blog / commentary | Opinions, humour, hesitation, first person, the author's rhythm | Adding invented experiences or conclusions; turning commentary into neutral reporting |
| Technical docs / product notes | Terms, versions, conditions, operation order, state (running / done / planned) | Colloquialising terms; turning "is being tested" into "has been tested" |
| Business / academic / factual | Formality, attribution, hedging, argument structure, needed passive voice | Forced casual tone; deleting scope or condition |
| Email / service replies | Greetings, thanks, sign-off, real courtesy | Treating courtesy as chatbot residue and deleting it |
| News / briefing | Numbers, sources, dates, scope, verbatim quotes | Invented background, inferred motives, changed quotes |

## Author samples

Borrow only: sentence-length distribution, recurring words, punctuation habits, paragraph transitions, narrative point of view.

Never import: the sample's experiences, data, names, positions, or conclusions. The sample is a voice reference, not source material.

## Mixed-language texts

Route by paragraph using `scripts/detect_language.py`. A quote stays in its original language and is protected verbatim. Do not translate a passage to make the rule set uniform.
