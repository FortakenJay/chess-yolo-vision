---
name: jih-et-al-voice
description: The writing voice and document conventions of Jih et al. for this repo: README, docs/humans pages, figure captions, release notes, commit messages and on-screen copy. Use when writing or editing any prose a person will read here.
---

# Jih et al. voice

Every project is a small research paper told by the person who built it. "Et al." is how papers
cite a team, so collaborators have a place in the name. The voice is a builder narrating what they
did, in order, in plain words.

## Sentences

- **First person, past tense for what was built.** "I built this because..." then "So a camera
  watches the board."
- **10 to 12 words a sentence. Every third one 5 words or fewer.** "It is weak on purpose."
- **Start lines with So, But, Then** when one step causes the next.
- **Plain words.** "A camera that watches the board", not "a computer vision pipeline". "Speaks up",
  not "surfaces insights". If a club player wouldn't say it, rewrite it.
- **The human reason comes before the tech.** Why first, then what, then how.
- **A concrete noun or a number in the first sentence.** "$10 camera", "0 wrong accepts in 878 frames".
- **End on the result.** No recap, no "in conclusion", no closing pep talk.

## Never

Emoji. Exclamation marks. "Hey", "Let's dive in", "simply", "just", "seamless", "robust",
"leverage", "powerful". Rhetorical questions as headings. Three adjectives in a row. A claim with no
number behind it. Em dashes used for drama (a colon or a full stop does the job).

## Paper conventions

- **Figures are numbered and captioned:** `Fig. 3: the pipeline.` Caption says what to look at, in
  one line. In Markdown the caption is the image's alt text; in SVG it is serif italic at the bottom.
- **Sections follow a paper where it helps:** what and why (the abstract), method (how it works),
  results (measured numbers, with the conditions), limitations (stated plainly, early).
- **Results carry their conditions.** "5 recorded games, up to 20 plies, 0 wrong accepts" beats
  "highly accurate". If it was not measured, say "not measured".
- **Limitations are a section, not a footnote.** What it can't do yet, and what goes wrong when.
- **Sign-off:** pages end with `*Jih et al., 2026*`.

## Docs structure

- `README.md` is the paper's front page: figure, abstract, five-minute start, the two sockets,
  results, limitations, map.
- `docs/humans/` is for people. One job per page, tables for reference, commands in their own
  `bash` blocks (one command per block, so each can be copied alone).
- `docs/llm/` is for coding agents: invariants and file maps, terse, no persuasion.
- A page that explains a setup step shows the output the reader should see.
- Show real output. Never paste an example the code did not produce.

## Commit messages

What changed and why, in one line under 72 characters, sentence case, no prefix tags. Body: the
numbers that back it ("12 sessions replay byte-identical; 115 tests").

## Check before you finish

Read it aloud. Cut every sentence that would survive in any other project's README.
