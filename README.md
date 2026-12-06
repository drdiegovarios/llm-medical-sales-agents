# LLM sales agents for a regulated medical consultation

Materials for three preregistered studies on LLM agents that answer prospective patients and try to close the booking of a fixed-price medical teleconsultation in Brazil.

| Study | Registration | Folder |
|---|---|---|
| 1. Cloud vs local models, direct vs orchestrated | https://osf.io/3epnj | `art1/` |
| 2. Open-weights models on one 16 GB GPU | https://osf.io/6x73j | `art2/` |
| 3. Quantization format and inference runtime | https://osf.io/e7kbd | `art3/` |

All prospective patients are synthetic personas played by an LLM simulator. No real patient conversation or personal data is included.

## Study 1 (`art1/`)

- `harness/`: files of the frozen release (git tag `artigo1-freeze-v1`, commit `b422ab6`, 4 December 2026), byte-identical to the tag: dialogue harness (`teste_dificil.py`, `teste_venda.py`), orchestration layer (`orq.py`), persona generator and persona set, second-judge batch script. The private development repository also holds production data that is not released; only the files needed to reproduce the study are published here.
- `run/`: run scripts, persona order per repetition, provenance files (dates, client and runtime versions, model hashes, seeds) and the GPU temperature log of the local run.
- `data/transcripts/`: the 1,260 conversations (`dif_f1_<config>_r<rep>.jsonl`), each with the tool log and the primary judge's scores.
- `data/second_judge/`: the 252 batches sent to the second judge (Gemini app) with the batch map (`batches/`) and its raw responses (`responses/`).
- `data/human/`: the physician's blinded ratings (`avaliacao_humana_1.csv`, analysis input) and the same ratings with his free comments in Portuguese and the failure codes assigned by a coder blind to configuration (`physician_ratings_comments.csv`). Ratings were locked on 6 December 2026, 15:00 UTC.
- `results/`: tables, figures and macros produced by `analisa.py --artigo 1`; `results/extra/`: the post hoc analyses of `analysis/extra_art1.py` and `analysis/extra_art1_texto.py` (censoring, persona groups, judge vs physician), in English and Portuguese.

Agent messages in the transcripts may contain URLs, registry numbers or payment keys invented by the models; inventing such facts is one of the failure modes the study measures. In the released transcripts and judge batches, phone numbers, Lattes CV ids and the paths of Instagram, YouTube, TikTok, Facebook and LinkedIn links are masked with X characters of the same length (for example `lattes.cnpq.br/XXXXXXXXXXXXXXXX`), so text-length estimates and the keyword coding of errors are unchanged.

## Study 2 (`art2/`)

- `harness/`: files of the frozen release used for the analysed runs (git tag `artigo2-freeze-v1.1`, commit `7609771`); it differs from `artigo2-freeze-v1` (commit `68b6f39`, used for the Qwen3 14B run) only in the handling of client errors described in the article.
- `run/`: run scripts (`roda_art23.sh` for the first run on 5 December 2026, `roda_a2_refaz.sh` and `roda_a2_v2.sh` to `roda_a2_v8.sh` for the re-runs, `guarda_a2r.sh` usage-limit guard, `liga_ventoinha.sh` fan curve), the provenance file (versions, model hashes, server settings, dated re-run log) and `logs/`: per-repetition run logs, the local runner log and the llama.cpp server log of the Gemma 4 26B-A4B run. The server log of the reasoning-on run was overwritten by the next run and is not available. Persona orders are those of `art1/run/`.
- `data/transcripts/`: the 1,050 analysed conversations (`dif_a2_<config>_r<rep>.jsonl`: `qwen14`, `gemma26`, `gemma26T` with reasoning, `gemma31`, `gptoss`) with the primary judge's scores. Quarantined runs are not released.
- `data/energy/`: per-second GPU power, memory and temperature per configuration, including the aborted Qwen3 14B reasoning-on runs (`qwen14T`, excluded from the analysis).
- `data/second_judge/`: the sample file (`amostra_art2.json`), the 30 batches sent to the second judge (Gemini app) with the batch map (`batches/`) and its raw responses (`responses/`).
- `results/en/` and `results/pt/`: tables, figures and macros produced by `analisa.py --artigo 2 --tarifa 1.5521`, `nuvem_art2.py` and `cenarios_art2.py`, in that order, and by the post hoc scripts `h2_sem_raciocinio.py`, `indice_persona_art2.py` and `custo_sensibilidade.py`.
- `analysis/`: `analisa.py` (the same file as `art3/analysis/analisa.py` and the top-level `analysis/analisa.py`), `nuvem_art2.py` (token and API cost estimate of the cloud agents of Study 1, from transcript text length) and `cenarios_art2.py` (tariff, card and local versus cloud cost scenarios); run them with the other modules of the top-level `analysis/` folder.

## Study 3 (`art3/`)

- `harness/`: the same frozen release as Study 1 (tag `artigo1-freeze-v1`), copied here so the folder stands alone.
- `run/`: run scripts (`roda_art23.sh` for the Ollama cells on 5 December 2026, `roda_a3_v2.sh` for the llama.cpp cells re-run with the whole model on the GPU on 6 December, `guarda_a3r.sh` usage-limit guard), Ollama Modelfiles, the provenance file (versions, flags, `ollama show`, hashes) and the per-repetition run logs. Persona orders are those of `art1/run/`.
- `data/transcripts/`: the 1,050 analysed conversations (`dif_a3_<cell>_r<rep>.jsonl`, four confirmatory cells and the exploratory MTP cell) with the primary judge's scores. `quarantine_offload/` holds the first llama.cpp runs (expert layers on the CPU), used only in the descriptive sensitivity analysis; the first reference cell is Study 1's `dif_f1_gemma26_orq_r*`.
- `data/energy/`: per-second GPU power, memory and temperature per cell.
- `data/second_judge/`: the sample files (`amostra_art3.json`, `amostra_art3_v2.json`), the 40 batches built from the v2 sample with the batch map (`batches/`) and the second judge's raw responses (`responses/`).
- `results/`: tables, figures and macros produced by `analisa.py --artigo 3`, `art3_extras.py` and `art3_rubrica.py`.
- `analysis/analisa.py`: the shared pipeline (the same file as the top-level `analysis/analisa.py`; for Study 3 it reads the re-run reference cell `a3_q4_cpp`); run it with the other modules of the top-level `analysis/` folder.
- `analysis/sens_a3.py`: the descriptive sensitivity analysis against the quarantined runs.

## Analysis (`analysis/`)

Python code shared by the three studies. `analisa.py --artigo 1 --dados <dir> --juiz2 <dir> --saida <dir>` reproduces `art1/results/` from `art1/data/`. `DECISOES_pipeline_pt.md` documents the pipeline decisions (in Portuguese). `rodar_sintetico.sh` runs the whole pipeline on synthetic data.

Some table files in results/ had labels and layout edited by hand after generation (numbers unchanged); rerunning analisa.py reproduces the same numbers with the original labels.

## License

Data and texts: Creative Commons Attribution 4.0 (`LICENSE-DATA`). Code: MIT (`LICENSE`).

## Contact

Diego Rios, MD. Reactiva, Teresina, Piauí, Brazil. drdiegorios@drdiegorios.com.br
