"""Shared by jobs/mknewbook.py and jobs/mkplain.py: the mode (full|short) and the read-only PDF path for a brief."""
import os


def mode_block(book):
    mode = book.get("mode", "full")
    out = f"\nMODE: {mode}. "
    if mode == "short":
        out += ("SHORT MODE (docs/NEW_BOOK_PROMPT.md section A0): keep EVERY topic (h2), every concept, every book figure, every new diagram and every sequence diagram the rules keep, "
                "and EVERY code listing in full with its caption. Only the theory prose is shorter: aim for about 60% of a full page's words; "
                "what = 1-2 sentences, why = 1-2, how = key steps only (max 6), tldr = 1 sentence, proscons = 2-3 bullets per side, alternatives = every row with short cells; "
                "keep each definition, key number, named system/tool/model and warning; drop long background, repeats and extra analogies; keep the book's main example briefly; "
                "after each listing write a short plain explanation of the key lines plus expected input/output where the book gives them. All checks must still print OK.\n")
    else:
        out += "Full mode: write everything as the rules say.\n"
    pdf = os.environ.get("BOOK_PDF")
    if pdf:
        out += (f'Original PDF (read-only, outside the project; never copy or symlink it into the project): {pdf}. '
                f'To look at pages: BOOK_PDF="{pdf}" python3 scripts/pageimg.py <slug> <0-based pages>.\n')
    return out
