# Tajme3at: how to continue this work

For the next Claude: read this file, then `STATUS.txt` beside it. Together they say what is finished, what is left, and give ready prompts.

## 0. Set up (only in a new chat)
1. Get this repository with push access (`add_repo`, access `push`) and clone it to `/home/claude/tajmee3at-4th-year`.
2. Run `bash /home/claude/tajmee3at-4th-year/handoff/setup.sh`. It rebuilds the work folder in `/home/claude/work` (all scripts use that path).
3. Run `python3 /home/claude/work/ailec/status.py`. It shows what is left now and prints a ready prompt for each agent.

In the original chat the work folder already exists: start at step 3.

## 1. The project
Tajme3at is a quiz website for 4th-year medical students. It is one page plus data files, and progress is saved on each device.
- Live links: https://mohammed-t-alqarni.github.io/Tajmee3at-4th-year/ (this repo) and https://claude.ai/artifact/RbEUA6zXyHpYhmsR7AqoT9 (artifact slug c722ea86-01a0-460e-84c5-d86642907434, title "Tajme3at", public).
- **Past years**: past-paper questions by rotation, Pathology/Radiology B1-B4, and Health (its own tab).
- **Shaikah MCQs**: 431 questions, in a violet-outlined box under each rotation.
- **AI questions**: block > rotation > lecture > MCQs, made only from the real lecture slides. The 116 clinical lectures were finished first.

## 2. The last job (written and checked)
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

## 2d. The current job: thorough explanations ("More explanation" arrow)
Every question gets a thorough explanation that opens with a blue arrow button after answering, and a table with the normal values of its lab numbers.
- Rules: `explain/SPEC.md`. Input `explain/in/<batch>.txt` (made by `explain/prep.py`; it needs the slide texts and is not in this public repo), output `explain/out/<batch>.txt`. Batches: `ai..` AI questions, `sh..` Shaikah, `pa..` past years, `pr..` Pathology and Radiology.
- What is left: `python3 explain/check.py` (or `explain/STATUS.txt`). One agent per batch, prompt: "Read /home/claude/work/explain/SPEC.md in full and follow it exactly. Your batch: <batch>." Unfinished files are continued, not restarted.
- Normal values come from `explain/nv.py`. Build with `python3 tools/build_explain.py` (makes `data/normals.js` and `data/more-*.js`), test, deploy, and publish those files to the artifact.
- `explain/doubts.json` lists questions where a writer doubts the answer: decide on them before the end.

## 3. How to continue
1. Run `status.py` (see above).
2. Start one agent for each printed WRITER prompt. Each lecture is saved when finished, so a stop loses little.
3. Run `status.py` again and start one agent for each CHECKER prompt. The checker must not be the agent that wrote the lecture.
4. When `status.py` says everything is done, publish.

If there is no tool for agents, do the prompts yourself, one by one.

**Slides are not in this repo** because it is public. If a lecture needs them, find it in the "MED224 4th Year Guide" sheet through the Google Drive connector and put `"files":[{"id":"<drive file id>"}]` in its record in `/home/claude/work/ailec/lectures.json`. Then run `python3 ailec/fetch.py <id>`. Never copy those ids into the repo.

## 4. Publish
1. `cd /home/claude/work/tools && ./pub_checked.sh` builds `data/lecture_questions.js` from checked lectures only. The others show "Coming soon".
2. `python3 test_site.py` must end with all tests passed (needs Playwright and Chrome).
3. `./deploy.sh "message"` pushes the site and this handoff folder to GitHub. In a new chat, change the Claude-Session line in it first.
4. Update the artifact: `get_artifact` for the live version, then `publish_files` with that base_version, shared_live "public", artifact_title "Tajme3at", files `index.html`, `data/lecture_questions.js` from `/home/claude/work/out/site/`, and the picture bundles: run `python3 tools/build_packs.py`, then add the files it lists in `out/packs_changed.json` (the artifact uses bundles `data/pics-<rotation>.js`, GitHub uses single pictures).
5. Open the live site to confirm, then report in a few simple lines.

To save progress without publishing questions, run `./save_progress.sh "message"`.

## 5. Rules agreed for this project
- No personal names of the owner in the work.
- When the usage limit is reached, save, stop and wait.
- Never publish unchecked answers. Keep the slide's or exam's answer as the key and add a "Current guidelines" note when practice differs.
- Wrong options must be believable and all options the same length, so the right answer does not stand out. Explain from the lecture, with slide numbers.
- Design: dark, calm, soft fades. No bright or flat solid colours. Past years = dark cyan, Shaikah = violet outline, AI = dark gold, Review mistakes = dark red. A chosen option has ONE outline, in its section's colour.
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
