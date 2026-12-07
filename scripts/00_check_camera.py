"""Mede quanto o fundo (o telhado) se mexe ao longo do vídeo, pra ver se a câmera é fixa."""
import cv2, numpy as np, sys
video = sys.argv[1] if len(sys.argv) > 1 else "data/raw/fumaca_original.mp4"
cap = cv2.VideoCapture(video); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
def gray(i):
    cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = cap.read(); return cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
g0 = gray(0); H, W = g0.shape
roi = (slice(int(H*.55), H), slice(0, int(W*.45)))  # telhado, que não se mexe
ref = np.float32(g0[roi]); worst = 0
for i in range(0, n, 60):
    (dx, dy), _ = cv2.phaseCorrelate(ref, np.float32(gray(i)[roi]))
    worst = max(worst, abs(dx), abs(dy)); print(f"frame {i:4d}: dx={dx:+.2f}px dy={dy:+.2f}px")
print(f"deriva máxima: {worst:.2f} px (largura do quadro: {W} px)")
