# Hematology

Material for the Hematology subject goes here, in the same layout as `subjects/endocrine/`:

- `decks/<section>/*.csv` — flashcards (memorize, clinical, mcq, exam, mock, review)
- `lectures/<id>/slide_001.jpg …` + `lectures/lectures.json` — lecture slides
- `notes/<id>/page_001.jpg …` + `notes/notes.json` — summary notes (`python tools/add_notes.py -s hematology …`)
- `images/` — pictures used by cards (paths in the CSV are relative to this folder)
- `summatives.json` — which lectures belong to which exam

The pages link to Flashcards and Notes only once there is something in `decks/` and `notes/`.
