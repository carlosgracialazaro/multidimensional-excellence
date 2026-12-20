FIS pilot 0.1 | 19 December 2026
Read SI_FIS.pdf. main_FIS.tex is an optional paragraph for later integration.
The main manuscript remains unchanged.
Retrieve the official CSV exports from https://www.fis-ski.com/DB/alpine-skiing/fis-points-lists.html?mi=menu-fis-points
Save as raw/2024.csv (list 390), raw/2025.csv (412), raw/2026.csv (452).
Official raw files are excluded. Compare SHA-256 with sources.csv.
Run from this directory using Python 3, numpy, scipy, pandas:
python audit.py
python check.py
python verify.py
python tables.py
pdflatex SI_FIS.tex
The text outside tables is specific to these files. Read only numeric and ASCII category fields for analysis.
summary.csv and profiles.csv include four and five events, with and without 999.99 (omit99999=1 excludes). AC and d5 are zero placeholders for m=4. pairs.csv covers four events. contrast.csv is the fixed-incidence test. exploratory.csv uses permutations within identical profiles. entries.csv counts athlete-event observations, including athletes absent in 2024. flags.csv tabulates source markers. No athlete-level data supplied.
Tests are pilot analyses. No external preregistration. The restricted null and 999.99 exclusion are exploratory. No topology null, parameter grid or prediction model has been fitted yet.
2.3.5 1.17.0 2.2.3
