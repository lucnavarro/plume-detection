"""Monta pluma_yolo.zip (imagens + rótulos + splits) para enviar ao Google Drive e usar nos notebooks.
Pré-requisito: scripts 01, 02 e 03 já executados (precisa de data/dataset/images e data/dataset/labels)."""
import pathlib, shutil, argparse
ap = argparse.ArgumentParser()
ap.add_argument("--dataset", default="data/dataset")
ap.add_argument("--out", default="pluma_yolo")
a = ap.parse_args()
ds = pathlib.Path(a.dataset); out = pathlib.Path(a.out)
shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
for s in ("train", "val", "test"):
    imgs = sorted((ds / "images" / s).glob("*.jpg")); labs = sorted((ds / "labels" / s).glob("*.txt"))
    assert len(imgs) == len(labs) and len(imgs) > 0, f"{s}: {len(imgs)} imagens x {len(labs)} rótulos"
    assert [i.stem for i in imgs] == [l.stem for l in labs], f"{s}: nomes de imagens e rótulos não batem"
shutil.copytree(ds / "images", out / "images"); shutil.copytree(ds / "labels", out / "labels")
shutil.copy(ds / "splits.csv", out / "splits.csv"); shutil.copy("metadata/videos.csv", out / "videos.csv")
(out / "data.yaml").write_text("path: .\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n  0: pluma\n")
shutil.make_archive(a.out, "zip", ".", a.out)
print("criado", a.out + ".zip")
