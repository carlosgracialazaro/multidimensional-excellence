# S3 | Swimming | v0.1 | 20 December 2026

## Integración

Extrae SWIM junto a FIS y UCI. Conserva tu SI.tex y añade justo antes de su cierre las líneas siguientes.

    \clearpage
    \import{SWIM/}{SWIM.tex}

El módulo usa graphicx, amsmath, amssymb, booktabs, hyperref e import, ya presentes en el maestro de referencia. La figura se lee desde SWIM. La referencia a sec:cycling presupone el módulo UCI. Compila el maestro dos veces. Las cifras del texto están redondeadas y no se actualizan automáticamente si cambias el diseño.

## Source and reproducibility

Official OMEGA results for the World Aquatics Championships, 50 m pool. Source landing pages

- https://www.omegatiming.com/2023/world-aquatics-championships-sw-live-results
- https://www.omegatiming.com/2024/world-aquatics-championships-swm-live-results
- https://www.omegatiming.com/2025/world-aquatics-championships-swm-live-results

The six files, retrieved 20 December 2026, are identified by URL and SHA-256 in sources.csv. Original LENEX files and PDF books are not redistributed. The source files include personal data. Keep raw/ private. This archive contains aggregate results, scripts and a figure. The official files are needed for reanalysis. Source revisions require a new audit.

Run from SWIM on Linux with curl, sha256sum, Python 3 and pdftotext (Poppler). Tested with NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, matplotlib 3.10.8. No optimized Python mode. Re-running overwrites the generated outputs.

    bash fetch.sh
    export OPENBLAS_NUM_THREADS=1
    python extract.py
    python analyse.py
    python bridge.py
    python verify.py
    python report.py
    python figure.py

If the six original files are already available, put them under raw/ with filenames 2023.lef, 2023.pdf and analogously for 2024 and 2025. The download script verifies existing hashes. The extraction uses the competition place reconstructed from the time and checks it against the XML attribute and the corresponding event/heat/lane position in the results book. Midranks are then assigned by time. Both formats originate from the same timing provider. No external identity or cross-edition linkage is asserted.

## Output dictionary

- audit.csv counts athlete records in each XML before exclusions, individual event lists, ranked swims, non-starts and disqualifications. sizes.csv reports denominators and tie counts for all 102 lists. The count tied includes every member of each tied group.
- summary.csv contains counts, conditional means, range of conditional SDs and degree correlation with Z in six independent analyses. Editions may share athletes. The 12-event core includes 50, 100 and 200 m in FREE, BACK, BREAST and FLY. S uses midrank percentiles with alpha=0.5, gamma*=1, eta=0. The calculation integrates the product generating functions over all threshold rectangles, once per participation pattern.
- structural.csv contains observed matches and exact expected values per pair of blocks. The two constrained nulls are different. Neither is the uniform ensemble over all matrices with just row and column sums fixed. Each shuffles event sets within a block among swimmers of equal degree in that block. For a swimmer in a given block and degree class, the probability of a label equals its frequency in the class. Summing inner products across blocks yields the expectation. Denominators overlap. Do not compare the two ratios as a paired test of which variable is more important.
- pairs.csv stores all 396 event-pair cells, including zero overlap. H0 is the full-column baseline and HI uses only the common swimmers for that pair. The two contributions in the figure are ratios of sums. A pooled average can conceal heterogeneous strata.
- performance.csv contains sums across all unordered event pairs in each stratum. In the profile null, events are permuted independently within the exact 12-event presence vector. This is stronger conditioning than the pairwise shared-margin null. Singleton strata stay fixed. For a group of q swimmers sharing a profile, the expected contribution of two incident events equals the sum of all q squared cross minima divided by q. joint.npz contains the H replicates in performance.csv row order. Each draw shuffles whole columns or profile subsets jointly across all event pairs. Seeds are recorded in analyse.py. exceed counts ties and larger values. The one-sided Monte Carlo resolution is 1/5000. No correction or independent replication is claimed.
- degree2.csv checks the exact score difference by comparing direct pair enumeration with the sum of minima identity. frozen counts degree-two swimmers who are alone in their exact profile.
- sensitivity.csv adds longer freestyle events, individual medley or both. tau_b compares the same swimmers before and after each expansion. improved is an absolute score increase, not a rank change.
- verify.py re-parses placed swims using SQLite window counts from archived places, independently calculates S by threshold integration and moments by separable prefix sums, and checks the pair quantities, profile expectation and both block nulls by direct counting.

This exploratory design was developed while examining the source format. Results concern heat performances and the selected event grid. Competitive depth, entry quotas, event schedules and tactics are not controlled. No claim about seasonal world rankings or the superiority of one stroke is warranted.
