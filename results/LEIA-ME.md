# Resultados brutos

Copie para cá os arquivos gerados pelos notebooks no seu Google Drive (`MyDrive/projeto_pluma/outputs/`):

| Origem no Drive | Destino aqui | Gerado por |
|---|---|---|
| `yolo_runs/v1_yolov8n/run_info.json`, `results.csv`, `pred_test.csv`, `weights/best.pt` (cerca de 6 MB) | `results/yolo/` | `02_treino_yolo.ipynb` |
| `sam_v1/atributos.csv`, `atributos_tempo.png`, `run_info.json` e algumas imagens de `overlays/` | `results/sam/` | `03_sam_atributos.ipynb` |
| `temporal_v1/` (CSVs, `temporal.png`, `espessura_x.png`, `run_info.json`) | `results/temporal/` | `04_temporal.ipynb` |
| `era5_v1/` (CSV, `era5_compatibilidade.png`, `run_info.json`, o `.nc`) | `results/era5/` | `05_era5.ipynb` |
| `superres_v1/` (`resumo_superres.csv`, CSVs por quadro, recortes `.png`, `run_info.json`) | `results/superres/` | `06_superres.ipynb` |

Não suba o vídeo, os quadros, `sam_b.pt` nem `RealESRGAN_x4plus.pth` (já estão no `.gitignore`).
