# DevOps Learning Hub

A self-contained, static DevOps learning platform. Pure HTML / CSS / JavaScript
on the frontend, Python scripts for automation — no frameworks, no build step,
no server required. Content lives in plain `.txt` files, so adding a new topic
is just: create some files, run one script, refresh the browser.

## Quick start

1. Unzip the project.
2. Open `index.html` directly in a browser (double-click it, or drag it into
   a browser tab). That's it — no `npm install`, no local server.
3. To add or edit content, see **Adding content** below, then run
   `python python_scripts/update_js.py` and refresh.

> Fonts (Space Grotesk / Inter / JetBrains Mono) load from Google Fonts over
> the network. If you're offline, the site still works — it just falls back
> to your system font.

## How it fits together

```
index.html          Loads js/data.js, then js/script.js. That's the whole app shell.
css/style.css        All styling — dark theme, cards, practice UI, lightbox, etc.
js/data.js            AUTO-GENERATED — don't hand-edit. Produced by update_js.py.
js/script.js          All app logic: routing, rendering, practice modes, localStorage state.
python_scripts/
  create_topic.py      Scaffolds a new topics/<Name>/ folder with all subfolders + starter files.
  update_js.py          Scans topics/ and regenerates js/data.js.
topics/<TopicName>/    One folder per topic. See structure below.
assets/logo.png        Favicon / logo placeholder.
```

The site is a single-page app: `js/script.js` reads the hash portion of the
URL (e.g. `#/topic/docker/questions/basics/3`) to decide what to render into
`<div id="app">`. Nothing is server-rendered; everything comes from
`js/data.js`, a plain JS array built by `update_js.py` from the `topics/`
folder.

## Adding a new topic

```bash
python python_scripts/create_topic.py Kubernetes
```

This creates `topics/Kubernetes/` with all the subfolders below, pre-filled
with small example files so you can see the expected format. Fill them in,
then:

```bash
python python_scripts/update_js.py
```

...and refresh `index.html`. The new topic appears on the dashboard
automatically — nothing in `js/` or `index.html` needs to be touched by hand.

Re-running `update_js.py` is always safe and is how you push *any* content
change (edited notes, a new question file, a new image) live. Nothing updates
until you run it.

## Topic folder structure

```
topics/<TopicName>/
├── notes/
│   ├── introduction.txt
│   └── commands_cheatsheet.txt
├── question/
│   ├── basics.txt
│   └── advanced.txt
├── scenario/
│   ├── spring_boot_app.txt
│   └── nodejs_app.txt
├── definition/
│   ├── core_concepts.txt
│   └── storage_and_distribution.txt
├── theoretical_question/
│   ├── architecture_concepts.txt
│   └── security_and_storage.txt
├── images/
│   ├── abc.png
│   └── asa.gif
├── pdfs/
│   ├── docker_cheatsheet.pdf
│   └── interview_prep_guide.pdf
└── links/
    └── links.txt
```

**Every one of the five text-content folders supports multiple files** —
notes, questions, scenarios, definitions, and theoretical questions all work
the same way: each `.txt` file inside the folder becomes its own named
block/card on the site, titled after the filename (underscores/hyphens
become spaces, title-cased — `spring_boot_app.txt` → "Spring Boot App").
Clicking a card drops you into that specific file's content — its own notes
page, or its own practice session with its own independent progress.

This is meant to solve "one topic doesn't fit in one file" — split a large
topic by subtopic (`basics.txt` / `advanced.txt`, `networking.txt` /
`security.txt`, whatever makes sense) rather than cramming everything into
a single giant file. There's no cap on how many files you add to a folder.

`images/`, `pdfs/`, and `links/` stay flat — every file dropped into those
folders just shows up as its own item on the corresponding tab, since they
don't need their own individual practice sessions.

### Notes (`notes/`)

Each `.txt` file becomes its own box on the topic's Notes page. Clicking a
box opens that file's full content.

**Embedding images in notes:**

```
{{ images/abc.png }}                  default size (the image's natural size)
{{ images/abc.png width=400 }}        explicit width in px
{{ images/abc.png width=400 height=250 }}
{{ images/abc.png size=small }}       size keyword: small | medium | large | full
```

The filename doesn't need the extension — `{{ images/abc }}` resolves to
whichever file in `images/` matches that name.

**Side-by-side images:** put two tags on the *same line* in the source file:

```
{{ images/abc.png width=250 }} {{ images/asa.gif width=250 }}
```

They'll render next to each other. Put them on separate lines (or separated
by a blank line) and they'll stack vertically instead.

Clicking any image anywhere on the site (notes or the Images tab) opens it
in a full-screen lightbox.

### Questions (`question/`)

Each file:

```
1. Question text goes here?
Answer: The expected answer (command, explanation, whatever).

2. Next question?
Answer: Next answer.
```

Each file becomes its own card on the Questions page (e.g. "Basics",
"Advanced"), each with **independent progress**. Clicking a card starts a
graded practice quiz for just that file's questions:

- The user types an answer and hits **Submit**. Their answer is compared to
  the `Answer:` text using a fuzzy match (case/whitespace/punctuation-insensitive,
  plus a similarity threshold) — close phrasing still counts as correct.
- The last question shows a **Finish Test** button (always available, whether
  or not it's been answered) that goes to a results screen: total questions,
  correct, wrong (unanswered counts as wrong), percentage, and time taken.
- **Retry Wrong Questions** replays only the ones that were wrong or skipped,
  scoped to that same file.
- **Retry Complete Test** wipes that file's progress and starts over.

### Scenarios (`scenario/`)

Each file:

```
Scenario 1:
Describe a real-world task here — what the engineer needs to accomplish.

Requirements:
- First thing they need to do.
- Second thing.
- Third thing.

Scenario 2:
...
```

Each file is its own card on the Scenarios page. Rendered as a practice flow
like Questions, but there's no "correct answer" to grade against — the user
writes their solution in a (large) text box and clicks **Mark as Attempted**
/ **Unmark as Attempted** to track progress. The answer box here is
intentionally larger than the Questions one, since scenario answers tend to
be Dockerfiles, YAML, multi-line commands, etc.

**Only the "Scenario N:" marker plus the very next line become the bold
heading** (e.g. "Scenario 1: Describe a real-world task here..."). Everything
after that is displayed completely verbatim — original line breaks, bullets,
indentation, and any numbering you wrote yourself are preserved exactly as
typed. Nothing is auto-parsed into a list or renumbered, so `- item` stays
`- item` and `1. item` stays `1. item` — the site never adds its own `1. 2.
3.` on top of your content.

### Definitions (`definition/`) and Theoretical Questions (`theoretical_question/`)

Same file format as Questions:

```
1. Term or question
Answer: The definition / explanation
```

Each file is its own card on the Definitions / Theory Q&A page. Both render
as flashcard-style practice: the prompt is shown, the user clicks
**Yes, show me** to reveal the answer (this also marks it "Attempted" — no
typing/grading involved, since there's nothing to compare against). The last
card shows a **Finish** button leading to a completion screen with a
**Reattempt All** option to reset that file and go through it again.

The two sections are functionally identical — `definition/` and
`theoretical_question/` are just separate buckets so you can, e.g., keep
quick term definitions separate from deeper conceptual Q&A.

### Images (`images/`)

Drop `.png`, `.jpg`, `.jpeg`, or `.gif` files in here. They show up
automatically on the topic's Images tab, and can be referenced from notes
via `{{ images/filename }}`. Click any image to open it full-screen.

### PDFs (`pdfs/`)

Drop `.pdf` files in here. They show up automatically as a list on the
topic's PDFs tab, titled after the filename (underscores/hyphens become
spaces, title-cased — `interview_prep_guide.pdf` → "Interview Prep Guide").
Clicking one opens it in a new browser tab, using the browser's native PDF
viewer.

### Links (`links/`)

```
docker_doc = https://docs.docker.com/
video_link = https://youtu.be/example
```

`key = value` pairs across all `.txt` files in the folder, combined into one
list. The key becomes the button label (underscores → spaces, title-cased);
the value is the URL it opens.

## Practice state (bookmarks, progress, scores)

All progress — question correctness, scenario attempted/unattempted,
flashcard review status, bookmarks, and "flagged for revision" — is stored
in the browser's `localStorage`, scoped per topic **and per file**. Progress
in `question/basics.txt` is completely independent of `question/advanced.txt`
— finishing one doesn't affect the other, and each has its own score/retry
state. Nothing is sent anywhere; it's local to that browser. Clearing
browser storage resets all progress.

- **★ Bookmark** / **⚑ Revise** on any question, scenario, or flashcard adds
  it to the global **Bookmarks** / **Revision** pages (top-right nav), so you
  can jump back to specific items across every topic and every file.

## Regenerating `js/data.js`

`js/data.js` is fully derived from `topics/`. If you ever want to hand-check
what the site will render, just open it — it's plain, readable JSON assigned
to a `const`. But always edit the `.txt` source files and re-run
`update_js.py` rather than editing `data.js` directly, since any manual edit
is overwritten on the next run.

```bash
python python_scripts/update_js.py
```

prints a summary of what it found, e.g.:

```
[OK] Scanned 1 topic(s):
  - Docker: 2 note file(s), 8 question(s) across 2 file(s), 2 scenario(s) across 2 file(s), 5 definition(s) across 2 file(s), 5 theoretical question(s) across 2 file(s), 2 image(s), 2 link(s)
```

## Known constraints

- No build tools, frameworks (React/Vue/Angular/Bootstrap), or bundlers — by
  design. Everything is hand-written vanilla HTML/CSS/JS + Python.
- Answer matching for Questions is a heuristic (fuzzy string similarity), not
  a real understanding of correctness — very differently-worded but
  conceptually correct answers may be marked wrong, and vice versa for
  superficially similar-but-wrong answers.
- Since state lives in `localStorage`, progress doesn't sync across browsers
  or devices, and is scoped to wherever `index.html` is opened from.
- Renaming a `.txt` file changes its slug (derived from the filename), which
  starts that file's progress over — the old slug's saved state is simply
  never looked up again. Moving content between files has the same effect.
