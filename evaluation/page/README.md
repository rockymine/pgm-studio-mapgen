# The results page

**`build.py` writes the page that shows these results.** It reads the CSVs under `evaluation/` and computes
every count on the page from them; `page.tmpl.html` is the page and `pilot.html` the section on the look
judge with the pair view. The published page is private to rockymine, and his verdicts on the build-zone
cut-outs and on the picture pairs are stored with it, not here.

**The paths inside `build.py` are those of the session that wrote it.** Set `EVAL` to this folder before
running it elsewhere.
