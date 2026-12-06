"""Build notebook.ipynb from the project's .py files so the notebook always matches the scripts."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(keepends=True)}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(keepends=True)}


def writefile(name):
    return code(f"%%writefile {name}\n" + (HERE / name).read_text())


cells = [
    md("""
# Index adaptation under noisy workload drift — SQLite experiment (BACSE202)

This notebook reproduces every number in the paper. Run it **top to bottom** (Runtime → Run all).

* Real SQLite database, real `CREATE INDEX` / `DROP INDEX`, timings with `time.perf_counter_ns()`.
* Query plans are checked with `EXPLAIN QUERY PLAN`.
* Nothing is simulated. Results from SQLite do **not** automatically generalise to PostgreSQL, MySQL or distributed databases.

**Runtime.** `QUICK = True` (3 seeds) takes roughly 40–60 minutes on a free Colab CPU.
`QUICK = False` (10 seeds, as in the paper) takes roughly 3.5–4.5 hours. Do not run other heavy work while it runs:
concurrent CPU load distorts the timings. Timings on Colab will differ from the paper's
machine, so compare *relative* differences between methods, not absolute milliseconds.
"""),
    md("## 1. Environment\nNo installation is needed: Colab already has numpy, pandas, scipy and matplotlib; `sqlite3` is in the Python standard library."),
    code("""
import sys, sqlite3, platform, os
print("Python", sys.version.split()[0], "| SQLite", sqlite3.sqlite_version, "|", platform.platform(), "| CPUs", os.cpu_count())
"""),
    md("## 2. Project files\nEach cell below writes one script of the project to disk."),
    writefile("workload_generator.py"),
    writefile("index_policy.py"),
    writefile("experiment.py"),
    writefile("analysis.py"),
    writefile("replay_cost.py"),
    writefile("hindsight_and_grid.py"),
    writefile("apsc_analysis.py"),
    writefile("experiment_pg.py"),
    writefile("v2_analysis.py"),
    writefile("verify_tables.py"),
    writefile("test_policies.py"),
    md("## 3. Sanity checks\nSustained(k=1, δ=0) must make exactly the same decisions as Immediate; online and offline CostAmortized must agree under equal estimates; the generator must be deterministic."),
    code("!python test_policies.py"),
    md("## 4. Configuration\nSet `QUICK = False` to use the paper's 10 seeds."),
    code("""
QUICK = True
SEEDS = 3 if QUICK else 10
print("seeds:", SEEDS)
"""),
    md("## 5. Query plans, selectivity and insert/update overhead"),
    code("!python experiment.py --phase plans"),
    code("!python experiment.py --phase insert"),
    md("## 6. Primary experiment: 7 workloads × 6 methods × seeds"),
    code("!python experiment.py --phase main --seeds {SEEDS}"),
    md("## 7. Ablation study"),
    code("!python experiment.py --phase ablation --seeds {SEEDS}"),
    md("## 8. Robustness: replication on fresh seeds, table size and burst frequency\nThe replication phase always uses 20 fresh seeds (100-119); it takes about 15-25 minutes."),
    code("!python experiment.py --phase replication\n!python experiment.py --phase size --seeds {SEEDS}\n!python experiment.py --phase noise --seeds {SEEDS}"),
    md("## 8b. Matched information and burst length\nCostAmortized with and without offline calibration (fairness), and bursts of fixed length 1-5 windows (burstlen)."),
    code("!python experiment.py --phase fairness --seeds {SEEDS}\n!python experiment.py --phase burstlen --seeds {SEEDS}"),
    md("## 8c. Proposed policy APSC on held-out seeds\nAPSC, its no-cost-model ablation, Immediate, Sustained, CostAmortized (β = 1 and 8) and the Regime Oracle on 11 workloads, seeds 200-209 (never used to design APSC). Predictions were written in `results/apsc_preregistration.md` before these runs; about 50-60 minutes."),
    code("!python experiment.py --phase apsc"),
    md("## 8d. Upgrade phase on SQLite: APSC-v2 and the work-function baseline\nSeeds 400-409; predictions in `results/v2_preregistration.md`. About 60 minutes."),
    code("!python experiment.py --phase v2"),
    md("## 8e. Second engine: PostgreSQL 16\nInstalls PostgreSQL in the Colab VM, starts a local server, and runs the same protocol on seeds 300-309 (about 90 minutes)."),
    code("""
!apt-get -qq install -y postgresql > /dev/null && pip -q install psycopg2-binary
import os, subprocess
PG = "/usr/lib/postgresql/" + sorted(os.listdir("/usr/lib/postgresql"))[-1] + "/bin"
os.makedirs("/var/tmp/pgidx", exist_ok=True); subprocess.run("chown postgres /var/tmp/pgidx", shell=True)
subprocess.run(f"su postgres -c '{PG}/initdb -D /var/tmp/pgidx/data -A trust -U postgres'", shell=True)
subprocess.run(f"su postgres -c \"{PG}/pg_ctl -D /var/tmp/pgidx/data -o '-p 55432 -k /var/tmp/pgidx -c shared_buffers=256MB -c max_parallel_workers_per_gather=0 -c jit=off' -l /var/tmp/pgidx/log start\"", shell=True)
"""),
    code("!python experiment_pg.py --phase plans\n!python experiment_pg.py --phase pg"),
    md("## 9. Analysis: summary tables, paired statistics, replay cost, figures\nThe replay cost re-prices each run's decisions with its seed's calibration; it is used for the ablation because measured times drift between phases (see the paper, Section 6.1)."),
    code("!python analysis.py\n!python replay_cost.py\n!python hindsight_and_grid.py main burstlen fairness\n!python apsc_analysis.py\n!python v2_analysis.py\n!python verify_tables.py > results/verified_tables.md && echo 'tables written to results/verified_tables.md'"),
    code("""
from IPython.display import Image, display
for f in ["figures/cumulative_cost.png", "figures/timeline_noisy_drift.png", "figures/ablation_tradeoff.png"]:
    if os.path.exists(f):
        display(Image(f))
"""),
    md("## 10. Export results\nDownloads `results.zip` (all CSV/JSON files and figures)."),
    code("""
!zip -qr results.zip results figures
try:
    from google.colab import files
    files.download("results.zip")
except ImportError:
    print("Not on Colab: results.zip is in", os.getcwd())
"""),
]

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                   "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
(HERE / "notebook.ipynb").write_text(json.dumps(nb, indent=1))
print("wrote notebook.ipynb with", len(cells), "cells")
