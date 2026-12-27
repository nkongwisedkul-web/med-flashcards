# 🧠 Med Flashcards

Flashcards for medical school lectures, grouped by subject.

## 🏠 Subjects

The site opens on a **Home** page with one card per subject; each subject has its own Flashcards, Lectures and Notes
pages (and its own saved progress). Every page has a **🏠 Home** button to come back.

| Subject | Folder | Site |
| --- | --- | --- |
| 🦋 Endocrine System | `subjects/endocrine/` | `endocrine/index.html`, `endocrine/lectures.html`, `endocrine/notes.html` |
| 🩸 Hematology | `subjects/hematology/` | `hematology/index.html`, `hematology/lectures.html`, `hematology/notes.html` (L1.1–L10, Lab 1–5) |
| 💰 Finance (การเงินส่วนบุคคล) | `subjects/finance/` | `finance/index.html`, `finance/lectures.html`, `finance/notes.html` |

- Subjects (name, Thai name, icon, colour, description, search hints) are listed in **`subjects.json`**, in Home-page order.
  To add a subject, add a line there and create `subjects/<id>/` with the same folders as Endocrine
  (`decks/`, `lectures/`, `notes/`, `images/`, `summatives.json`).
- Old links (`lectures.html#l6/26`, `notes.html#…`) still work: they forward to Endocrine.
- Commands: `build`, `list` and `validate` cover every subject; `add`/`new` take `-s SUBJECT` (default `endocrine`),
  e.g. `python flashcards.py -s hematology new memorize/l1_hematopoiesis`. Notes: `python tools/add_notes.py -s hematology …`.

## 📊 My scores

`dashboard.html` (button on Home and on every flashcard page) shows, per subject, the score by type (Memorization, MCQ, …),
exam paper and topic (lecture), and **What I did**: one line per day + type + lecture, or per redo round.
Every line opens a review of its missed questions with your answer, the key and the explanation; **🔁 Redo** opens them
as a round of their own on the flashcard page (`index.html#redo`), which leaves the place saved in normal study alone.

- Score = correct ÷ answered, by the latest answer to each card; activity lines keep the first try. MCQs are scored by the option picked, flashcards by *Know it / Again*.
- Everything is in the browser's localStorage, like the saved progress (keys `…flashcards-results-v1` and `…flashcards-history-v1`, see `record()` in `template.html`),
  so each device has its own scores. Answers from before this page count in the scores; the activity list starts with it, and a flashcard marked *Again* before it counts as not done.
- Changing a card's front gives it a new id, so its old result no longer counts. `dist/<subject>/cards.js` holds the card text for the review.

## ➕ Adding material from the site

Home → **➕ เพิ่มเอกสาร** (`upload.html`) sends a file straight to this repo; GitHub then converts and publishes it (2–4 min):

| Type | File | What happens |
| --- | --- | --- |
| 📖 Lecture slides | PDF | `tools/add_lecture.py` → `subjects/<s>/lectures/<id>/slide_NNN.jpg` + `lectures.json` (slide text for search & card links) |
| 📝 Summary notes | PDF | `tools/add_notes.py` → 2 pages per picture (or 1) + `notes.json` |
| 🧠 Flashcards | CSV (UTF-8) | `subjects/<s>/decks/<section>/<deck>.csv`, checked by `validate` (a bad deck is rejected, the old one kept) |

The lecture code (L1, L5.1, Lab SUM2) gives the id (`l1`, `l5-1`, `lab-sum2`); uploading an existing code replaces it.
You can also pick the exam group (Summative 1, 2, … or a new one).

How it works: the page commits `inbox/<file>` + `inbox/<file>.json` (what it is) with the GitHub API →
`.github/workflows/process-uploads.yml` runs `tools/process_inbox.py`, commits the result, empties `inbox/` and starts the
site build. The page follows both runs and shows ✓ with a link when the page is live.

One-time setup on each device: a **fine-grained token** (GitHub → Settings → Developer settings → Fine-grained tokens)
for this repo only, with *Contents: Read and write* and *Actions: Read-only*. It is kept only in that browser
(remove it with "ลบ token"). Files up to 50 MB.

## 🩸 Hematology

| Lecture | 🔑 Memorization | 🩺 Clinically applied | ✅ MCQ | 🎓 Advanced USMLE | 📝 Siewing notes |
| --- | --- | --- | --- | --- | --- |
| L1.1 Hematopoiesis & bone marrow | 56 | 21 | 44 | 11 | 10 pages |
| L1.2 Lymphoid organs & blood cells | 40 | 20 | 34 | 8 | 8 pages |
| L2 RBC structure, metabolism & hemoglobin | 44 | 21 | 38 | 10 | 6 pages |
| L3.1 Blood collection | 25 | 10 | 16 | 6 | 3 pages |
| L3.2 CBC | 42 | 20 | 33 | 10 | 6 pages |
| L4 Introduction to anemia | 41 | 14 | 27 | 10 | 31 pages (L4–L7 combined) |
| L5.1 IDA, ACD, megaloblastic | 44 | 18 | 29 | 10 | L4–L7 |
| L5.2 Aplastic, renal, acute blood loss | 24 | 10 | 17 | 8 | L4–L7 |
| L5.3 Case study | 10 | 10 | – | – | L4–L7 |
| L6 Hemolytic anemia & cases | 63 | 24 | 30 | 14 | L4–L7 |
| L7 Thalassemia case study | 27 | 10 | 21 | 8 | L4–L7 |
| L8 Benign WBC disorders | 51 | 15 | 27 | 10 | 10 pages |
| L9 VHF & atypical lymphocyte | 37 | 15 | 16 | 10 | 11 pages |
| L10 Drug used in anemia | 57 | 20 | 24 | 12 | 12 pages |

**🔬 Lab (written exam)** · `decks/lab/`, pictures in `images/lab/`. The lab exam is written, so these are picture flashcards with A/B parts and no choices.

| Lab | Cards | File in the Lectures tab |
| --- | --- | --- |
| Lab 1 Bone marrow cells | 28 | 41 pages |
| Lab 2 CBC, blood smear, IDA, AA, megaloblastic | 31 | 44 pages |
| Lab 3 Hemolytic anemia & special tests | 30 | 52 pages |
| Lab 4 Thalassemia, Hb typing, OF | 34 | 49 pages |
| Lab 5 Benign WBC, atypical lymphocyte | 20 | 33 pages |
| BM31 past lab exam (recalled) | 19 | cards belong to the lab they ask about |

- Each lab file is the handout, then the lecturer's picture files, then the worksheet. Student name, ID, group, signatures and patient names are covered, and photos of the lab screen are cropped to the screen. Keep it that way when a file is replaced.

- Notes also has a 8-page cram sheet for L1–L10 (ทวนก่อนสอบ); `decks/mock/` has five mixed mock exams: `l1_l3_mock_exam_1.csv` (24 questions), `l1_l5_mock_exam_2.csv` (26), `l1_l9_mock_exam_3.csv` (30), `l1_l9_mock_exam_4.csv` (22) and `l1_l10_mock_exam_5.csv` (20).
- The **📚 ทบทวน** tab (`decks/review/`) has two 100-question sets: `set1_old_exam.csv` (recalled BM31, BM30 and BM28 questions, completed and checked against the slides; the back says which were filled in or corrected) and `set2_new_exam.csv` (new questions on other points of the slides). Like the mock exams, they are shown whole whatever lecture is chosen; the tag menu picks a lecture or a batch. Pictures: `images/exam/`.
- One notes PDF can cover several lectures: `tools/add_notes.py --covers l4,l5-1` writes `covers` in `notes.json`, and cards of those lectures link to it.
- The contact slides of L5.2, L5.3, L6 and L9 are left out of the Lectures tab.
- Each MCQ deck starts with the lecture's post-test questions (tag `post-test`, original wording and option order); L9 has none.
- The other MCQs follow the style of the lecturer's post test (language, length, pictures, number of options) at the same difficulty or harder; L9 follows its slide questions and cases. The back gives the key point and why each other option is wrong.
- The 40 exam questions printed in the slides (NL and others) are at the end of the MCQ decks, tag `NL-exam`. The three questions printed in L10 are the same as its post test.
- Notes, cards and questions use only what the slides teach, in the slides' own wording and language.
- The earlier version with extra USMLE facts (➕) is kept on the branch `hematology-usmle-version`, with its Word files in `archive/hematology-usmle-docx/`.
- `images/cells/` holds single cells cropped from the slides for picture questions (`show` = `front`);
  `images/l3-1/` and `images/l3-2/` are single slides cut from the 9-per-page handouts (`p2_7.jpg` = page 2, 7th slide).

## 💰 Finance (การเงินส่วนบุคคล, Midterm)

| Lecture | Slides | Siewing notes |
| --- | --- | --- |
| L1 การวางแผนการเงินส่วนบุคคล และงบการเงิน | 50 | 14 pages |
| L2 การพยากรณ์ทางการเงิน และมูลค่าของเงินตามเวลา | 71 | 25 pages |
| L3 การบริหารเงินสด สภาพคล่อง และค่างวด | 70 | 24 pages |
| L4 การบริหารภาษีเงินได้บุคคลธรรมดา | 68 | 25 pages |
| ทวนก่อนสอบ | – | 2 pages |

**Flashcards:** 128 theory cards (`decks/memorize/`) and 132 calculation cards (`decks/calc/`, tab 🧮 คำนวณ), one deck per lecture.
Calculation cards put the problem and any formula printed on the exam formula sheet on the front (📄, with its section number) and the substitution steps on the back;
📌 marks anything that is not on the sheet. 85 come from the slides and answer key, 47 are new drills with other numbers (tag `โจทย์ใหม่`).

**MCQ:** `decks/mcq/past_exam_bm29_31.csv`: 154 questions merged from the recalled BM29, BM30 and BM31 papers (188 entries, repeats joined; BM30 Q24 was blank).
Tags: topic (วางแผน, งบการเงิน, เงินสด-หนี้, มูลค่าเงิน, ภาษี, …), `ตรงชีท` / `นอกชีท` (covered by this year's slides or not), `BM29`–`BM31`,
`เติมตัวเลือก` (options written because the original had none or was incomplete), `เฉลยไม่ชัวร์` (ambiguous original). BM31 had no key, so those answers were worked out.
The optional `note` column (`l2/7`) links a card to a notes picture, because Thai text is not matched automatically.

L1 and L4 came as 9-slides-per-page handouts and were cut into single slides; the two slides with staff e-mail addresses were left out.
The notes include every slide exercise with the full question, the working and the answer.

**The rest of this README describes Endocrine System; its paths (`decks/…`, `lectures/…`, `notes/…`, `images/…`,
`summatives.json`) are inside `subjects/endocrine/`.**

# 🦋 Endocrine System

**Summative 1**

- **L1 Endocrine System** (overview: hormones, receptors, regulation, glands & disorders)
- **L2 Development & Anatomy of Pituitary and Pineal Glands** (parts, cell types & hormones, blood supply, embryology, congenital anomalies, pineal)
- **L3 Anatomy of Endocrine System II** (pancreas, adrenal, thyroid, parathyroid, adipose — gross, histology, embryology)
- **L4 Physiology & Functions of the Endocrine System (MD3 2569)**
- **L5.1 Point of Care Testing (POCT)** (definition & workflow, categories, CGM, analysis principles, measuring interval, critical value, QC, glucose interference, operator, procedure, errors, pros & cons)
- **L5.2 POCT in Clinical Application** (advantages & concerns, Hb, PT/INR self-testing models, cardiac markers, blood gas & lactate, infectious disease, urinalysis, CGM vs fingerstick vs lab, cases, managing unexpected results)
- **L6 Histology & Pathology of the Endocrine System** (pituitary apoplexy, Sheehan, PitNET, craniopharyngioma; thyroiditis, Graves, goiter, thyroid adenomas & carcinomas; parathyroid hyperplasia vs adenoma)
- **L7 Protein-Energy Malnutrition & Vitamin/Mineral Deficiency and Toxicity** (nutritional assessment, SAM, marasmus vs kwashiorkor, refeeding syndrome, vitamins A–K & B, zinc, copper, vitamin toxicity)
- **L8 Calcium Disorders** (calcium homeostasis, PTH & vitamin D; hypocalcemia: causes, approach, treatment; hypercalcemia: PHPT, FHH, malignancy, vitamin D/granulomas, milk-alkali, treatment)
- **L9 Clinical Correlation of Thyroid Diseases** (TFTs & TBG, scan/RAIU, autoantibodies; thyrotoxicosis: Graves, toxic nodules, thyroiditis, treatment; hypothyroidism: Hashimoto, central, levothyroxine; thyroid nodules & cancer; non-thyroidal illness)
- **L10 Pharmacological Treatment of Thyroid Disease** (levothyroxine/liothyronine & interactions, β-blockers, thioamides MMI/PTU, iodides, radioactive iodine-131)

**Summative 2**

- **L11 Clinical Correlation of Pituitary Diseases** (prolactinoma, acromegaly, Cushing's disease, non-functioning adenoma, hypopituitarism & replacement, DI vs SIADH, approach & imaging) — 13 memorization, 26 clinical, 30 MCQ, 15 exam-style + slides + 13-page Siewing notes
- **L12 Histology & Pathology of the Endocrine System II** (islets in T1DM/T2DM, islet hyperplasia; PanNEN grading, PanNET, insulinoma, gastrinoma/ZES, small & large cell NEC; adrenocortical hyperplasia, adenoma, carcinoma, Waterhouse-Friderichsen, pheochromocytoma; MEN-1/2A/2B/4) — 16 memorization, 26 clinical, 30 MCQ, 15 exam-style + slides + 11-page disease-table notes
- **L13 Hypothalamic & Pituitary Hormones and Drugs** (somatropin, mecasermin, octreotide/lanreotide, pegvisomant, FSH/LH analogs & hCG, GnRH agonists vs antagonists, dopamine agonists, oxytocin & atosiban, desmopressin/vasopressin, conivaptan/tolvaptan) — 12 memorization, 26 clinical, 30 MCQ, 15 exam-style + slides + 1-page drug summary table in Notes
- **L14 Clinical Correlation of Diabetes Treatment & Diabetes-related Complications** (insulin/glucagon physiology, T1/T2/LADA/KPD/GDM/type 3c, diagnosis & HbA1c pitfalls, screening, glycemic & CGM targets, Thai CPG T2DM algorithm & drug choice by comorbidity, basal insulin start, DKA vs HHS & management, hypoglycemia, retinopathy/DKD/neuropathy/macrovascular/diabetic foot, screening timing, remission) — 13 memorization, 27 clinical, 30 MCQ, 15 exam-style + 81 slides + 20-page Siewing notes
- **L15 Pharmacological Treatment of Diabetes Mellitus** (insulin types & ADRs, metformin, sulfonylureas, meglitinides, GLP-1 RAs, DPP-4 inhibitors, TZDs, α-glucosidase inhibitors, SGLT2 inhibitors) — 11 memorization, 26 clinical, 30 MCQ, 15 exam-style + slides + 1-page drug summary table in Notes
- **L16 Clinical Correlation in Dyslipidemia** (lipoproteins & apolipoproteins, LDL-C/non-HDL-C/ApoB, Lp(a), Fredrickson & standing tube, exogenous/endogenous/HDL pathways, PCSK9, FH & diagnostic criteria, secondary causes & drugs, screening, LDL-C goals, statins → ezetimibe → bempedoic acid → PCSK9i, hypertriglyceridemia & fibrates) — 18 memorization, 30 clinical, 30 MCQ + the 10-question lecture quiz (`decks/mcq/l16_dyslipidemia_lecture_quiz.csv`)
- **L17 Pharmacological Treatment of Dyslipidemia** (statins, bile acid sequestrants, ezetimibe, fibrates, niacin, PCSK9 inhibitors, omega-3, MTP inhibitor lomitapide, ACL inhibitor bempedoic acid) — 10 memorization, 25 clinical, 30 MCQ, 15 exam-style + slides + 1-page drug summary table in Notes
- **L18 Obesity and Metabolic Syndrome** (hypothalamic appetite control & MC4R, adipose dysfunction, 4-step obesity assessment, weight-promoting drugs, preclinical vs clinical obesity, anti-obesity drugs by comorbidity, bariatric surgery, insulin resistance, MetS criteria, managing BP/lipids/glucose) — 12 memorization, 30 clinical, 30 MCQ, 15 exam-style + slides + 21-page Siewing notes
- **L19 Clinical Correlation of Adrenal Diseases** (zones & RAAS/HPA, CAH 21/11β/17α, primary aldosteronism: who to screen, HTN + hypo-K renin/aldo patterns, AME/licorice/Liddle, ARR & interfering drugs, suppression tests, CT → AVS, surgery vs MRA; Cushing: causes, specific signs, 1-mg DST/UFC/LNSC & pitfalls, ACTH-based localization, BIPSS, MACS, treatment; pheochromocytoma/paraganglioma: metanephrines, interfering drugs, CT/MRI/MIBG, MEN2/VHL/NF1/SDH, α-before-β; adrenal insufficiency: primary vs secondary vs tertiary, causes, 8 AM cortisol, ACTH stim & ITT, ACTH/CBG/biotin pitfalls, replacement & crisis) — 16 memorization, 35 clinical, 30 MCQ, 15 exam-style + 102 slides + 26-page Siewing notes
- **L20 Endocrine Disorders in Pediatrics** (fetal/neonatal thyroid, congenital hypothyroidism: transient vs dysgenesis vs dyshormonogenesis, newborn TSH screening & levothyroxine, Hashimoto, iodine deficiency & endemic cretinism, thyroglossal duct cyst; type 1 DM: diagnosis, autoantibodies, DKA, insulin regimens, hypoglycemia, complication screening) — 14 memorization, 29 clinical, 30 MCQ, 15 exam-style + slides + 18-page Siewing notes
- **L21 Endocrine Radiology** (L21.1 thyroid: US echogenicity, nodule approach, ATA patterns, ACR TI-RADS, Tc-99m vs I-131, scan patterns of Graves/TMNG/toxic adenoma/cold nodule/thyroiditis/lingual thyroid, I-131 total body scan; L21.2 adrenal & pancreas: HU, CT adrenal protocol, <10 HU & washout 60/40, chemical-shift MRI, cyst, metastasis & FDG-PET, pheochromocytoma rule of 10s/CT/MRI/MIBG, pancreatic NETs; L21.3 pituitary: sella anatomy, anterior vs posterior lobe & bright spot, 6-8-10-12, dynamic MRI, Rathke cleft cyst, adenoma types, micro vs macro, macroadenoma vs meningioma, cavernous invasion, apoplexy/Sheehan, acromegaly X-ray) — 22 memorization, 30 clinical, 30 MCQ, 15 exam-style + 127 slides (3 decks: l21_1/l21_2/l21_3) + 18-page Siewing notes
- **Lab SUM2 Endocrine Labs 6–10** (Lab 6 specimen submission: request form, formalin fixation, frozen section, cytology PAP vs Giemsa, autopsy, special stains, IHC & CK7/CK20, ancillary tests; Lab 7 thyroid: Hashimoto, Graves, subacute thyroiditis, nodular goiter, papillary carcinoma; Lab 8 parathyroid hyperplasia vs adenoma, PitNET, apoplexy, craniopharyngioma; Lab 9 T1/T2DM islets, insulinoma, PanNET grading, large & small cell NEC; Lab 10 Waterhouse-Friderichsen, adrenocortical adenoma & carcinoma, pheochromocytoma) — 16 memorization, 28 clinical, 30 MCQ, 15 exam-style + 176 slides + 39-page notes (Siewing notes + disease tables). Many lab cards show the histology picture with the question (`show` column = `front`).

## 🗂️ Summative 1 / Summative 2

The flashcard, Lectures and Notes pages have a **Summative 1 | Summative 2** switch at the top; each shows only that exam's lectures and cards.
Which lecture belongs to which exam is set in **`summatives.json`**. A lecture that isn't listed there goes into the last group,
so a new lecture shows up under the newest Summative automatically; to start Summative 3, add a new entry at the end.

Each lecture has up to three sections:

| Section | Folder | Style | L1 cards | L2 cards | L3 cards | L4 cards | L5.1 cards | L5.2 cards | L6 cards | L7 cards | L8 cards | L9 cards | L10 cards |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 🔑 **Memorization** | `decks/memorize/` | Keyword → answer ("if you see ↑TSH + ↑T4 → think TSH adenoma") | 151 | 80 | 173 | 131 | 16 | 9 | 72 | 32 | 33 | 26 | 15 |
| 🩺 **Clinically applied** | `decks/clinical/` | USMLE-style vignette + question → answer + reasoning | 41 | 40 | 52 | 51 | 17 | 14 | 44 | 41 | 39 | 37 | 29 |
| ✅ **MCQ** | `decks/mcq/` | Clinical multiple choice (A–E): tap an answer, see right/wrong + explanation | 30 | 30 | 30 | 30 + 50 | 30 | 30 | 30 | 30 | 30 | 30 | 30 |

L4 also has a second MCQ deck, `decks/mcq/l4_endocrine_50_clinical.csv`: the full 50-question clinical exam (Q1–15 pituitary, Q16–35 thyroid/Ca²⁺, Q36–50 pancreas), numbered as in the PDF.

The app shows each section as a tab.

You write cards in simple **CSV files** (editable in Excel, Google Sheets, Numbers or any text editor). One Python script turns them into:

- **`dist/index.html`** — the Home page; **`dist/endocrine/index.html`** — a study app that runs in any browser (phone or computer): flip cards, shuffle, filter by lecture, deck or tag, mark *Know it / Again*. Progress is saved in your browser.
- **`dist/anki/<deck>.txt`** — files ready to import into **Anki**.

No packages to install, just Python 3.9 or newer.


## 📖 Lecture slides

The site also has a **Lectures** page (`lectures.html`, button at the top of the flashcard app):

- Pick a lecture (L1–L4, L5.1, L5.2, L6–L21.3) from the row of chips.
- Scroll through the slides, or switch to **▦ Grid** to skim thumbnails.
- Tap **🖨️ พิมพ์** to make an A4 PDF handout of the open lecture, then open it to print, share it or download it. The menu next to it sets how many per A4 sheet (1, 2, 4, 6 or 9; default 9 slides). The Notes page has the same button, counted in pages (1, 2, 4, 8, 12 or 18 per sheet; default 4; 1 is the biggest). Margins are 4 mm, about the narrowest home printers can print, and paper orientation is picked automatically so pictures come out as big as possible.
  The page builds the PDF itself with `vendor/pdf-lib.min.js`, because printing the web page let Safari shrink the pictures until the text was blurry.
- `"pdf": true` in `lectures.json` / `notes.json` means `<id>/print.pdf` holds the original pages (same numbering as the pictures). The print button then uses real text and fonts instead of pictures. `tools/add_lecture.py` and `tools/add_notes.py` make it for new uploads; Endocrine and Finance print the 1400–2200 px pictures until their PDFs are uploaded again.
- **1 หน้า / 4 ใน 1 / 9 ใน 1** shows 1, 4 or 9 slides per sheet on screen. A lecture whose PDF pages already hold 9 slides has
  `"nup": 9` in `lectures.json`: these buttons and the print menu are hidden for it, and it prints one page per sheet.
- **Search** finds a word on any slide of any lecture; tap a result to open that slide.
- Tap a slide for full screen: swipe or ←/→ to move, **Zoom** (or double-tap) to enlarge, Esc to close.
- Every card shows **📖 ดูสไลด์ … ในเลคเชอร์**. It opens the slide the card is about **on top of the card** (← → for neighbouring slides);
  **← กลับไปที่ flashcard** closes it and the card is still there, answered, so you just press Next.
- **📚 เลคเชอร์** (above the section tabs) is chosen once per subject and stays when you switch between Memorization, Clinical, MCQ, …;
  the Lectures and Notes pages open the same lecture, and choosing one there changes it on the flashcard page too. Mock exams mix
  lectures, so they are always shown whole. The deck menu appears only when a lecture has several decks (or for the mock exams).
- The flashcard page remembers your section, lecture, deck, filters and card, so reloading or coming back from the Lectures page resumes where you were.
- Which slide: a card with a slide picture links to that slide;
  for the others, `build` finds the slide whose text best matches the card's question and answer (works for decks named `l<N>_…`).
  If a card points to the wrong slide, add a `slide` column to its CSV and type the right slide number there (it overrides the match).
- The page remembers the lecture and slide you were on. Links like `lectures.html#l6/26` open a slide directly.

Slides live in `lectures/<id>/slide_001.jpg …` (rendered from the lecture PDF, numbered as in the PDF), and
`lectures/lectures.json` lists each lecture's code, title, lecturer, slide count and the text of every slide (used for search).


## 🎓 Exam-style MCQ

A separate section (`decks/exam/`) with **15 new practice questions per lecture**, written to match how each lecturer
asks questions in past Formative/Summative papers: short "Which…/except" recall (L1–L3), physiology-mechanism stems
(L4), applied POCT scenarios (L5.1, L5.2), clinical vignette → histology/diagnosis (L6), "Which nutrient deficiency…"
cases (L7), cases with lab values + reference ranges (L8, L9), and drug-choice / adverse-effect questions (L10).
L4 has 30 (15 + 15 more covering hormone clearance, posterior pituitary, thyroid C cells & deiodinases, PTH clearance, CKD, and islet hormones).

## 📝 Mock exam (Summative 2)

A separate tab with **two 100-question practice papers** for Summative 2 (L11–L21): set 1 `decks/mock/sum2_mock_exam.csv`, set 2 `decks/mock/sum2_mock_exam_2.csv` (all new questions, same blueprint). Pick a set from the deck menu.
Questions per lecture follow the proportions of the past BM31 Summative 2 paper:
L11 8 · L12 5 · L13 5 · L14 11 · L15 11 · L16 12 · L17 11 · L18 9 · L19 15 · L20 5 · L21 8 (thyroid 3, adrenal/pancreas 3, pituitary 2).
Each question is written in that lecturer's past-exam style (e.g. lab-value vignettes for pituitary/adrenal, drug name/ADR one-liners for pharmacology,
Thai-CPG-based management, obesity staging and criteria counting, short histology recall, and image questions for radiology).
Answers are spread evenly over A–E. Every answer shows the lecture + lecturer and links to the slide and summary-notes page.
**🖨️ Print / PDF** (any MCQ tab) prints every question in the current filter — your answer marked ✓/✗ (or unanswered), the correct option, a reason for every wrong option (from the optional `why` column: one `A. reason` per line) and the full explanation — use "Save as PDF" in the print dialog.
Cards in a mixed-lecture deck point to their lecture with the `slide` column: `l14/28` (that slide) or `l14` (best-matching slide).

## 📝 Summary notes

The **Notes** page (`notes.html`, button at the top of the flashcard app) shows your summary notes for each lecture,
two pages side by side (landscape), exactly as designed (tables, colours, figures):

- Pick a lecture, scroll the pages or use **▦ Grid**, **search** words across all notes, tap a page for full screen + **Zoom**.
- Every card of a lecture that has notes shows **📝 อ่านในสรุป L4 หน้า N**: it opens the notes page that best matches the card,
  on top of the card, with **← กลับไปที่ flashcard** to continue where you were.

| Lecture | Notes |
| --- | --- |
| L1 Endocrine System | 34 pages |
| L4 Physiology & Functions of the Endocrine System | 52 pages (L4 + textbook) |
| L6 Histology & Pathology (disease tables) | 10 pages |
| L7 Protein-Energy Malnutrition & Vitamin/Mineral | 25 pages |
| L8 Calcium Disorders | 37 pages |
| L16 Clinical Correlation in Dyslipidemia | 22 pages |
| L10 Pharmacological Treatment of Thyroid Disease | 1 page (drug summary table) |
| L11 Clinical Correlation of Pituitary Diseases | 13 pages (Siewing notes) |
| L12 Pancreas & Adrenal Pathology (disease tables) | 11 pages |
| L13 Hypothalamic & Pituitary Hormones and Drugs | 1 page (drug summary table) |
| L14 Clinical Correlation of DM & Complications | 20 pages (Siewing notes) |
| L15 Pharmacological Treatment of Diabetes Mellitus | 2 pages (drug summary table + visual cheat sheet with mnemonics) |
| L17 Pharmacological Treatment of Dyslipidemia | 1 page (drug summary table) |
| L18 Obesity and Metabolic Syndrome | 21 pages (Siewing notes) |
| L19 Clinical Correlation of Adrenal Diseases | 26 pages (Siewing notes) |
| L20 Endocrine Disorders in Pediatrics | 18 pages (Siewing notes) |
| L21 Endocrine Radiology (thyroid, adrenal & pancreas, pituitary) | 18 pages (Siewing notes) |

Notes live in `notes/<id>/page_001.jpg …` with `notes/notes.json` (titles + page text for search). To add a lecture's notes:
`python tools/add_notes.py NOTES.pdf l9 L9 "Clinical Correlation of Thyroid Diseases" "Summary notes"` (2 pages per picture; add `--single` for one) then `python flashcards.py build`.

---

## Quick start

```bash
python flashcards.py build
```

Then open `dist/index.html` (Home) in your browser.

Use **Part** to jump to one topic of a lecture (e.g. *Blood supply*, *Pineal*) and **Question** to jump straight to any numbered question in that part. Every card shows its part and number (e.g. *Pineal · Q5*). A card's part is its first tag.

| Key | Action |
| --- | --- |
| Space / click | Flip card |
| ← → | Previous / next |
| 1 | Again (keep studying it) |
| 2 | Know it (removed from "not yet known") |

---

## Adding more flashcards later

Each deck is a CSV file inside a section folder:

```
decks/memorize/l1_endocrine_system.csv   keyword cards (L1)
decks/clinical/l1_endocrine_system.csv   vignette cards (L1)
decks/memorize/l2_pituitary_pineal.csv   keyword cards (L2)
decks/clinical/l2_pituitary_pineal.csv   vignette cards (L2)
decks/memorize/l3_endocrine_anatomy.csv  keyword cards (L3)
decks/clinical/l3_endocrine_anatomy.csv   vignette cards (L3)
decks/memorize/l4_endocrine.csv          keyword cards (L4)
decks/clinical/l4_endocrine.csv          vignette cards (L4)
decks/memorize/l5_1_poct.csv             keyword cards (L5.1)
decks/clinical/l5_1_poct.csv             vignette cards (L5.1)
decks/memorize/l5_2_poct_clinical.csv    keyword cards (L5.2)
decks/clinical/l5_2_poct_clinical.csv    vignette cards (L5.2)
decks/memorize/l6_endocrine_histology.csv keyword cards (L6)
decks/clinical/l6_endocrine_histology.csv vignette cards (L6)
decks/memorize/l7_malnutrition_vitamins.csv keyword cards (L7)
decks/clinical/l7_malnutrition_vitamins.csv vignette cards (L7)
decks/memorize/l8_calcium_disorders.csv  keyword cards (L8)
decks/clinical/l8_calcium_disorders.csv  vignette cards (L8)
decks/memorize/l9_thyroid_clinical.csv    keyword cards (L9)
decks/clinical/l9_thyroid_clinical.csv    vignette cards (L9)
decks/memorize/l10_thyroid_pharmacology.csv keyword cards (L10)
decks/clinical/l10_thyroid_pharmacology.csv vignette cards (L10)
```

### Option 1: edit the CSV (easiest for many cards)

Open the file in Excel or Google Sheets and add rows:

| front | back | tags | image |
| --- | --- | --- | --- |
| ↑ TSH + ↑ free T4 | **TSH-secreting pituitary adenoma** | thyroid high-yield | |
| A 52-year-old man is thyrotoxic with ↑ TSH… **Diagnosis?** | **TSH adenoma**<br>Feedback can't suppress TSH. | thyroid | |

- **Memorization**: put the keyword or trigger on the front and a short answer on the back.
- **Clinical**: put the vignette and a bolded question on the front, and the answer plus one or two lines of reasoning on the back.
- **MCQ** (`decks/mcq/`): put the vignette and question on the front, then one option per line at the end (`A. ...`, `B. ...`). Start the back with the correct option in bold, e.g. `**C. Pyramidal lobe**`, followed by the explanation. `validate` checks that the answer letter matches an option.
- `**bold**` and `*italic*` work, and a new line inside a cell becomes a line break.
- `tags` are optional and separated by spaces. You can filter by tag in the app.
- `image` is optional. Put the picture in `images/` and write `images/your_picture.png`, or paste an `https://` link to a freely licensed picture (e.g. Wikimedia Commons). Linked pictures load when you're online; credit the author in the back text.

Save as **CSV (UTF-8)**, then run `python flashcards.py build` again.

### Option 2: from the command line

```bash
python flashcards.py add memorize/l4_endocrine --front "Selectively inhibits FSH" --back "**Inhibin**" --tags "pituitary"
python flashcards.py add clinical/l4_endocrine        # prompts card by card; empty Front to stop
```

Cards whose question already exists are skipped automatically.

### Option 3: a new lecture

```bash
python flashcards.py new memorize/l5_adrenal
python flashcards.py new clinical/l5_adrenal
```

New decks show up in the app under their lecture (`l6_…` → L6). If you create a new folder (e.g. `decks/pharm/`), it becomes a new section tab.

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
2. In Anki: **File → Import** → choose `dist/anki/memorize__l4_endocrine.txt` and/or `dist/anki/clinical__l4_endocrine.txt`.
3. The file already sets the separator, HTML, tags and deck name (`memorize::l4_endocrine`, `clinical::l4_endocrine`), so just click **Import**.
4. For cards with images, copy the picture files into Anki's `collection.media` folder.

---

## Project layout

```
decks/memorize/        keyword → answer cards (one CSV per deck)
decks/clinical/        USMLE-style vignette cards
images/                optional pictures used by cards
flashcards.py          build / add / new / list / validate
template.html          design of the study app
lectures/              lecture slides (pictures) + lectures.json
lectures_template.html design of the Lectures and Notes pages
notes/                 summary notes (page pictures) + notes.json
tools/add_notes.py     turn a notes PDF into Notes pages
tests/                 automatic checks (python -m unittest discover -s tests)
.github/workflows/     GitHub Actions: validate, test, publish to Pages
dist/                  generated output (not committed)
```
