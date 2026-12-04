# LM4ER artifacts: code and data for lightweight-LLM entity resolution

Code, prompts, Smart Data Model (SDM) samples and raw experiment results for
a study of lightweight open-weight language models (LLMs) that identify the
Smart Data Model of IoT entities, with edge and fog deployment in mind.

The study reports two benchmarks:

- **Benchmark A**: 263 SDM entities, 7 domains, 21 models up to 4B
  parameters, with TF-IDF and dense-retrieval baselines. Edge validation on
  Raspberry Pi 4, BeagleBone AI-64 and Jetson AGX Orin.
- **Benchmark B**: 228 SDM entities, 25 models up to 120B parameters,
  constrained and unconstrained protocols.

The two benchmarks use different SDM snapshots and are not directly
comparable in absolute numbers. Raw results for the 263-entity workstation
runs of Benchmark A are not included in this release.

## Layout

```
code/
  benchmark_b/                 Ollama experiments (workstation, 228 entities)
    LM4ER_ollama.py            inference, local Ollama models
    LM4ER_ollamaLarge.py       inference, large models
    LM4ER_commercial.py        hosted models (needs API keys in .env)
    similarity_baseline.py     TF-IDF and dense-retrieval baselines
    fetch_sdm_descriptions.py  SDM description retrieval helper
    run.sh, runLarge.sh        experiment drivers
    downloadOllamaModels*.sh   model pulls
  benchmark_a_edge/            edge-device drivers (Raspberry Pi 4, BeagleBone AI-64, Jetson)
    run_pi_experiments.py
    run_beaglebone_experiments.py
    run_jetson_comparison_experiments.py
    earlier_versions/          earlier edge scripts, kept for reference
analysis/
  notebooks/                   result analysis notebooks
data/
  sdm_samples/
    benchmark_a_263/           SDM entities used in Benchmark A
    benchmark_b_228/           SDM entities used in Benchmark B
  results/
    benchmark_b/
      workstation/             raw results, Ollama runs and commercial runs
      early_runs_2025/         earlier runs and baseline outputs
    benchmark_a_edge/          raw results from the edge devices
prompts/
  shared/                      prompt templates used by both benchmarks
  benchmark_a/                 selected prompts, Benchmark A
  benchmark_b/                 selected prompts, Benchmark B
```

Paths in the scripts are relative to the folder each script lives in, so run
them from that folder (for example `cd code/benchmark_b && python LM4ER_ollama.py`).

## Setup

```bash
python3 -m venv venv && . venv/bin/activate
pip install -r requirements.txt
cp .env.example .env     # only for hosted models; fill in your own keys
```

Local runs use [Ollama](https://ollama.com). Pull each model tag with
`ollama pull <tag>` before running the scripts.

## Notes

- Result file names carry the run timestamp (`YYYYMMDD_HHMMSS`).
- API keys are not stored in this repository. `.env` files are excluded;
  `.env.example` lists the variables expected.
- Local virtual environments and experiment logs are not included.

## License

No license has been chosen yet. Until one is added, all rights are reserved
by the authors.
