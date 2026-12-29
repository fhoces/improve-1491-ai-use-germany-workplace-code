## Improvement log (2026-12-29)

- Build (Opus 5.5), route 3: code from the paper, data private. Search: no package (DataCite, GitHub, authors' pages); the 2024 DiWaBe 2.0 answers are not public (FDZ-IAB lists only the 2019 wave, on site or remote execution after an application).
- The step to the 64 percent is described: user = any AI-use frequency above "never" (p. 5, p. 9, Table 2), weighted mean with the trimmed post-stratification weight over the fully usable interviews (p. 5 to 6). The unprinted rule that combines the six application items does not change who is a user; it decides only the side number (20 percent).
- Switches: base (9,410 usable, default, or 9,835), use source (six items, default, or the Figure 1 question), missing answers, weight (file's trimmed, trimmed here, raw, none), aggregation for the side number (max, default).
- Tests 15 of 15: hand file exact; made-up file of 9,835 rows equals its generator's truth (0.566985); five planted errors caught (filter, no weight, untrimmed weight, rarely as non-use, missing codes as use); printed consistency 100 - 35.65 = 64.35 rounds to 64, within 4 percent of 0.644. Clean-copy rerun identical.
- Level 4, mark "our code, never run on the authors' data". Waits for a second check.
- Not read: the BAuA methods report F2573-2 (baua.de refuses the script); it may name the usable test, the missing codes and the aggregation rule.

## Second check (2026-12-29)

- Second check (Opus 5.5), a new agent. Own version written from the paper and the frozen note before opening the code (`mine.txt`, clock 02:34:14): 0.566985 users and 0.187987 often or always on the made-up file, equal to the build to six digits; base 9,373 of 9,410; every alternative equal too except "trim here" (0.567231 against 0.566853: the rows over which the 99th percentile is taken are not printed).
- Clean copy: generator gives the same file (same sha256) and truth; all outputs byte-identical; 15 of 15 checks.
- Planted errors of my own, all caught by the tests: denominator keeps the rows that left the base (0.562008, 4 checks fail); weight joined by row position instead of by person (0.678324, 4 fail); "usable" read as no blank item instead of the flag (0.571127, 6 fail).
- Choices: base 9,410 is the paper's word (p. 5); the user rule "any item above never" is pinned by Table 2 ("uses at least one AI tool") and by 100 - 35.65 = 64.35 against 0.644, so Figure 1's "never" is "no tool used"; that the six items, not the one question of Figure 1, are the source is our reading (p. 5 and the "(Overall)" of the title); missing codes and the trimmed weight read from the file are our readings. All in `out/choices.tsv`.
- Frozen note: the two dated additions change a diagnostic alternative and the wording of a planted test; no default changed (settings equal the note). Its claim that "any monotone aggregation" gives the same users is too broad (a rounded mean over all six items would not); the default does not use it.
- Fixed (documentation only, no number moved): `out/choices.tsv` now names the missing-code guess and the base of the 99th percentile. Generator limits: missing codes only on "never" answers, the Figure 1 question equals the highest item, no positive missing codes, so the out-of-range guard is untested.
- Level 4 holds, mark "our code, never run on the authors' data": the step is stated, only its parameters and the data are missing (as 1892, 3485). Passed.
