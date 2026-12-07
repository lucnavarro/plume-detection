"""Divide os quadros em treino/val/teste por blocos de tempo, com 1 s de folga entre eles.
Como é um vídeo só, sortear quadros deixaria quadros quase iguais em treino e teste."""
import csv, shutil, pathlib, argparse, yaml
ap = argparse.ArgumentParser()
ap.add_argument("--frames", default="data/frames")
ap.add_argument("--out", default="data/dataset")
ap.add_argument("--train_end", type=float, default=20.0)
ap.add_argument("--val_start", type=float, default=21.0)
ap.add_argument("--val_end", type=float, default=27.0)
ap.add_argument("--test_start", type=float, default=28.0)
a = ap.parse_args()
fr = pathlib.Path(a.frames); out = pathlib.Path(a.out)
rows = list(csv.DictReader(open(fr / "frames_index.csv")))
def split_of(t):
    if t < a.train_end: return "train"
    if a.val_start <= t < a.val_end: return "val"
    if t >= a.test_start: return "test"
    return "descartado_guarda"
for s in ("train", "val", "test"):
    (out / "images" / s).mkdir(parents=True, exist_ok=True)
    (out / "labels" / s).mkdir(parents=True, exist_ok=True)
with open(out / "splits.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["arquivo", "t_s", "split"])
    for r in rows:
        s = split_of(float(r["t_s"])); w.writerow([r["arquivo"], r["t_s"], s])
        if s != "descartado_guarda": shutil.copy(fr / r["arquivo"], out / "images" / s / r["arquivo"])
cfg = {"path": str(out.resolve()), "train": "images/train", "val": "images/val",
       "test": "images/test", "names": {0: "pluma"}}
yaml.safe_dump(cfg, open(out / "data.yaml", "w"), sort_keys=False)
for s in ("train", "val", "test", "descartado_guarda"):
    print(s, sum(1 for r in rows if split_of(float(r["t_s"])) == s))
