# The network structure of multidimensional excellence: Rank aggregation, specialization and versatility

**[Carlos Gracia-Lázaro](https://orcid.org/0000-0002-9769-8796)** · Universidad San Jorge, Spain · [cgracial@usj.es](mailto:cgracial@usj.es)

How does the structure of participation shape the measurement and distribution of multidimensional excellence?

This repository contains the code, synthetic rankings and numerical results accompanying the manuscript. We represent partially overlapping rankings as a bipartite network linking individuals to the domains in which they are ranked. An individual's best achievement receives full weight. Each successive achievement receives a fraction of the weight given to the previous one.

Two comparisons help interpret the scores. Permuting ranks within each domain keeps participation fixed and shows how much of the observed score to expect from the available opportunities. Randomizing participation while preserving individual degrees and ranking sizes gives a baseline for the number of people shared by two domains.

## Where to start

- [Synthetic example](main/README.md) walks through the framework with 600 individuals and 12 disciplines.
- [Figure 4](main/figures/comparative.pdf) compares participation, observed and expected scores by degree, and the effect of including the individual time trial in cycling.
- [Scores by stratum](SI/robustness/data/reference.csv) and [scores by degree](SI/robustness/data/degree.csv) give the numerical results behind the comparison. The columns `S` and `mu` report the observed mean and its conditional expectation.

## Empirical data

We constructed a separate network for each sport, sex and calendar year. An athlete can appear in more than one year. The 34 networks contain 41,330 athlete–year observations and 102,767 ranked achievements.

| System | Source and period | Events | Athlete–years | Ranked achievements |
| --- | --- | ---: | ---: | ---: |
| Alpine skiing | FIS points lists valid on 30 April, 2024–2026 | 4 | 33,194 | 92,136 |
| Cycling | UCI World Championships, elite classifications, 2010–2020 | 5 | 5,602 | 6,171 |
| Swimming | World Aquatics Championships, heat times, 2023–2025 | 12 | 2,534 | 4,460 |

Annual points lists and championship results cover different populations. The Supplementary Information (SI) describes event selection, eligibility, ties and record linkage for each sport.

## Repository guide

| Location | Analysis | Manuscript |
| --- | --- | --- |
| [main](main/) | Index properties, synthetic rankings and network projections | Figures [1](main/figures/formalism.pdf), [2](main/figures/networks.pdf) and [3](main/figures/nullscores.pdf) |
| [Alpine skiing](SI/FIS/code_data/) | Scores and joint achievement in speed and technical events | S1.1–S1.3 |
| [Skiing overlap](SI/FIS/code_data/structure/) | Exact fixed-margin means and variances, enumeration and Curveball checks | S1.4 |
| [Cycling](SI/UCI/) | Participation and performance under alternative event selections | S2.1–S2.3 |
| [Cycling checks](SI/UCI/audit/) | Exact counts, exhaustive enumeration and Curveball comparisons | S2.4 |
| [Swimming](SI/SWIM/) | Stroke, distance and permutations within participation profiles | S3 and [Figure S1](SI/SWIM/swimming.pdf) |
| [Cross-sport analysis](SI/robustness/) | Degree distributions, parameter sensitivity, benchmark rankings and dominance | Figure 4, S4 and [Figure S2](SI/robustness/robustness.pdf) |

The structural calculations differ by sport. Skiing and cycling use exact counts of binary matrices with fixed margins. Swimming uses a separate block permutation model to condition on participation by distance or stroke.

## Reproducing the analyses

Run each module from its own directory so that relative paths resolve correctly. Work in a fresh copy if you want to compare regenerated outputs with the archived results. Some scripts write to the same filenames.

The analyses use Python 3. The simulation and dominance calculations also include C++ code. See the [robustness dependencies](SI/robustness/requirements.txt) and [software versions](SI/robustness/versions.txt) for the cross-sport analysis.

### Example 1. Check the exact skiing calculation

From the repository root, run the following command with Python 3.11. The exact calculation uses the standard library and the aggregate participation counts in [patterns.csv](SI/FIS/code_data/structure/data/patterns.csv).

```bash
(cd SI/FIS/code_data/structure && python3 exact.py)
```

The output includes [integer counts](SI/FIS/code_data/structure/data/integers.csv) and [overlap moments](SI/FIS/code_data/structure/data/exact.csv) for 36 event-pair and stratum combinations. To repeat the independent simulation check, install NumPy and pandas and make sure `g++` supports C++17.

```bash
(cd SI/FIS/code_data/structure && python3 sample.py && python3 check.py)
```

The [comparison table](SI/FIS/code_data/structure/data/comparison.csv) reports the exact and simulated results side by side. Simulation estimates can vary across software environments.

### Example 2. Check the comparison across 34 networks

Run this read-only check from the repository root. It uses the archived stratum means and requires only Python 3.

```bash
python3 - <<'PY'
import csv

with open("SI/robustness/data/reference.csv", newline="") as source:
    rows = list(csv.DictReader(source))
exceptions = [r for r in rows if float(r["S"]) >= float(r["mu"])]
print(f"{len(rows) - len(exceptions)} of {len(rows)} strata below expectation")
for r in exceptions:
    print(r["sport"], r["year"], r["sex"], round(float(r["S"]), 4),
          round(float(r["mu"]), 4))
PY
```

The expected result is 33 of 34 strata below expectation. The exception is men's cycling in 2016, with observed and expected means of 0.5196 and 0.5192. Athletes may recur across years, so the count is descriptive.

## Sources and reuse

Rebuilding the empirical networks from scratch may require separate access to the original federation records. See the [FIS source list](SI/FIS/code_data/sources.csv), the [cycling extraction script](SI/UCI/extract.py), the [swimming source list](SI/SWIM/sources.csv) and SI Sections S1–S3. Check the terms of the relevant provider before redistributing source records.

## License

The source code and associated software documentation
are distributed under the [MIT License](LICENSE).

This license does not extend to datasets, figures or
the accompanying manuscript. Third-party data remain
subject to their respective licenses and conditions
of use.

## Citation

If you use this work, please cite the accompanying manuscript and identify the repository release or commit used for your analysis.

Gracia-Lázaro, C. *The network structure of multidimensional excellence: Rank aggregation, specialization and versatility*. Working manuscript, Dec 20, 2026 (probably published under a different title).
