# S4 — Participation, rank stability and dominance

## Integrate without replacing S1–S3

Place the S4 directory beside FIS, UCI and SWIM. Immediately before
the final end-of-document command in SI.tex insert these two lines

    \clearpage
    \import{S4/}{S4.tex}

Run pdflatex -halt-on-error SI.tex twice. The import package is
already present in the original SI. S4.tex is a fragment. For the
standalone preview run pdflatex -halt-on-error preview.tex twice
from S4. Only that preview sets the preceding counters.
main_insert.tex contains an optional short paragraph with literal
SI references for the end of Comparative results. Check numbering
if earlier figures or tables change. No main manuscript is overwritten.

## Reproduction from derived inputs

From S4, in a Python environment with g++ on PATH, run

    python -m pip install -r requirements.txt
    export OPENBLAS_NUM_THREADS=1
    python run.py
    python check.py
    python stats.py
    python plots.py

Test versions are in versions.txt. The numeric tables are typeset
in S4.tex. stats.py prints the summaries to check against them.
run.py builds dominance.cpp in a temporary directory. No network
access is needed after dependency installation.

Inputs under data/
- ranks.csv.gz contains one row per achievement. row is a local
  shuffled key within sport/year/sex. rank2 is twice the midrank
  after applying the S1–S3 inclusion rules. Column sizes follow from
  row counts. Use the original sex codes. No cross-year linkage.
- reference.csv contains previously audited stratum means from S1–S3
  for comparison (absolute tolerance 1e-10).
- cycling.csv is the exact S2 result (UCI/audit/exact.csv). The drop
  field names the removed event. S4 uses these expectations directly.
  The original counting recursion belongs to S2.
- prepare.py is an optional provenance script documenting how the
  first two inputs were built from sibling pilot and swim working
  directories. It requires the S1–S3 files and is unnecessary for
  running S4 from the included inputs.

Outputs under data/
- grid.csv gives alpha, gamma (the reference gamma-star), eta, Kendall
  tau-b and fractional top-decile overlap (top, a fraction) for each
  setting and stratum. Order scores are evaluated on a log scale
  relative to the strongest edge to avoid loss of the whole score to
  underflow. As reported, values closer than numerical resolution
  may be treated as ties. The grid is a sensitivity analysis.
- bench.csv uses the same metrics for the four simple measures.
- degree.csv gives frequencies and observed and conditional mean
  scores by degree. Each conditional mean uses the full stratum
  score lists, integrating survival functions over all breakpoints.
- dominance.csv gives within-stratum counts. min_degree is applied
  to both members after computing losses on the original lists.
  Each mutual pair counts once. Undominated excludes only one-way
  losses. A degree-one row cannot dominate a row of higher degree,
  so restricting to d>=2 does not change the status of retained rows.
  The relative loss order uses rational scores. Near ties in the
  second coordinate are checked via rational powers x^N.
- checks.txt records independent assignment checks on random subsets
  plus one duplicate per stratum, and grid and conservation tests.
  The full dominance calculation evaluates every unordered pair.
  The full grid does not certify dominance outside its sampled points.

## Source credit and scope

S1 uses FIS Alpine Skiing lists 390, 412, 452. S2 uses Jesse Korf
(2023), UCI race results 2010–2020, Mendeley Data v2,
https://doi.org/10.17632/mkzht8948x.2 (CC BY 4.0,
https://creativecommons.org/licenses/by/4.0/). The cycling subset
retains that attribution and licence, with filtered events,
within-year linkage, local keys and consecutive ranks. S3 uses the
2023–2025 World Aquatics Championship LEF files from OMEGA Timing,
individual preliminaries in four stroke categories at 50, 100, 200 m.
See S1–S3 for source details, coverage and limitations. Local keys
do not prevent identification from public rankings. Check FIS and
swimming reuse conditions before public redistribution of row data.
