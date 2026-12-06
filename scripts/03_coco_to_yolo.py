"""Converte anotações COCO (export Roboflow) para YOLO (classe 0 = pluma).
A divisão vem de data/dataset/splits.csv (blocos temporais); o split do export é só conferido."""
import json, re, csv, pathlib, argparse
ap = argparse.ArgumentParser()
ap.add_argument("--coco", default="data/annotations_coco_roboflow")
ap.add_argument("--dataset", default="data/dataset")
a = ap.parse_args()
ds = pathlib.Path(a.dataset)
mine = {r["arquivo"]: r["split"] for r in csv.DictReader(open(ds / "splits.csv"))}
mapa = {"train": "train", "valid": "val", "test": "test"}
n = 0
escritos = set()
for sp, my in mapa.items():
    d = json.load(open(pathlib.Path(a.coco) / f"{sp}.json"))
    pluma_id = next(c["id"] for c in d["categories"] if c["name"] == "pluma")
    imgs = {i["id"]: i for i in d["images"]}
    for ann in d["annotations"]:
        if ann["category_id"] != pluma_id: continue
        i = imgs[ann["image_id"]]
        base = re.match(r"(V1_\d+)_jpg", i["file_name"]).group(1) + ".jpg"
        assert mine[base] == my, f"{base}: split do export difere do planejado"
        x, y, w, h = ann["bbox"]; W, H = i["width"], i["height"]
        xc, yc = (x + w / 2) / W, (y + h / 2) / H
        out = ds / "labels" / my / (base[:-4] + ".txt")
        modo = "a" if out in escritos else "w"; escritos.add(out)
        with open(out, modo) as fh: fh.write(f"0 {xc:.6f} {yc:.6f} {w/W:.6f} {h/H:.6f}\n")
        n += 1
print(n, "caixas escritas")
