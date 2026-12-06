"""Extrai quadros a FPS fixo e registra o instante (s) de cada um. O original nunca é alterado."""
import subprocess, csv, pathlib, argparse
ap = argparse.ArgumentParser()
ap.add_argument("--video", default="data/raw/fumaca_original.mp4")
ap.add_argument("--fps", type=float, default=5.0)
ap.add_argument("--out", default="data/frames")
a = ap.parse_args()
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
for f in out.glob("*.jpg"): f.unlink()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", f"fps={a.fps}",
                "-q:v", "2", str(out / "V1_%05d.jpg")], check=True)
frames = sorted(out.glob("*.jpg"))
with open(out / "frames_index.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["arquivo", "video_id", "t_s"])
    for i, f in enumerate(frames):
        w.writerow([f.name, "V1", round(i / a.fps, 3)])
print(f"{len(frames)} quadros a {a.fps} fps em {out}")
