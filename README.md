# 🧠 Med Flashcards

Flashcards for medical school lectures, starting with **L4 Physiology & Functions of the Endocrine System (MD3 2569)** — 122 cards.

You write cards in simple **CSV files** (editable in Excel, Google Sheets, Numbers or any text editor). One Python script turns them into:

- **`dist/index.html`** — a study app that runs in any browser (phone or computer): flip cards, shuffle, filter by deck or tag, mark *Know it / Again*. Progress is saved in your browser.
- **`dist/anki/<deck>.txt`** — files ready to import into **Anki**.

No packages to install, just Python 3.9 or newer.

---

## Quick start

```bash
python flashcards.py build
```

Then open `dist/index.html` in your browser.

| Key | Action |
| --- | --- |
| Space / click | Flip card |
| ← → | Previous / next |
| 1 | Again (keep studying it) |
| 2 | Know it (removed from "not yet known") |

---

## Adding more flashcards later

### Option 1: edit the CSV (easiest for many cards)

Open `decks/l4_endocrine_physiology.csv` in Excel or Google Sheets and add rows:

| front | back | tags | image |
| --- | --- | --- | --- |
| What does D3 make? | **Reverse T3** (inactive) | thyroid high-yield | |

- `front`: the question. `back`: the answer.
- `**bold**` and `*italic*` work. A new line inside the cell becomes a line break.
- `tags`: optional, separated by spaces (e.g. `thyroid high-yield`). You can filter by tag in the app.
- `image`: optional. Put the picture in `images/` and write `images/your_picture.png`.

Save as **CSV (UTF-8)**, then run `python flashcards.py build` again.

### Option 2: from the command line

```bash
# one card
python flashcards.py add l4_endocrine_physiology --front "Main inhibitor of prolactin?" --back "**Dopamine**" --tags "pituitary"

# several cards, prompted one by one (empty Front to stop)
python flashcards.py add l4_endocrine_physiology
```

Cards whose question already exists are skipped automatically.

### Option 3: a new lecture = a new deck

```bash
python flashcards.py new l5_adrenal
python flashcards.py add l5_adrenal
```

Every `.csv` file in `decks/` becomes its own deck, and the app has a deck selector.

### Useful commands

```bash
python flashcards.py list       # decks, number of cards, tags
python flashcards.py validate   # finds empty cards, duplicates, missing images
```

---

## Put it on GitHub (and get a website)

1. Create a new repository on GitHub, then upload this folder or push it:
   ```bash
   git init
   git add .
   git commit -m "Endocrine flashcards"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<repo-name>.git
   git push -u origin main
   ```
2. On GitHub go to **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. Every push to `main` now checks the cards, rebuilds them, and publishes the app at
   `https://<your-username>.github.io/<repo-name>/`. That means you can add a card from the GitHub website, commit it, and the site updates by itself.

> Lecture slides and pictures may belong to your school. If the repository is public, add only images you are allowed to share, or keep the repository private.

---

## Import into Anki

1. Run `python flashcards.py build`.
2. In Anki: **File → Import** → choose `dist/anki/l4_endocrine_physiology.txt`.
3. The file already sets the separator, HTML, tags and deck name, so just click **Import**.
4. For cards with images, copy the picture files into Anki's `collection.media` folder.

---

## Project layout

```
decks/                 your cards (one CSV per deck)
images/                optional pictures used by cards
flashcards.py          build / add / new / list / validate
template.html          design of the study app
tests/                 automatic checks (python -m unittest discover -s tests)
.github/workflows/     GitHub Actions: validate, test, publish to Pages
dist/                  generated output (not committed)
```
