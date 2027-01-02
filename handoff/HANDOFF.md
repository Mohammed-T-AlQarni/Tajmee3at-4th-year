# Tajme3at: how to continue this work

For the next Claude: read this file, then `STATUS.txt` beside it. Together they say what is finished, what is left, and give ready prompts.

## STATE ON 24 DEC 2026: the explanation job is finished
All 7618 explanations are written and on the website, and the 15% check (section 3) is done. The claude.ai copy is up to date too. Left: answer keys that the owner must decide: `explain/doubts.json`, the most doubtful are in section 8. The steps below are kept for a future job of the same kind.

## START HERE: the whole job in 7 steps
The owner wants you to continue alone, publish by yourself, and stop when the usage limit is reached. Do not ask him to explain the project again.
1. Set up (section 0), then run `python3 /home/claude/work/explain/next.py`. It prints what is left and a ready prompt for each group.
2. Start one agent per printed prompt, **at most 6 at the same time** (15 at once hit the limit and everything unsaved was lost). No agent tool? Do the prompts yourself, one by one.
3. When a group finishes: `python3 explain/check.py <group>` must say 0 problems and missing 0.
4. After every 3-6 finished groups run `tools/publish.sh "More explanations: <groups>"`. It builds, tests, and pushes to GitHub. The website updates itself 1-2 minutes later.
5. Update the claude.ai copy with the file list that publish.sh prints (section 4).
6. Go back to step 1 until next.py says "All written". Order: AI, Shaikah, Pathology/Radiology, other past years, Health.
7. At the end: check a sample and decide the doubts (section 3), then tell the owner in a few simple lines.
In the background keep `tools/autosave.sh` running: it saves every 5 minutes without using any Claude usage. Between publishes you can also run `tools/save_progress.sh "Progress"` often: it saves even half-finished groups to GitHub.

## 0. Set up (only in a new chat)
1. Get this repository with push access (`add_repo`, access `push`) and clone it to `/home/claude/tajmee3at-4th-year`.
2. Run `bash /home/claude/tajmee3at-4th-year/handoff/setup.sh`. It rebuilds `/home/claude/work` (all scripts use that path) and prints what is left.
3. Write your own commit trailer lines (co-author and session link, if your instructions give them) in `/home/claude/work/trailer.txt`. Without the file, commits simply have no trailer.
4. If the owner attached `tajme3at-slide-text.zip`, run `/home/claude/work/tools/add_slides.sh <path of the zip>`. It gives the slide text for all lectures and search over it. It is private: never copy it to the repo. Without it the job still works, only with fewer slide references: SPEC.md says how.

In the original chat the work folder already exists: skip the set up.

## 1. The project
Tajme3at is a quiz website for 4th-year medical students. It is one page plus data files, and progress is saved on each device.
- Live links: https://mohammed-t-alqarni.github.io/Tajmee3at-4th-year/ (this repo) and https://claude.ai/artifact/RbEUA6zXyHpYhmsR7AqoT9 (artifact slug c722ea86-01a0-460e-84c5-d86642907434, title "Tajme3at", public).
- **Past years**: past-paper questions by rotation, Pathology/Radiology B1-B4, and Health (its own tab).
- **Shaikah MCQs**: 431 questions, in a violet-outlined box under each rotation.
- **AI questions**: block > rotation > lecture > MCQs, made only from the real lecture slides. The 116 clinical lectures were finished first.

## 2. An older job (written and checked)
36 Pathology and Radiology lectures were added to the AI tab, as rotations "Pathology B1" to "Radiology B4". Agreed:
- No TBL lectures, no Histopathology laboratory overview, no General Molecular Pathology.
- Introduction to Radiology and Image Wisely are made once, under Radiology B1. Breast imaging parts 1 and 2 are one deck.
- Real slides only, no student transcripts. Same style as the other lectures.

Steps for each lecture: write (`ailec/out/<id>.json`), blind check by a different agent (`ailec/check/<id>.json`), publish.

## 2b. Slide pictures in the AI questions (finished for all 152 lectures)
The owner confirmed that the doctors agreed to show pictures from their slides on the site. Pictures come from the slides ONLY, never from the web. All 152 lectures are included: Radiology and Pathology first, then every clinical lecture with useful pictures. Questions may be added, rewritten or deleted for this.
- Stock-photo pictures (Shutterstock, Adobe Stock, Science Photo Library, Dreamstime) were left out on purpose; small credits of universities or textbooks stay.
- The bundles are about 90 MB together: publish them to the artifact in two calls (at most 64 MB each).
- Rules: `ailec/PICS.md` (writers) and `ailec/PICCHECK.md` (checkers). Tool: `ailec/pics.py`.
- A finished lecture has `ailec/picdone/<id>.json`; a checked one has `ailec/piccheck/<id>.json`.
- `status.py` prints what is left and ready prompts for this job too.
- Pictures without a second check are NOT in this public repo. Get the slides (section 3), run `python3 ailec/pics.py list <src folder>`, then `python3 ailec/pics.py redo <id>`, which makes them again from `ailec/recipes/<id>.txt`.
- `tools/pub_checked.sh` keeps the last published version (`ailec/live/`) of every lecture that is changed but not checked, so publishing is always safe.
- Never change a question's number `n`: students' saved answers depend on it. `ailec/versions.json` keeps the published options: the builder gives a question a new revision (id ends in r2, r3) when its options change, so old saved answers disappear only there.

## 2c. Pictures in the past-year questions (finished)
Every picture in the original past-paper files was compared with the site. The missing ones, and the picture questions left out earlier, are added by `tools/patch_past_pics.py`. Run it again after any rebuild of `data/questions.js` or `data/pathrad_questions.js`.

## 2r. Pathology: questions of deleted lectures (31 Dec 2026)
The university deleted these pathology lectures: lung (Block 1), renal (Block 2), GIT (Block 3), breast (Block 4), all TBL, plus "Histopathology laboratory overview" and "General molecular pathology" in all blocks. The owner did NOT want the questions removed from the site: each pathology card on the home page has the button "Delete AI-flagged TBL questions (N)". It asks first, lists the lectures with counts, then hides them in that browser (`ROOT.noTbl`), and the same button brings them back. The locked page is not affected.
- 401 questions: B1 69, B2 116, B3 127, B4 89. Sorting: `study/tbl_sort.json` (A = flagged, B/C = doubtful, K = kept); after a change run `tools/build_tbl.py` and replace the `TBLQ` line in index.html.
- Not flagged: 9 bladder questions (the Male genital system lecture covers the bladder) and 11 doubtful ones.

## 2q. Mark as done on AI rotations (31 Dec 2026)
Same button, confirmation and "Undo done" as past years, on every AI rotation card and at the bottom of the AI rotation page (`doneBtn`). Saved as `S.done['ai:'+rotation]`, separate from the past-years mark. A done rotation counts as finished and stays out of the correct percentage (`tallyD`). Reset removes the mark. Not shown on the locked page.

## 2p. High-Yield study material (31 Dec 2026)
The owner asked for one short sheet per rotation, **Blocks 1 & 2 only**, to read before solving: what past papers and Shaikah repeat, with short reasons, tables, traps and memory tricks, never bare bullets. When a paper asks about one class of a classification, the sheet gives ALL its classes and a star marks the ones asked. It is an option at the top of AI questions (`#ai-study`, `#ai-study-<slug>`, `renderStudy`), in the AI colours; not in the locked page.
- Text: `study/md/*.md` (format explained at the top of `tools/build_study.py`), built into `data/study.js` by `publish.sh`. `study/src.py` lists what is asked, repeated ones first.
- 1 Jan 2027: the owner found most sheets too short but fine, and asked for longer explanations in **Pathology B2, Dermatology and Rheumatology** only. On 2 Jan 2027 he said yes to the same for **Cardiology and Pulmonology**. Each topic there starts with "Understand it" (`~ ` lines: why each key point is true); the old key points stay unchanged under it. A switch "Short version / Full version" at the top hides or shows the explanations (the owner asked for it on 2 Jan 2027; remembered on the device under `tajme3at-short`, apart from the progress). Topics of deleted lectures carry a small note (`%` line).
- **Quick check** (1 Jan 2027, asked by the owner): a short, easy quiz at the end of every sheet (`quickCheck`), one line per question, only key points already in that sheet, answer and explanation at once, score at the end, "Try again". After a wrong answer the owner wants **Not yet / Understood** as in Review mistakes: Not yet brings the question back after 3 others until Understood; the score counts first tries only. Nothing is saved and it never touches the mistakes list. Text: `study/quiz/<slug>.txt` (396 questions). No questions on deleted lectures (lung, renal, laboratory, molecular).
- A box "Exam answer" is used where two papers, or a paper and practice, disagree. Example: postpartum PE with a normal X-ray has the key CTPA in Radiology B1 (pr-rad1-p003-q1, p014-q42) and V/Q in Radiology B2 (pr-rad2-p040-q28). Not changed; the owner can decide.

## 2g. Reference file for Health: "All Health Lectures by Malak" (26 Dec 2026)
The owner's reference answer key for Occupational Medicine and Medical Ethics (PDF, 84 pages; not in this repo). All 425 Health questions were compared: the same answer except 8. The note is the field `mk` of a question (`MK` in `tools/patch_texts.py`), shown as "All Health Lectures by Malak says" with why, page and our previous answer.
- Answer changed to the file's: h-eth-p14-39, p17-49, p18-50, p26-77, p28-1, h-occ-p35-29.
- Note only, because the file's answer is not among the choices: h-eth-p50a-10, h-eth-p44-3.
For new differences: add to `MK`, run `tools/patch_texts.py`, correct the block in `explain/out/`, publish.

## 2m. AI look (30 Dec 2026, chosen by the owner after many examples)
AI pages only: blackish background (#0c0c0d, neutral, not green or navy), deep green instead of gold, red "Tajme3at AI" title with a soft red glow. EVERY box fades from its colour on the left into the dark on the right, outline too: no flat filled boxes. The CSS is the last block in `<style>`. A PICKED answer before checking stays dark with only a green outline and a green letter (no fill): the fill comes only after checking, green for correct and red for wrong. While reviewing AI mistakes the same block is dark red. He refused: neon signs, bright gradients, a green background. 
## 2n. Home, past papers and Shaikah look (31 Dec 2026, chosen by the owner)
Same colours as before but deeper, on a blackish background (#0b0b0d): wine pink #ac2658 (picked answer in past papers, chosen block), amethyst violet #5e3cb2 (Shaikah, More explanation button), dark teal (Start past years, Check answer), green for the AI button because the AI pages are green, gold only for Health. EVERY box fades to the dark on the right; no flat filled boxes. A picked answer before checking has only an outline (pink in past papers, violet in Shaikah). All mistakes pages and the locked page: the same in dark red. The CSS is the last block in `<style>` (`body:not(.ai):not(.red)`, `body.sh`, `body.red.red.red:not(.ai)`).
EVERY page: the opened explanation (`#morebox`) is plain text in a neutral grey faded box, never a coloured one (the owner asked: easier to read). It stays closed until pressed. The red or green of the answer box fades out near its top.

## 2l. Header (30 Dec 2026)
The "What's new" message is gone at the owner's request: the home page has a short overview "What is Tajme3at?" (`#about`), in English letters only (do not write the name in Arabic). The top bar of the AI pages is not sticky: it scrolls away with the page.

## 2k. Reset all (30 Dec 2026)
Button at the bottom of the home page (`askResetAll`): all normal progress to 0 in every part, after THREE warnings (owner's request; the buttons change sides in the second). Never touches the locked page (`ROOT.ever`, `ROOT.sec`) and is not shown there.

## 2j. AI page colours (30 Dec 2026)
The AI blue was made a darker navy at the owner's request (then darker again the same day: background #02040A, cards #0A0F1D, choices #131A2E). The gold stays as it was.

## 2i. Locked page "All my mistakes" (30 Dec 2026)
Dark red button at the top right (lock icon only, no text, as the owner asked), opens with a password (asked once per browser, saved as `xo`). **Never write the password in this public repo or in the page**: the page holds only two hashes (`LOCK`); the owner knows it. In the original workspace it is in `private/lock.txt` (tests use it; without the file they open the page through storage). It is a simple lock, not real security.
- `ROOT.ever[id]={n,t,g}`: every question ever answered wrong or added with R, for good. Not Understood, not a right answer, not Reset removes it. `g` = guess from older progress (answered more than once), shown as "Maybe wrong before".
- Addresses `#x`, `#x-r-..`, `#x-review`, `#x-ai..`: the same pages with `SEC=true`. `useScope()` narrows Q, SHQ, AQ and LECS to `ever` and switches `S` to `ROOT.sec`, a separate progress. Links in page code must use `${X}`.
- Colours: `body.red` (locked page and every review of mistakes) = same dark theme with faded dark red.

## 2h. Shuffled choices when reviewing mistakes (30 Dec 2026)
In Review mistakes and in the "My mistakes" filter (`freshMode()`), `cur()` returns a shuffled copy (`shuffled(q)`, `q.p[j]` = original index). "All of the above" stays last. The saved answer always uses the ORIGINAL letter. Normal solving is not shuffled.

## 2f. "Add to Review mistakes" (24 Dec 2026)
After answering, a small red pill in the result box, or the key R, puts the question in Review mistakes and counts it as wrong (`toggleAgain`); again = undo. In Review mistakes itself R means Not yet.

## 2e. Reset buttons (24 Dec 2026)
Small faded red button (circular arrow), top right of each rotation card, Shaikah box, AI rotation, AI lecture and inside an open rotation. It asks first (`askReset`), then `doReset` deletes the answers, mistakes, saved position and done mark of only that part. Keys: `p:` past, `s:` Shaikah, `a:` AI rotation, `l:` AI lecture.

## 2d. Thorough explanations ("More explanation" arrow): FINISHED on 24 Dec 2026
The owner's words: the AI questions are for learning, so he needs better, thorough explanations, with the normal value beside each lab number, and an obvious arrow button that opens them. He wants this for ALL questions: past years, Shaikah, AI, Health. Slides are the main reference.
- **On the site already:** the table "Normal values" (all questions with lab numbers) and the violet "More explanation" button. The button appears only when a question has an explanation, so publishing half-finished work is safe.
- **Writing rules and file format:** `explain/SPEC.md`. Input `explain/in/<group>.txt`, output `explain/out/<group>.txt`. A group is about 90 questions and costs about 230,000 tokens.
- **Groups:** `ai01-33` AI, `sh01-05` Shaikah, `pr01-17` Pathology and Radiology, `pa01-24` other past years, `he01-05` Health. Identical questions share one explanation (`same.json`).
- **Unfinished files are continued, never restarted.** Only complete, valid blocks go on the site.
- `explain/nv.py` finds lab values and gives normal ranges. `V` lines add a missing value and `X` lines remove a wrong one.
- **Never run `explain/prep.py` again:** it would delete and renumber the groups.
- If lecture questions change later, only explanations whose question text still matches are shown.

## 3. Check before the end
1. Start one new agent for about 15% of the explanations of each kind (random). It looks for medical errors, wrong normal ranges, a contradiction with the marked answer, and unclear English, and fixes the blocks in `explain/out/`.
   Done on 24 Dec 2026 for all groups (1138 questions, `explain/sample.py` and `explain/REVIEW.md`). To check more, change the seed in sample.py.
   Old short texts that were wrong are corrected by `tools/patch_texts.py` (add new ones there; run it again after any rebuild of the question data).
2. Read `explain/doubts.json` (made by the build): questions where a writer doubts the marked answer. Keep the slide's or exam's answer as the key. If it is really wrong or outdated, add a short "current guidelines" line in N. Change a key only when it is clearly wrong, and tell the owner which ones.
3. Section 6 lists the older tools for the lecture questions and pictures (`ailec/status.py`); that job is finished.

**Slides are not in this repo** because it is public. With the owner's Google Drive connector they can be found in the "MED224 4th Year Guide" sheet: put `"files":[{"id":"<drive file id>"}]` in the lecture's record in `/home/claude/work/ailec/lectures.json` and run `python3 ailec/fetch.py <id>`. Never copy those ids into the repo.

## 4. Publish
**Website (GitHub):** `tools/publish.sh "message"`. Tests must pass, otherwise nothing is pushed. This works from any account that can push to the repo.

**Copy on claude.ai:** only a chat in the owner's own Claude account can update it (slug c722ea86-01a0-460e-84c5-d86642907434).
1. `get_artifact` gives the live version.
2. `publish_files` with that `base_version`, `shared_live` "public", `artifact_title` "Tajme3at", and the file list printed by `python3 tools/artifact_files.py`.
3. Run `python3 tools/artifact_files.py done`, then `tools/save_progress.sh "claude.ai copy updated"`.
If you are in another account, skip it: the list keeps growing correctly and the owner's next chat can publish it in one step. If the tool is not there, say so in the report.

If AI lecture questions or pictures changed (not needed for the current job): first `tools/pub_checked.sh`, and for the claude.ai copy also `python3 tools/build_packs.py` and the bundles in `out/packs_changed.json` (at most 64 MB per call).

## 5. Rules agreed for this project
- No personal names of the owner in the work.
- When the usage limit is reached, save, stop and wait. Never continue on paid extra usage.
- Never publish unchecked answers. Keep the slide's or exam's answer as the key and add a "Current guidelines" note when practice differs.
- Wrong options must be believable and all options the same length, so the right answer does not stand out. Explain from the lecture, with slide numbers.
- Design: dark, calm, soft fades. No bright or flat solid colours. Past years = dark cyan, Shaikah = violet outline, AI = blackish with deep green and a red title, Review mistakes = dark red. Answer choices keep the normal dark card colour (the owner refused coloured choices); only their OUTLINE when hovered or chosen is soft pink in past years and Shaikah, soft green in AI. Section 2n has the newest colours. The "More explanation" button is fading violet in past years and Shaikah, fading deep green in AI, fading dark red when reviewing mistakes. A chosen option has ONE outline, in the colour of its choices.
- "NEW" labels go on cards only, never inside questions.
- Write in short, simple English.

## 6. Files in this folder
- `ailec/SPEC.md` writing rules, `ailec/CHECK.md` checking rules, `validate.py` automatic rules, `blind.py` shows questions without the key.
- `ailec/lectures.json` lecture list, `ailec/past/` past questions per rotation.
- `ailec/out/` the lecture questions (some may be unchecked drafts, see STATUS.txt), `ailec/check/` the check reports.
- `sheikha/items/` the Shaikah questions. Rebuilding them needs the text of her file (`sheikha/all.txt`), which is not in this public repo; the built data is already in the site. `tools/` builders, tests, deploy.
- The website itself is the rest of the repo.

## 7. Ideas not started
- More or harder questions for any lecture.
- Cataract radiation dose: Radiology B4 past questions use 0.5 Gy (ICRP), B2 and B3 use 5 Gy. Change if the lecture says otherwise.

## 8. Answer keys for the owner to decide (nothing changed yet)
Changed already, shown on the site as "Answer key revised": h-occ-p68-60 (first aid = section 4), h-occ-p30-15 (Taser = high voltage, low current). The word EXCEPT was added to h-eth-p30-1, p30-3, p30-4. All in `tools/patch_texts.py`.
- Opposite answers for the same case: h-eth-p06-13 / p22-64 (HIV and the husband), b4-p011d / g3-p065a (potassium in DKA).
- Another answer fits better: h-eth-p43b-11.
- Outdated: h-occ-p63-44 (maternity leave is 12 weeks since February 2025), pr-rad2-p007-q15 (cataract threshold 0.5 Gy), g4-p073a and b12-p252d-40 (apixaban approved for children in 2025).
- Stem problem: g3-p030a (TSH should be low), h-eth-p44-3 (age 17 or 19), h-eth-p28-2, h-occ-p18-12 (70 days, not 90).
