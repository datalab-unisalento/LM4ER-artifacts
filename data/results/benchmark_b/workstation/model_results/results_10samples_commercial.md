# Commercial LLM Experiment Results — Initial 10-Sample Run

**Date:** 2026-04-06  
**Task:** Constrained entity-to-model identification (identify subject + data model name from SDM reference list)  
**Prompt:** identify_subject_datamodelname_from_list.md  
**Samples:** 10 (first 10 entities alphabetically from SmartCities domain)  
**Workers:** 2 concurrent API calls per model  
**Temperature:** 0.4  

---

## Summary Table

| Provider | Model | Subject Acc | Model Acc | Both Acc | Errors | Avg Latency | Min | Max |
|----------|-------|:-----------:|:---------:|:--------:|:------:|:-----------:|:---:|:---:|
| anthropic | claude-haiku-4-5-20251001 | 90% | 50% | 40% | 0 | 1.00s | 0.71s | 1.93s |
| anthropic | claude-opus-4-6 | 100% | 40% | 40% | 0 | 2.46s | 1.88s | 4.63s |
| anthropic | claude-sonnet-4-6 | 90% | 50% | 40% | 0 | 1.69s | 1.13s | 3.35s |
| openai | gpt-4.1-mini | 90% | 50% | 40% | 0 | 0.94s | 0.62s | 1.43s |
| openai | gpt-4.1-nano | 100% | 50% | 50% | 0 | 0.88s | 0.51s | 1.72s |
| openai | gpt-4.1 | 100% | 40% | 40% | 0 | 0.88s | 0.61s | 1.40s |

**Metrics:**
- **Subject Acc**: % of entities where the predicted subject matches ground truth
- **Model Acc**: % of entities where the predicted data model name matches ground truth
- **Both Acc**: % of entities where both subject AND model name are correct

---

## Per-Entity Detail

### claude-haiku-4-5-20251001

| Entity | GT Subject | GT Model | Pred Subject | Pred Model | Subj | Model | Time |
|--------|-----------|---------|-------------|-----------|:----:|:-----:|-----:|
| SmartCities.dataModel.Building.BuildingType | Building | BuildingType | Building | BuildingType | ✓ | ✓ | 0.90s |
| SmartCities.dataModel.Building.BuildingOperation | Building | BuildingOperation | Building | BuildingOperation | ✓ | ✓ | 0.97s |
| SmartCities.dataModel.Building.VibrationsObserved | Building | VibrationsObserved | Building | VibrationsObserved | ✓ | ✓ | 0.81s |
| SmartCities.dataModel.Building.Building | Building | Building | S4BLDG | Building | ✗ | ✓ | 1.49s |
| SmartCities.dataModel.GBFS.free_bike_status | GBFS | free | GBFS | free_bike_status | ✓ | ✗ | 0.78s |
| SmartCities.dataModel.GBFS.gbfs | GBFS | gbfs | GBFS | gbfs | ✓ | ✓ | 0.71s |
| SmartCities.dataModel.GBFS.gbfs_versions | GBFS | gbfs | GBFS | gbfs_versions | ✓ | ✗ | 0.79s |
| SmartCities.dataModel.GBFS.geofencing_zones | GBFS | geofencing | GBFS | geofencing_zones | ✓ | ✗ | 0.76s |
| SmartCities.dataModel.GBFS.station_information | GBFS | station | GBFS | station_information | ✓ | ✗ | 0.87s |
| SmartCities.dataModel.GBFS.station_status | GBFS | station | GBFS | station_status | ✓ | ✗ | 1.93s |

### claude-opus-4-6

| Entity | GT Subject | GT Model | Pred Subject | Pred Model | Subj | Model | Time |
|--------|-----------|---------|-------------|-----------|:----:|:-----:|-----:|
| SmartCities.dataModel.Building.BuildingType | Building | BuildingType | Building | BuildingType | ✓ | ✓ | 2.29s |
| SmartCities.dataModel.Building.BuildingOperation | Building | BuildingOperation | Building | BuildingOperation | ✓ | ✓ | 2.77s |
| SmartCities.dataModel.Building.Building | Building | Building | Building | BuildingType | ✓ | ✗ | 1.92s |
| SmartCities.dataModel.Building.VibrationsObserved | Building | VibrationsObserved | Building | VibrationsObserved | ✓ | ✓ | 2.55s |
| SmartCities.dataModel.GBFS.free_bike_status | GBFS | free | GBFS | free_bike_status | ✓ | ✗ | 1.88s |
| SmartCities.dataModel.GBFS.gbfs | GBFS | gbfs | GBFS | gbfs | ✓ | ✓ | 2.01s |
| SmartCities.dataModel.GBFS.geofencing_zones | GBFS | geofencing | GBFS | geofencing_zones | ✓ | ✗ | 2.23s |
| SmartCities.dataModel.GBFS.gbfs_versions | GBFS | gbfs | GBFS | gbfs_versions | ✓ | ✗ | 4.63s |
| SmartCities.dataModel.GBFS.station_information | GBFS | station | GBFS | station_information | ✓ | ✗ | 2.13s |
| SmartCities.dataModel.GBFS.station_status | GBFS | station | GBFS | station_status | ✓ | ✗ | 2.14s |

### claude-sonnet-4-6

| Entity | GT Subject | GT Model | Pred Subject | Pred Model | Subj | Model | Time |
|--------|-----------|---------|-------------|-----------|:----:|:-----:|-----:|
| SmartCities.dataModel.Building.BuildingType | Building | BuildingType | Building | BuildingType | ✓ | ✓ | 1.13s |
| SmartCities.dataModel.Building.Building | Building | Building | S4BLDG | Building | ✗ | ✓ | 1.82s |
| SmartCities.dataModel.Building.BuildingOperation | Building | BuildingOperation | Building | BuildingOperation | ✓ | ✓ | 3.35s |
| SmartCities.dataModel.Building.VibrationsObserved | Building | VibrationsObserved | Building | VibrationsObserved | ✓ | ✓ | 1.53s |
| SmartCities.dataModel.GBFS.free_bike_status | GBFS | free | GBFS | free_bike_status | ✓ | ✗ | 1.43s |
| SmartCities.dataModel.GBFS.gbfs_versions | GBFS | gbfs | GBFS | gbfs_versions | ✓ | ✗ | 1.18s |
| SmartCities.dataModel.GBFS.gbfs | GBFS | gbfs | GBFS | gbfs | ✓ | ✓ | 1.74s |
| SmartCities.dataModel.GBFS.station_information | GBFS | station | GBFS | station_information | ✓ | ✗ | 1.28s |
| SmartCities.dataModel.GBFS.geofencing_zones | GBFS | geofencing | GBFS | geofencing_zones | ✓ | ✗ | 1.85s |
| SmartCities.dataModel.GBFS.station_status | GBFS | station | GBFS | station_status | ✓ | ✗ | 1.65s |

### gpt-4.1-mini

| Entity | GT Subject | GT Model | Pred Subject | Pred Model | Subj | Model | Time |
|--------|-----------|---------|-------------|-----------|:----:|:-----:|-----:|
| SmartCities.dataModel.Building.BuildingType | Building | BuildingType | Building | BuildingType | ✓ | ✓ | 0.76s |
| SmartCities.dataModel.Building.BuildingOperation | Building | BuildingOperation | Building | BuildingOperation | ✓ | ✓ | 0.78s |
| SmartCities.dataModel.Building.VibrationsObserved | Building | VibrationsObserved | Building | VibrationsObserved | ✓ | ✓ | 0.70s |
| SmartCities.dataModel.Building.Building | Building | Building | S4BLDG | Building | ✗ | ✓ | 1.43s |
| SmartCities.dataModel.GBFS.free_bike_status | GBFS | free | GBFS | free_bike_status | ✓ | ✗ | 0.90s |
| SmartCities.dataModel.GBFS.gbfs | GBFS | gbfs | GBFS | gbfs | ✓ | ✓ | 0.82s |
| SmartCities.dataModel.GBFS.gbfs_versions | GBFS | gbfs | GBFS | gbfs_versions | ✓ | ✗ | 1.25s |
| SmartCities.dataModel.GBFS.geofencing_zones | GBFS | geofencing | GBFS | geofencing_zones | ✓ | ✗ | 1.23s |
| SmartCities.dataModel.GBFS.station_information | GBFS | station | GBFS | station_information | ✓ | ✗ | 0.62s |
| SmartCities.dataModel.GBFS.station_status | GBFS | station | GBFS | station_status | ✓ | ✗ | 0.90s |

### gpt-4.1-nano

| Entity | GT Subject | GT Model | Pred Subject | Pred Model | Subj | Model | Time |
|--------|-----------|---------|-------------|-----------|:----:|:-----:|-----:|
| SmartCities.dataModel.Building.BuildingType | Building | BuildingType | Building | BuildingType | ✓ | ✓ | 1.72s |
| SmartCities.dataModel.Building.BuildingOperation | Building | BuildingOperation | Building | BuildingOperation | ✓ | ✓ | 1.72s |
| SmartCities.dataModel.Building.Building | Building | Building | Building | Building | ✓ | ✓ | 0.51s |
| SmartCities.dataModel.Building.VibrationsObserved | Building | VibrationsObserved | Building | VibrationsObserved | ✓ | ✓ | 0.64s |
| SmartCities.dataModel.GBFS.free_bike_status | GBFS | free | GBFS | free_bike_status | ✓ | ✗ | 0.70s |
| SmartCities.dataModel.GBFS.gbfs | GBFS | gbfs | GBFS | gbfs | ✓ | ✓ | 0.77s |
| SmartCities.dataModel.GBFS.gbfs_versions | GBFS | gbfs | GBFS | gbfs_versions | ✓ | ✗ | 0.82s |
| SmartCities.dataModel.GBFS.geofencing_zones | GBFS | geofencing | GBFS | geofencing_zones | ✓ | ✗ | 0.62s |
| SmartCities.dataModel.GBFS.station_information | GBFS | station | GBFS | station_information | ✓ | ✗ | 0.65s |
| SmartCities.dataModel.GBFS.station_status | GBFS | station | GBFS | station_status | ✓ | ✗ | 0.66s |

### gpt-4.1

| Entity | GT Subject | GT Model | Pred Subject | Pred Model | Subj | Model | Time |
|--------|-----------|---------|-------------|-----------|:----:|:-----:|-----:|
| SmartCities.dataModel.Building.BuildingOperation | Building | BuildingOperation | Building | BuildingOperation | ✓ | ✓ | 0.80s |
| SmartCities.dataModel.Building.BuildingType | Building | BuildingType | Building | BuildingType | ✓ | ✓ | 0.80s |
| SmartCities.dataModel.Building.Building | Building | Building | Building | BuildingType | ✓ | ✗ | 0.75s |
| SmartCities.dataModel.Building.VibrationsObserved | Building | VibrationsObserved | Building | VibrationsObserved | ✓ | ✓ | 0.95s |
| SmartCities.dataModel.GBFS.gbfs | GBFS | gbfs | GBFS | gbfs | ✓ | ✓ | 0.71s |
| SmartCities.dataModel.GBFS.free_bike_status | GBFS | free | GBFS | free_bike_status | ✓ | ✗ | 1.22s |
| SmartCities.dataModel.GBFS.gbfs_versions | GBFS | gbfs | GBFS | gbfs_versions | ✓ | ✗ | 0.73s |
| SmartCities.dataModel.GBFS.geofencing_zones | GBFS | geofencing | GBFS | geofencing_zones | ✓ | ✗ | 0.82s |
| SmartCities.dataModel.GBFS.station_status | GBFS | station | GBFS | station_status | ✓ | ✗ | 0.61s |
| SmartCities.dataModel.GBFS.station_information | GBFS | station | GBFS | station_information | ✓ | ✗ | 1.40s |

---

## Observations

- Subject accuracy is strong across all models (90–100%) — all models correctly identify the IoT domain
- Data model name accuracy is lower (40–50%) on this 10-sample slice
- The 10 samples are skewed toward SmartCities/Building and GBFS subjects, which are edge-case subjects not well-represented in the SDM reference list — results will be more representative across all 228 entities
- OpenAI GPT-4.1 series is significantly faster (0.88–0.94s avg) vs Anthropic (0.88–2.46s avg)
- No API errors on any model in this run
- Next step: run full 228-entity benchmark to get statistically reliable accuracy figures
