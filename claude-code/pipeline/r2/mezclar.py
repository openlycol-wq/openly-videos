#!/usr/bin/env python3
"""Mezcla los efectos de sonido (sonido.json) sobre el video renderizado.

Los tiempos salen de guion.json (igual que generar.py), así que si cambia el guion
los sonidos se mueven con la animación. Cada sonido se coloca por su punto de
sincronía (sync.at de SFX Kit). Salida: pista WAV separada + MP4 con sonido.
    python3 mezclar.py video-SIN-SUBTITULOS.mp4 video-SIN-SUBTITULOS-con-sonido.mp4
"""
import json, sys, subprocess, pathlib
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample

ROOT = pathlib.Path(__file__).parent
SR = 48000
g = json.loads((ROOT / "guion.json").read_text(encoding="utf-8"))
cfg = json.loads((ROOT / "sonido.json").read_text(encoding="utf-8"))
LIB = pathlib.Path(cfg["biblioteca"])
meta = {s["id"]: s for s in json.loads((LIB / "sounds.json").read_text())["sounds"]}

wpm = g.get("wpm", 165)
_tt = json.loads((ROOT / "voz/tiempos.json").read_text())
T = _tt["T"]; MAIN = _tt["MAIN"]; t = MAIN - 0.6
TOTAL = MAIN


def load(sid, rate=1.0):
    sr, x = wavfile.read(LIB / meta[sid]["file"])
    if x.dtype == np.int16: x = x / 32768.0
    elif x.dtype == np.int32: x = x / 2147483648.0   # scipy lee 24 bits como int32 alineado
    elif x.dtype == np.uint8: x = (x - 128) / 128.0
    x = x.astype(np.float64)
    if x.ndim == 1: x = np.stack([x, x], 1)
    if sr != SR: x = resample(x, int(len(x) * SR / sr))
    if rate != 1.0: x = resample(x, int(len(x) / rate))   # más rápido = más agudo (como en cinta)
    return x


mix = np.zeros((int(TOTAL * SR) + SR, 2))
log = []
for c in cfg["cues"]:
    s = meta[c["s"]]; r = c.get("r", 1.0)
    clip = load(c["s"], r) * 10 ** (c.get("g", 0) / 20)
    for k in range(c.get("n", 1)):
        at = T[c["f"]] + c["o"] + k * c.get("step", 0)
        start = at - s["sync"]["at"] / r
        i = int(round(max(0, start) * SR)); cut = int(round(max(0, -start) * SR))
        seg = clip[cut:]; j = min(len(mix), i + len(seg))
        mix[i:j] += seg[: j - i]
        log.append((round(at, 2), c["s"]))

mix = mix[: int(MAIN * SR)]  # la pantalla del guion queda en silencio
out_wav = ROOT / "sonido-SFX.wav"
tmp = ROOT / "_mix_raw.wav"
wavfile.write(tmp, SR, (mix / max(1.0, np.abs(mix).max() / 0.98)).astype(np.float32))
pre = 20 * np.log10(max(np.abs(mix).max(), 1e-9))
# volumen final: -14 LUFS, pico real -1 dB, rellenado hasta la duración total (guion en silencio)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                f"loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89:level=false,apad=whole_dur={TOTAL}",
                "-ar", str(SR), "-c:a", "pcm_s24le", str(out_wav)], check=True)
tmp.unlink()
if len(sys.argv) >= 3:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[1], "-i", str(out_wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", sys.argv[2]], check=True)
print(f"{len(log)} sonidos · pico antes de normalizar {pre:.1f} dBFS · animación {MAIN}s · total {TOTAL}s")
