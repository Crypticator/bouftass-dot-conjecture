# Reproducing the computations

Run the following from the repository root in a POSIX shell (for example, Git Bash on Windows). You need Python 3.11 or later and a C++17 compiler. No third-party Python packages are required. Do not run Python with the `-O` switch, which disables assertions.

    sha256sum -c SHA256SUMS
    python3 verify.py --end-rank 100000 --output reproduction
    python3 robustness.py reproduction
    python3 exclusions.py reproduction
    c++ -O3 -std=c++17 checks/nine_exclusions.cpp -o check_nine
    ./check_nine reproduction/robustness.csv 9 > reproduction/nine_exclusions.csv
    cp data/seven_witnesses.csv.gz reproduction/
    python3 checks/check_disjoint.py reproduction/seven_witnesses.csv.gz \
      reproduction/robustness.csv > reproduction/disjoint_verification.json
    diff -ru data reproduction

The gzip archive is supplied as an input. The last Python command verifies its certificates; it does not regenerate them. Each certificate line consists of the cut, the cost, and seven consecutive groups of four primes. Its 28 primes must all be distinct.

## Data files

| File | Contents |
| --- | --- |
| `results.json` | Per-band and per-block totals, with calibration checks. |
| `missing_costs.csv` | Costs missing at the central cut, first and second costs, and the three-cut absence flag. |
| `large_gaps.csv` | The 60 cuts used in the large-gap study and counts by certificate. |
| `robustness.csv` | Witness counts, occupancy, largest incidences, and lower bounds after exclusions. |
| `exclusion_candidates.csv` | Targets that required an explicit search for eight exclusions. |
| `exclusion_results.json` | Exact eight-exclusion threshold and the extremal certificate. |
| `nine_exclusions.csv` | The three targets admitting a hitting set of nine primes, with the sets. |
| `seven_witnesses.csv.gz` | Seven pairwise prime-disjoint witnesses per target. |
| `disjoint_verification.json` | Verification totals and the obstruction to eight disjoint witnesses at one target. |

English field labels replace the French edition's labels. The underlying observations and the headerless gzip certificate are unchanged.

## Build the memoir

Install pdfLaTeX with Latin Modern, AMS-LaTeX, fancyhdr, geometry, hyperref, and booktabs. Run `sh compile.sh` to build `Bouftass_Dot.pdf`. The reader PDF is included under `paper/`.
