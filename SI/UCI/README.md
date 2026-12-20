# Cycling at the UCI World Championships (2010–2020)

This directory accompanies Section S2 of the Supplementary Information and Figure 4c of *The network structure of multidimensional excellence: Rank aggregation, specialization and versatility*.

How much does the expected overlap between two events depend on the other events included in the network? The road race and cyclo-cross shared 32 rider–years. Including the individual time trial changed the degree sequences and hence the expected overlap, even though the same riders appeared in the two events.

| Events included | Observed RR–CX overlap | Exact expectation | Curveball estimate |
| --- | ---: | ---: | ---: |
| All five | 32 | 84.932 | 84.861 |
| Without TT | 32 | 31.105 | 31.128 |

Each entry sums over 22 networks, one per sex and calendar year. Both degree sequences were recomputed separately for each event set and stratum. A third analysis removed RR and retained TT as the sole road event. See [all pair totals](audit/totals.csv) and [results by stratum](audit/cells.csv).

## Data and event selection

The source is Jesse Korf (2023), [UCI race results 2010–2020](https://doi.org/10.17632/mkzht8948x.2), Mendeley Data, version 2, retrieved 20 December 2026. The original data and the derived event file are covered by [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The transformations are described below.

| Code | Event |
| --- | --- |
| RR | Road race |
| TT | Individual road time trial |
| CX | Cyclo-cross |
| XC | Olympic cross-country mountain biking |
| IP | Individual pursuit on the track |

We selected elite World Championship classifications for 2010–2020 inclusive. Separate junior, under-23 and masters lists were excluded. We retained positive numerical placings, including 236 records marked `LAP`. Unclassified riders contribute no edge. The archive does not establish how many riders started each race.

The five events give **6,171 placings for 5,602 rider–years**. Of these rider–years, 545 appear in at least two events. Calendar years may span different sporting seasons. The event selection was exploratory.

The archive lacks a common UCI rider identifier. We checked name matching within each sex and year and replaced identifying fields with local integer keys. These keys cannot track riders across years. Public results may still allow identification by event and placing.

[edges.csv](data/edges.csv) retains the recorded positions. For scoring, we assigned consecutive ranks in their observed order. Ten of the 110 lists had internal gaps. Section S2.1 describes the linkage checks and the sensitivity analysis excluding the seven affected strata.

## Reproduce the results

Run the commands below from `SI/UCI/` with Python assertions enabled. Use a working copy to preserve the archived outputs. The included event file is sufficient for the analyses below. Only the optional extraction and identity audit require the source archive.

### Exact structural expectations

These commands require only Python 3 and its standard library.

```bash
(
  cd audit
  python3 test_counts.py
  python3 exact.py
)
```

The first command checks counts and pair overlap sums by enumerating 25,657 small binary matrices across 679 sets of margins. The second computes [exact expectations](audit/exact.csv) using integer counts before converting the resulting ratios to floating point.

### Scores, projections and sensitivity analyses

The analysis uses NumPy, pandas and SciPy. The versions recorded for this analysis were NumPy 2.3.5, pandas 2.2.3 and SciPy 1.17.0.

```bash
export OPENBLAS_NUM_THREADS=1
python3 analyse.py
python3 sensitivity.py
python3 followup.py
python3 verify.py
```

| Output | Contents |
| --- | --- |
| [summary.csv](data/summary.csv) | Event sizes, degree counts, rank gaps and score summaries by stratum |
| [scores.csv](data/scores.csv) | Individual scores, conditional means, standard deviations and standardized scores |
| [links.csv](data/links.csv) | Five-event overlaps, shared achievement and rank concordance |
| [core.csv](data/core.csv) and [without_RR.csv](data/without_RR.csv) | Four-event networks excluding TT and RR, respectively |
| [decomposition.csv](data/decomposition.csv) | Contributions of the shared participants' marginal scores and their alignment |
| [draws.npz](data/draws.npz) | Simulation arrays indexed by stratum, replicate, statistic and event pair |

The structural estimates in the projection files use rejection sampling. Use [audit/exact.csv](audit/exact.csv) for the exact structural expectations reported in the paper. The rank permutations keep the observed participation network fixed. Equal replicate indices across the two null models do not indicate paired draws.

### Independent Curveball check

After computing the exact expectations, run the following command with NumPy, pandas and a C++17 compiler (`g++`) available.

```bash
(cd audit && python3 verify.py)
```

This compiles [curve.cpp](audit/curve.cpp) in a temporary directory. For each stratum and event set, 32 separately seeded chains start from the observed matrix. With n nonempty rows, each chain discards 100n attempted trades and runs another 5n attempts before each of 1,000 retained draws. Both margins are checked after every retained draw.

The files [first8_cells.csv](audit/first8_cells.csv) and [first8_totals.csv](audit/first8_totals.csv) document the initial check. After inspecting the largest discrepancy, we increased replication to 32 chains, retaining the first eight seeds. The reported estimates use all 32 chains. The Monte Carlo standard error is the sample standard deviation of the chain means divided by the square root of 32. The diagnostics concern overlap means only.

## Optional reconstruction from the source archive

Download version 2 from [Mendeley Data](https://data.mendeley.com/datasets/mkzht8948x/2). The source file is `results_2021_10_08.csv` (727,417,652 bytes). Its SHA-256 digest is

```text
9c2e62ffc03ab1879cc6ad0bcc29391bd5de8773821b04d32e434074528ebcdb
```

Set `SOURCE` to the absolute path of the original CSV. The extraction script checks its digest. The audit uses Bash, awk and an environment where `python` invokes Python 3.

```bash
SOURCE=/absolute/path/to/results_2021_10_08.csv
python3 extract.py "$SOURCE"
bash audit/run.sh "$SOURCE"
```

Keep the original name-bearing CSV and any temporary extracts outside the repository. The linkage audit checks whether alternative matching rules give the same partition. It cannot independently verify rider identities.
