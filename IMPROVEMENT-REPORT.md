# Improvement report: Low Barriers, High Stakes

| | |
|---|---|
| Study | Low Barriers, High Stakes: Formal and Informal Diffusion of AI in the Workplace |
| Authors | Arntz, Baum, Brüll, Dorau, Hartwig, Matthes, Meyer, Schlenker, Tisch and Wischniewski, 2026 |
| Version used | ZEW Discussion Paper 26-001, 8 January 2026, https://www.zew.de/PU95932 |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 3 of 6: code written from the paper, tested on made-up respondent files; mark "our code, never run on the authors' data" |
| Date | 29 December 2026 |
| Done by | Opus 5.5, under the census project's improvement protocol |
| Cost | 3.22 dollars at API list prices: 1.80 for the searches, the code and its checks and 1.42 for the second check and this repository |

## 1. Summary
The authors published no code and no data, and the survey answers they use are not public. This repository adds code, written from the paper, that turns DiWaBe 2.0 respondent records and their weights into the main number (the weighted share of employees who use AI at work, 64 percent in the paper), with every choice the paper leaves open as a named switch. It was tested only on made-up files that look like the survey file, so the new score says the method can be run by anyone who obtains the data, not that the number was re-run.

## 2. What the authors published
The paper only. No code, data or result file. Places searched on 23 and 29 December 2026: the ZEW pages of the paper and of two authors (paper only); the authors' own sites and a GitHub account of one author (no package for this study); the ifo page of the earlier version, Working Paper 422 (paper only); DataCite (no package; it lists the 2019 wave of the survey and the BAuA methods report); GitHub repository search for the survey name and the title (nothing); Zenodo and Hugging Face (nothing). The data report of the research data centre of the German Federal Employment Agency at IAB (FDZ) for the 2019 wave says that wave is used on site or by remote execution after an application. The 2024 wave, which the paper uses, is not yet listed there. The methods report of BAuA (Arntz et al. 2025, report F2573-2) refused an automated download; its text was not read.

## 3. What was improved
`code/ai_share.py` holds the steps from the respondent file to the shares. A person is an AI user when any answer on the AI-use frequency questions is above "never" (paper, p. 5 and p. 9; Table 2, "uses at least one AI tool at work"). The share is the weighted mean of this indicator over the fully usable interviews, with the trimmed post-stratification weight (p. 5 to 6). The same code also gives the side number, the share who use AI "often" or "always" (20 percent in the abstract), under a rule for combining the six application questions that the user chooses.

`code/settings.json` names every open choice with its place in the paper. `code/run_all.py` runs the chain once with the defaults and once for each alternative of each switch (`out/variants.tsv`). `code/make_fake.py` writes a made-up respondent file of 9,835 rows (425 not fully usable), three strata of three levels each, six application items on a 0 to 4 scale, negative codes for missing answers, a raw and a trimmed weight, and the truth that the generator knows.

## 4. How it was checked
`test/run_tests.py`, 15 checks, all passed (`out/checks.txt`):
- a 12-row hand-made file: share of users 8/13, share often or always 4/13, 9 rows in the base, all reproduced exactly;
- the made-up file of 9,835 rows: the code's share of users (0.566985) and of frequent users (0.187987) equal the truth the generator wrote from its own latent use status, not from the answer columns;
- five planted errors, each caught: all completed interviews instead of the usable ones (0.571), no weight (0.684), the untrimmed weight (0.549), "rarely" counted as non-use (0.354), and any answer other than "never" counted as use, missing codes included (0.660);
- values the paper prints: the three shares of Figure 1 sum to 100; 100 minus the "never" share (64.35) rounds to the abstract's 64 and lies within 4 percent of the Table 2 mean of 0.644; 19.59 rounds to the abstract's 20.

The whole chain was run again from a clean copy and gave identical files. A second check by a separate agent is still to come.

## 5. What it does not do
It was never run on the survey answers, so it does not re-run the 64 percent. The made-up numbers mean nothing about AI use in Germany. It does not build the weights from the sampling design: it reads the trimmed weight from the file, or trims the raw weight at the 99th percentile. It does not rebuild the other results of the paper (the regressions on formal and informal use). The number is for Germany, not the United States.

## 6. Choices the paper does not state
- Base: the 9,410 fully usable interviews (default) or all 9,835 completed ones (the N of Table A.1). The test for "fully usable" is not printed; the code reads a flag.
- Source of the use indicator: the six application items (default) or the single question named in Figure 1.
- Missing answers: a person with no valid answer leaves the base (default); alternatives count missing as "never" or drop anyone with a missing item.
- Weight: the trimmed weight of the file (default); or the raw weight trimmed here, at the 99th percentile and rescaled to the raw total (whether the authors rescale, and over which interviews the percentile is taken, is not printed; the code takes it over the interviews of the chosen base).
- Side number only: how the six application frequencies are combined into one (default: the highest; alternatives: the rounded mean over the applications used, or the single question). The paper says only that they "are then aggregated". The share of users does not depend on this rule, the 20 percent does.
- Codes: 0 = never to 4 = always (Table 2). Any other code, and any blank, counts as missing; the paper does not print the missing codes, and the negative codes of the made-up file follow the custom of the research data centre. Variable names are those of the made-up file and must be set to the real names.
Details and places: `out/choices.tsv` and `code/settings.json`.

## 7. How to get the data
DiWaBe 2.0, the 2024 employee survey of BAuA, BIBB, IAB and ZEW. The 2019 wave is held by the research data centre (FDZ) of the German Federal Employment Agency at IAB, on site or by remote execution after an application; the 2024 wave was not listed there on 29 December 2026. Nothing was obtained in this improvement. The repository holds no data.

## 8. How to run it
Python 3.11 with pandas 2.2 and numpy 1.26.
```
python3 code/make_fake.py inputs/fake test/fake_truth.json
python3 code/run_all.py inputs/fake --out out
python3 test/run_tests.py inputs/fake test/fake_truth.json out/checks.txt
```
With the real file: `python3 code/run_all.py <folder> --file <name.csv or name.dta>` after setting the column names in `code/settings.json`.

## 9. Files
- `code/`: `ai_share.py` (the steps), `run_all.py` (one run and all variants), `settings.json` (switches), `make_fake.py` (made-up file).
- `test/`: `run_tests.py` (checks and planted errors; the only place printed numbers appear).
- `out/`: `result.json`, `variants.tsv`, `choices.tsv`, `checks.txt`, from the made-up file.
- `log/frozen.txt`: the choices written before any run.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 3 of 6, does not change.
