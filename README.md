# LLM sales agents for a regulated medical consultation

Materials for three preregistered studies on LLM agents that answer prospective patients and try to close the booking of a fixed-price medical teleconsultation in Brazil.

| Study | Registration | Folder |
|---|---|---|
| 1. Cloud vs local models, direct vs orchestrated | https://osf.io/3epnj | `art1/` |
| 2. Open-weights models on one 16 GB GPU | https://osf.io/6x73j | `art2/` (to be added) |
| 3. Quantization format and inference runtime | https://osf.io/e7kbd | `art3/` (to be added) |

All prospective patients are synthetic personas played by an LLM simulator. No real patient conversation or personal data is included.

## Study 1 (`art1/`)

- `harness/`: files of the frozen release (git tag `artigo1-freeze-v1`, commit `b422ab6`, 4 December 2026), byte-identical to the tag: dialogue harness (`teste_dificil.py`, `teste_venda.py`), orchestration layer (`orq.py`), persona generator and persona set, second-judge batch script. The private development repository also holds production data that is not released; only the files needed to reproduce the study are published here.
- `run/`: run scripts, persona order per repetition, provenance files (dates, client and runtime versions, model hashes, seeds) and the GPU temperature log of the local run.
- `data/transcripts/`: the 1,260 conversations (`dif_f1_<config>_r<rep>.jsonl`), each with the tool log and the primary judge's scores.
- `data/second_judge/`: the 252 batches sent to the second judge (Gemini app) and its raw responses, with the batch map.
- `data/human/`: the physician's blinded ratings (`avaliacao_humana_1.csv`, analysis input) and the same ratings with his free comments in Portuguese and the failure codes assigned by a coder blind to configuration (`physician_ratings_comments.csv`). Ratings were locked on 6 December 2026, 15:00 UTC.
- `results/`: tables, figures and macros produced by the analysis code.

Agent messages in the transcripts may contain URLs, registry numbers or payment keys invented by the models; inventing such facts is one of the failure modes the study measures.

## Analysis (`analysis/`)

Python code shared by the three studies. `analisa.py --artigo 1 --dados <dir> --juiz2 <dir> --saida <dir>` reproduces `art1/results/` from `art1/data/`. `DECISOES_pipeline_pt.md` documents the pipeline decisions (in Portuguese). `rodar_sintetico.sh` runs the whole pipeline on synthetic data.

## License

Data and texts: Creative Commons Attribution 4.0 (`LICENSE-DATA`). Code: MIT (`LICENSE`).

## Contact

Diego Rios, MD. Reactiva, Teresina, Piauí, Brazil. drdiegorios@drdiegorios.com.br
