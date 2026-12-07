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
comparable in absolute numbers.

Benchmark A: the 263 input entities, the prompts and the workstation driver
are included, so the workstation runs can be repeated with Ollama. The raw
outputs of the original 263-entity workstation runs are not included; the
edge-device outputs are (`data/results/benchmark_a_edge/`).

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
  benchmark_a_workstation/     Ollama driver for Benchmark A (263 entities, 21 models)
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

## Reproducing Benchmark A on a workstation

```bash
cd code/benchmark_a_workstation
python LM4ER_ollama_benchmark_a.py                       # 21 models x 263 entities
python LM4ER_ollama_benchmark_a.py --models qwen2.5:0.5b --limit 2 --output-dir /tmp/test   # quick check
```

Pull each model tag first (`ollama pull <tag>`). Outputs go to
`data/results/benchmark_a/workstation/model_results/` unless `--output-dir` is given.
Outputs of the original runs are not in this release, so reruns can differ from the paper.

## Prompts

| File | Used for | Where |
|---|---|---|
| `prompts/benchmark_a/identify_subject_datamodelname_from_list.md` | Constrained classification, Benchmark A (Listing "Constrained SDM Classification Prompt") | paper |
| `prompts/benchmark_a/infer_datamodelname.md` | Unconstrained classification, Benchmark A (Listing "Unconstrained DM Inference Prompt") | paper |
| `prompts/benchmark_a/subject_datamodelnames.md` | Subject and DM list injected into the constrained prompt, Benchmark A (263 DMs) | paper |
| `prompts/benchmark_b/identify_subject_datamodelname_from_list.md` | Constrained classification, Benchmark B (identical to the Benchmark A file) | paper |
| `prompts/benchmark_b/infer_datamodelname.md` | Unconstrained classification with three synonyms, Benchmark B | paper |
| `prompts/benchmark_b/subject_datamodelnames.md` | Subject and DM list injected into the constrained prompt, Benchmark B (216 pairs) | paper |
| `prompts/shared/subject_datamodelnames_list*.json`, `sdm_official_repos.json` | Catalogue and repository metadata used by `fetch_sdm_descriptions.py` and the scripts | paper (data) |
| `prompts/shared/prompt1_explain.md`, `prompt2.0.md`, `prompt2.1.md`, `prompt_noExplianPersona.md`, `prompt_datamodenames.md`, `few_shot_examples*.md` | Earlier prompt variants (Nov 2025 runs in `data/results/benchmark_b/early_runs_2025/`) | not in the paper |
| `prompts/benchmark_a/translate_entity_to_*.md`, `prompts/benchmark_b/translate_entity_to_*.md` | Entity translation prompts, not used by any script or reported result | not in the paper |

The paper's two prompt listings are the constrained and unconstrained prompts
of Benchmark A. The Benchmark B unconstrained prompt is the synonym variant
in `prompts/benchmark_b/infer_datamodelname.md`.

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

## Citation

The article that uses these artifacts is on arXiv:
[arXiv:2612.07299](https://arxiv.org/abs/2612.07299), DOI
[10.48550/arXiv.2612.07299](https://doi.org/10.48550/arXiv.2612.07299).

## Archive

Snapshot of this repository, archived on Zenodo: [10.5281/zenodo.24943006](https://doi.org/10.5281/zenodo.24943006)
(commit 7592d3e).

## License

- **Code** (`code/`, `analysis/`, and the scripts in the root): MIT License, see `LICENSE`.
- **Data and results** (`data/results/`, derived tables and prompts): Creative Commons Attribution 4.0 International (CC BY 4.0), see `LICENSE-DATA.txt`.
- **SDM samples** (`data/sdm_samples/`): these are copies of Smart Data Models and keep the licences of the Smart Data Models repository (https://github.com/smart-data-models). Check the licence file of each model before reuse.
