# add-book-in-library

Offline, illustrated, simple-English study library built from technical-book PDFs.

| Folder | What |
|---|---|
| `pdfs/` | Source PDF of every book (kept for later reference) |
| `books/<slug>/` | Per-book data: extracted pages, manifest, figures, `content/*.html`, `priority.json` |
| `src/` | Site CSS, JS and the icon library (`icons.svg`) |
| `scripts/` | Build, checks, figure colouring, extraction (`legacy/` = old unused versions) |
| `jobs/` | Job lists and brief generators (`mk*.py`); generated briefs are not kept, re-create them |
| `docs/` | Specs and rules (start with `NEW_BOOK_PROMPT.md`), `RESUME.md` = unfinished work |
| `backups/` | Timestamped snapshots, log in `backups/BACKUPS.md` |
| `index.html` | Open this: it jumps to the library home page |
| `library/` | Built website (open `library/index.html`) |
| `learning-library.zip` | The shipped zip of `library/` |

Add a book with the Wibey command: `/add-book-in-library <pdf-path> <slug> <hue>`.
Common commands (run from this folder): `python3 scripts/build.py`, `python3 scripts/vizcheck.py --all`,
`python3 scripts/plaincheck.py --all`, `python3 scripts/qa.py`.

Requirements: Python 3 (build and checks) and Node.js 22 (only `scripts/colorize.mjs`, no npm packages). `nvm use` reads `.nvmrc`.
