# Improvement of "Low Barriers, High Stakes: Formal and Informal Diffusion of AI in the Workplace" (Arntz, Baum, Brüll and others)

ZEW Discussion Paper 26-001, January 2026, https://www.zew.de/PU95932

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the
paper by the census project, that goes from survey respondent records to the weighted share of employees in Germany who use AI tools at work
(64 percent in the paper) and the share who use them often, with tests on made-up files. Everything is in `improved/`. It holds none of the
authors' materials and no data.

## Where to get the original materials

- **The paper**: https://www.zew.de/PU95932. The authors published no code and no data.
- **The survey answers** (2024 wave of the employee survey behind the paper): not public. The research data centre of the German Institute
  for Employment Research offers earlier waves only after an application. `improved/inputs/SOURCES.tsv` names the documents used.

## Running

Python 3 with numpy and pandas. From `improved/`:

    python3 code/make_fake.py inputs/fake test/fake_truth.json                  # made-up respondents
    python3 code/run_all.py inputs/fake --out out                               # the chain on the made-up file
    python3 test/run_tests.py inputs/fake test/fake_truth.json out/checks.txt    # the checks and planted errors

On the real file: map its column names and answer codes in `code/settings.json`, then `python3 code/run_all.py <folder> --out <folder>`.
