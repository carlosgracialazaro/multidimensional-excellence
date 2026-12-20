# Alpine skiing, S1.4

## Manuscript integration

1. Copy S1_4.tex into FIS/ and append \input{S1_4.tex} once at the end of FIS/FIS.tex. The parent SI uses \import{FIS/}{FIS.tex}.
2. In UCI/UCI.tex, keep the heading "Scope of the calculation." Replace the paragraph from "We evaluated $\Omega$ only for cycling" through "requires counting all fixed-margin matrices." with S2_scope.tex. Compile SI twice.
3. main_changes.tex contains two separate edits for the main manuscript. Apply them individually, preserving any local changes.
4. Keep the scripts, checks.txt and data/ together, e.g. in FIS/code_data/structure/. Run commands there.

## Reproduction

Use Python 3.11, NumPy, pandas and g++ with C++17 support. Exact counting alone uses the Python standard library. Run without Python optimization so that assertions remain active.

    python exact.py
    python sample.py
    python check.py > checks.txt

The input data/patterns.csv gives aggregate skier counts for each year, sex and nonempty participation mask. Bits 1, 2, 4 and 8 indicate published positions in DH, SG, GS and SL respectively. To regenerate this file optionally run python prepare.py /path/to/exports first, using the same FIS snapshots as S1 named 2024.csv, 2025.csv and 2026.csv. No athlete identifiers are needed for the calculations.

data/integers.csv holds the exact count and sums of O and O(O-1) over matrices, including forced rows. In S1.4 the intermediate counts A and B2 use X=O-f. The full sums equal A+f*Omega and B2+2*f*A+f*(f-1)*Omega. Read large integers as text or Python integers. data/exact.csv reports the numerical moments and standardized overlaps.

sample.py compiles curve.cpp and runs 16 separately seeded chains per stratum from the same observed residual matrix. data/trades.npz stores retained overlaps with forced rows restored. data/curve.csv and data/comparison.csv report simulation diagnostics and comparisons. MCSE is the standard deviation of chain means divided by four. Rhat is the classical unsplit statistic. Simulation results can vary across C++ standard libraries. Only the exact moments enter the table. No tail probabilities are inferred.

check.py tests the integer counts against direct enumeration of all labelled binary 4 by 4 arrays and compares the empirical results to the simulations.
