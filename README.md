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

## Layout

```
code/        Ollama-based experiments (Benchmark B and the workstation runs of Benchmark A)
code_fgcs/   Experiment drivers and results for the edge devices (Benchmark A)
```

Inside `code/`:

- `LM4ER_ollama.py`, `LM4ER_ollamaLarge.py`: inference scripts for local Ollama models.
- `LM4ER_commercial.py`: runner for hosted models (requires API keys in `.env`).
- `similarity_baseline.py`: TF-IDF and dense-retrieval baselines.
- `prompts/`, `prompts_selected/`: prompt templates.
- `samples/`: SDM entity samples.
- `model_results*/`: raw result files (JSON), one folder per run batch.
  The workstation result files cover the 228-entity set. Raw results for the
  263-entity Benchmark A workstation runs are not included in this release.
- `run*.sh`, `run_*.py`: experiment drivers.

Inside `code_fgcs/`:

- `run_pi_experiments.py`, `run_beaglebone_experiments.py`, `run_jetson_comparison_experiments.py`: edge-device drivers.
- `prompts/`, `prompts_selected/`, `samples/`: prompts and samples.
- `model_results/`: edge-device result files.

## Setup

```bash
python3 -m venv venv && . venv/bin/activate
pip install -r code/requirements.txt
cp code/.env.example code/.env     # only for hosted models; fill in your own keys
```

Local runs use [Ollama](https://ollama.com). Pull each model tag with
`ollama pull <tag>` before running the scripts.

## Notes

- Result file names carry the run timestamp (`YYYYMMDD_HHMMSS`).
- API keys are not stored in this repository. `.env` files are excluded;
  `code/.env.example` lists the variables expected.
- Local virtual environments and experiment logs are not included.

## License

No license has been chosen yet. Until one is added, all rights are reserved
by the authors.
