# Backups log

One line per backup: timestamp | file | what | why. Older backups were removed on request.
2026-12-22 23:14:11 | backups/software-architecture-hard-parts-setup-20261222-231411.tgz | jobs/jobs.json, src, scripts, docs/*.md | before setup of new book software-architecture-hard-parts (restore point for shared files)
2026-12-22 23:15:23 | backups/software-architecture-hard-parts-books-setup-done-20261222-231521.tgz | books/software-architecture-hard-parts (pages, manifest, figures, cover) | before colour-filling figures
2026-12-22 23:46:19 | backups/software-architecture-hard-parts-colour-review-20261222-234616.tgz | books/software-architecture-hard-parts | before reviewing/removing colour-filled figures and writing concepts/priority (resume run)
2026-12-22 23:53:05 | backups/files/mknewbook.py.<ts>.bak (+jobs.json.<ts>.bak) | jobs/mknewbook.py, jobs/jobs.json | hand-edit: generalised brief generator (figure regex, Example captions, per-book hints)
2026-12-22 23:55:05 | (no tgz; files new) | books/software-architecture-hard-parts/concepts.txt, priority.json, jobs/prio/*.tsv | created after colour-review snapshot; jobs/mknewbook.py hand-edited (backup in backups/files)
2026-12-22 23:55:06 | backups/software-architecture-hard-parts-pre-plan-20261222-235505.tgz | books/software-architecture-hard-parts, jobs/jobs.json | before planning jobs and starting content waves
2026-12-22 23:55:33 | backups/software-architecture-hard-parts-wave1-20261222-235531.tgz | books/software-architecture-hard-parts, jobs/jobs.json | before wave 1 of content jobs (jobs 130-139)
2026-12-23 00:21:36 | (covered by backups/software-architecture-hard-parts-wave1-*.tgz) | priority.json, jobs/mknewbook.py | hand-edit after wave 1: added 2 extra h2 ratings; brief tweaks
2026-12-23 00:21:44 | backups/software-architecture-hard-parts-wave2-20261223-002142.tgz | books/software-architecture-hard-parts, jobs/jobs.json | before wave 2 (jobs 141,143,144,146-151) and extraction of 13 missing figures
2026-12-23 00:43:41 | backups/files/fig-6-31.png.20261223-004341.bak, figs.json.20261223-004341.bak2.bak | figures/fig-6-31.png, figs.json | hand-fix: fig-6-31 was a duplicate of 6-32 (wrong image); replaced with the real NewSQL table from p191
2026-12-23 00:44:01 | backups/software-architecture-hard-parts-wave3-20261223-004359.tgz | books/software-architecture-hard-parts, jobs/jobs.json | before wave 3 (jobs 140,142,145,152-158)
2026-12-23 01:03:01 | backups/software-architecture-hard-parts-wave4-20261223-010259.tgz | books/software-architecture-hard-parts, jobs/jobs.json | before wave 4 (jobs 159-168)
2026-12-23 01:32:20 | backups/files/figs.json.20261223-013220.captions.bak, priority.json.20261223-013220.bak | figs.json captions (10 fixed from page text), priority.json (+1 extra h2) | hand-edit after wave 4
2026-12-23 01:32:54 | backups/software-architecture-hard-parts-wave5-20261223-013253.tgz | books/software-architecture-hard-parts, jobs/jobs.json | before wave 5 (overview jobs 169-173 and 3 figure-patch jobs for ch01-7, ch05-1, ch05-2)
2026-12-23 01:35:08 | backups/files/ch01-7-introducing-the-sysops-squad.html.20261223-013508.bak | ch01-7 page | hand-edit: add book figure 1-3
2026-12-23 01:35:37 | backups/files/ch05-2-gather-common-domain-components.html.20261223-013537.bak | ch05-2 page | hand-edit: add book figures 5-4 and 5-5
2026-12-23 01:36:28 | backups/files/ch05-1-identify-and-size-components.html.20261223-013628.bak | ch05-1 page | hand-edit: add book figures 5-2 and 5-3
2026-12-23 01:54:47 | backups/software-architecture-hard-parts-pre-build-library-20261223-015400.tgz | library, learning-library.zip | before full build of the site (rule A.8)
2026-12-23 01:54:49 | backups/software-architecture-hard-parts-pre-build-books-20261223-015400.tgz | books/software-architecture-hard-parts, src, scripts, jobs/jobs.json | before full build
2026-12-23 02:00:17 | backups/software-architecture-hard-parts-final-20261223-020015.tgz | books/software-architecture-hard-parts | final snapshot of the finished book (all content, figures, priority, concepts)
2026-12-23 02:00:28 | learning-library.zip (new, no previous zip existed; pre-build library in backups/software-architecture-hard-parts-pre-build-library-*.tgz) | library | shipped zip
2026-12-23 02:02:35 | backups/software-architecture-hard-parts-fixpass-20261223-020231.tgz | books/software-architecture-hard-parts | before fix pass (move fig-9-3 / fig-6-24, boundary-figure audit, add book-typo notes)
2026-12-23 02:05:04 | backups/files/ch09-3-common-ownership-scenario.html.20261223-020504.bak | ch09-3-common-ownership-scenario page | hand-edit: fixpass move/pointer for fig-9-3 or fig-6-24 (task A)
2026-12-23 02:05:05 | backups/files/ch09-4-joint-ownership-scenario.html.20261223-020505.bak | ch09-4-joint-ownership-scenario page | hand-edit: fixpass move/pointer for fig-9-3 or fig-6-24 (task A)
2026-12-23 02:05:06 | backups/files/ch06-2-decomposing-monolithic-data.html.20261223-020506.bak | ch06-2-decomposing-monolithic-data page | hand-edit: fixpass move/pointer for fig-9-3 or fig-6-24 (task A)
2026-12-23 02:05:07 | backups/files/ch06-3-selecting-a-database-type.html.20261223-020507.bak | ch06-3-selecting-a-database-type page | hand-edit: fixpass move/pointer for fig-9-3 or fig-6-24 (task A)
2026-12-23 02:10:05 | backups/files/ch05-1-identify-and-size-components.html.20261223-021005.bak | ch05-1-identify-and-size-components page | hand-edit: add book typo note (task C)
2026-12-23 02:10:06 | backups/files/ch01-1-why-the-hard-parts.html.20261223-021006.bak | ch01-1-why-the-hard-parts page | hand-edit: add book typo note (task C)
2026-12-23 02:10:07 | backups/files/chapter-02.html.20261223-021007.bak | chapter-02 page | hand-edit: add book typo note (task C)
2026-12-23 02:10:08 | backups/files/chapter-10.html.20261223-021008.bak | chapter-10 page | hand-edit: add book typo note (task C)
2026-12-23 02:10:09 | backups/files/chapter-11.html.20261223-021009.bak | chapter-11 page | hand-edit: add book typo note (task C)
2026-12-23 02:12:41 | backups/software-architecture-hard-parts-pre-rebuild-library-20261223-021142.tgz | library, learning-library.zip | before final rebuild and re-zip
2026-12-23 02:13:47 | backups/software-architecture-hard-parts-final2-20261223-021142.tgz | books/software-architecture-hard-parts | final snapshot after fix pass; zip re-created
2026-12-23 07:10:34 | backups/files/cover.jpg.20261223-071033.bak | books/software-architecture-hard-parts/cover.jpg | hand-fix: cover was an embedded bird crop; replaced with the rendered PDF cover page
2026-12-23 07:11:55 | backups/software-architecture-hard-parts-pre-cover-rebuild-20261223-071053.tgz | library, learning-library.zip | before rebuild with corrected cover
2026-12-23 07:13:07 | backups/software-architecture-hard-parts-final3-20261223-071053.tgz | books/software-architecture-hard-parts | snapshot after cover fix
2026-12-24 01:19:49 | backups/files/README.md.*.bak | README.md | hand-edit: Node 22 requirement line; new files .nvmrc, .node-version, package.json
