# From Hamiltonian Cycles to FlashProve

CS 666 course project at the University of Massachusetts Amherst by Naveen, Chetan and Ali.

How can a prover convince someone that a graph contains a Hamiltonian cycle while keeping the cycle private? This repository implements Blum’s protocol on directed graphs, simulates the view of an honest verifier, and measures how communication and runtime grow with graph size and sequential repetition.

The demo also uses a two-weight sum-check example to illustrate why verifying an arithmetic result can reveal private information. The FlashProve discussion in the project is a literature study. All benchmark data here come from the local Python graph implementation.

## Quick start

Use Python 3.10 or later. The demo, unit tests and experiments use only the Python standard library. No GPU or model download is needed.

```sh
git clone https://github.com/the-crHack/COMPSCI666.git
cd COMPSCI666/hamilton
python3 demo.py
python3 -m unittest -v
```

Run all commands below from the `hamilton` directory. On Windows, you can use `py -3` in place of `python3`.

The demo prints fresh random labels, so your transcript will vary. Look for these three lines and a final `OK` from the nine unit tests.

```text
Both answers reveal [0, 1, 2, 3, 4]
False directed path | accepted strings at k=8: 1 of 256
Verified 4 saved transcripts.
```

### Play the verifier

```sh
python3 demo.py --live
```

The prover secretly relabels five vertices and commits separately to all 25 entries of the adjacency matrix. Once the commitments are fixed, type `0` or `1` and press Enter.

| Challenge | What the verifier checks | Openings | Total bytes |
|---|---|---:|---:|
| `0` | The permutation and every edge and nonedge of the relabeled graph | 25 | 1,211 |
| `1` | A directed cycle through all five vertices, including the return edge | 5 | 891 |

The live round is followed by the regular demonstration. The extraction example deliberately answers both challenges for one set of commitments. Combining the two answers reveals the witness. In an actual run, use fresh commitments for every round.

## Reproduce the experiments

The original measurements are in [hamilton/results](hamilton/results). The following commands replace files there. Use a separate clone if you want to keep your own previous runs. To inspect the recorded data and regenerate the plots without collecting new timings, skip to step 3.

### 1. Test a false graph and compare verifier views

```sh
python3 experiments.py
```

- **Exact enumeration.** The graph is the path `0 → 1 → 2 → 3 → 4` without a return edge. The prover commits to that path and tries to open its natural order as a cycle. The script checks both responses for each round and enumerates all challenge strings for 1, 2, 4, 6, 8, 10 and 12 rounds. Only the all-zero string passes. The eight-round result is an exact count of 1 out of 256 for this strategy.
- **Verifier views.** The script generates 1,000 real and 1,000 simulated views for each challenge. All 4,000 should verify. Acceptance checks the implementation. Establishing that an efficient verifier cannot distinguish the views requires a separate hiding argument.
- **Extraction and arithmetic.** The terminal shows the recovered cycle and two weight pairs that both give 10 on input `(1, 1)` modulo 17. Their unmasked first messages have different constant terms.

Inspect [exact.csv](hamilton/results/exact.csv), [views.csv](hamilton/results/views.csv) and [examples.json](hamilton/results/examples.json). The JSON file holds one transcript per source and challenge. The demo reads this file, so rerun this step if it is missing.

### 2. Benchmark sequential repetition

```sh
python3 benchmark.py
```

Allow several minutes, depending on your machine. The program prints `complete` after each graph size. Wait for `complete 160` before generating the summary.

| Setting | Values |
|---|---|
| Vertices | 5, 10, 20, 40, 80, 160 |
| Fresh sessions per size | 30 |
| Rounds per session | 128 |
| Cumulative checkpoints | 1, 8, 16, 32, 64, 128 rounds |

This gives 23,040 rounds and 1,080 measurement rows. The six checkpoints in a session reuse the same rounds. Treat them as cumulative measurements from one trial.

[timings.csv](hamilton/results/timings.csv) records commitment, response and verification times in nanoseconds, alongside the number of graph challenges, commitments, openings and bytes. [environment.txt](hamilton/results/environment.txt) records the operating system and Python version. Timings exclude network latency. Random challenges change the mix of openings and the total payload.

### 3. Rebuild the summary and figures

Only this step needs ReportLab. The commands below create an isolated environment on macOS or Linux.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-figures.txt
.venv/bin/python figures.py
```

On Windows, use `.venv\Scripts\python.exe` instead of `.venv/bin/python`. If you run the script with the bundled data, you can check the summary against the recorded values below.

The script validates the timing row count, trial coverage and byte totals. It writes [summary.csv](hamilton/results/summary.csv) with median times and quartiles in milliseconds, and creates four PDFs under `figures/`. The scaling plot uses a logarithmic time axis in milliseconds. Black shows total time and gray shows verification time.

| Vertices | Rounds | Median bytes | Median total time |
|---:|---:|---:|---:|
| 80 | 128 | 32,921,088 | 919.0365 ms |
| 160 | 128 | 130,869,888 | 3,600.4142 ms |

The median total comes from adding all three times within each trial before taking the median. These numbers describe the recorded machine. New runs will vary.

## How to read the code

| File | Start here to understand |
|---|---|
| [protocol.py](hamilton/protocol.py) | Commitment, response, verification, honest-verifier simulation and extraction |
| [demo.py](hamilton/demo.py) | Five-vertex example and interactive challenge |
| [test_protocol.py](hamilton/test_protocol.py) | All 120 relabelings, malformed openings, extraction and boundary cases |
| [experiments.py](hamilton/experiments.py) | Challenge enumeration and transcript sampling |
| [benchmark.py](hamilton/benchmark.py) | Timing loop and serialized byte counts |
| [figures.py](hamilton/figures.py) | Summary statistics and PDF figures |

## Security assumptions and limits

This is a single-process teaching implementation. It uses SHA-256 with a fresh 16-byte secret salt for each bit. Each round sends 32 bytes per commitment, a one-byte challenge, two bytes per vertex label and 16 bytes per opening. The public graph and network headers are excluded.

The theoretical bound of one half per round assumes perfect binding and a fresh fair challenge. The hash implementation relies on computational binding. Collision resistance alone does not establish hiding. The simulator in the code covers an honest verifier. The malicious-verifier rewinding argument belongs to the theoretical analysis.
