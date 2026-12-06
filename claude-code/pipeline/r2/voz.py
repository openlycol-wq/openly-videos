#!/usr/bin/env python3
"""Pone la voz (Kokoro, voz ef_dora, gratis y local) sobre el video con efectos.
Cada frase arranca donde empieza su bloque en la animación; los efectos bajan
automáticamente cuando habla la voz (sidechain). Requiere voz/fNN.wav.
    python3 voz.py video-SIN-SUBTITULOS.mp4 video-CON-VOZ.mp4
"""
import json, subprocess, sys, pathlib
ROOT = pathlib.Path(__file__).parent
g = json.loads((ROOT / "guion.json").read_text(encoding="utf-8"))
_tt = json.loads((ROOT / "voz/tiempos.json").read_text())
T = _tt["T"]; MAIN = _tt["MAIN"]; t = MAIN - 0.6; TOTAL = MAIN

def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
ins, parts = [], []
prev_end = 0.0
for i, st in enumerate(T):
    f = str(ROOT / f"voz/f{i:02d}.wav"); d = dur(f)
    slot = (T[i + 1] if i + 1 < len(T) else t + 0.5) - st - 0.08
    tempo = min(1.18, max(1.0, d / slot))          # acelera un poco solo si no cabe
    start = max(st, prev_end + 0.08)        # nunca se pisan las frases
    prev_end = start + d / tempo
    ins += ["-i", f]
    ms = int(start * 1000)
    parts.append(f"[{i}:a]atempo={tempo:.3f},aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{i}]")
    print(f"{i:2d} inicio {start:6.2f} (guion {st:6.2f}, +{start-st:4.2f}) tempo {tempo:.2f}")
n = len(T)
fc = ";".join(parts)
fc += ";" + "".join(f"[v{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={TOTAL},loudnorm=I=-15:TP=-2[voz]"
fc += ";[voz]asplit=2[vz1][vz2]"
fc += f";[{n}:a]aresample=48000[sfx];[sfx][vz1]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=250[sfxd]"
fc += ";[sfxd]volume=-4dB[sfxq];[vz2][sfxq]amix=inputs=2:normalize=0[out]"
cmd = ["ffmpeg", "-v", "error", "-y"] + ins + ["-i", str(ROOT / "sonido-SFX.wav"), "-filter_complex", fc,
       "-map", "[out]", "-c:a", "pcm_s24le", str(ROOT / "mezcla-voz-sfx.wav")]
raw = str(ROOT / "_mezcla_raw.wav")
cmd[-1] = raw
subprocess.run(cmd, check=True)
# volumen final en dos pasadas y LINEAL (ganancia fija): así la voz nunca baja sola al final
import re as _re
m = subprocess.run(["ffmpeg", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=20:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
js = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=20:linear=true:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
      f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']},alimiter=limit=0.89:level=false")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", "48000", "-c:a", "pcm_s24le", str(ROOT / "mezcla-voz-sfx.wav")], check=True)
pathlib.Path(raw).unlink()
# pista de voz sola (para editar aparte)
subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex",
               ";".join(parts) + ";" + "".join(f"[v{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={TOTAL},loudnorm=I=-15:TP=-2[o]",
               "-map", "[o]", "-c:a", "pcm_s24le", str(ROOT / "voz-SOLA.wav")], check=True)
if len(sys.argv) >= 3:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[1], "-i", str(ROOT / "mezcla-voz-sfx.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", sys.argv[2]], check=True)
print("listo", sys.argv[2] if len(sys.argv) >= 3 else "")

# --- mezcla final en numpy (la cadena de filtros de ffmpeg perdía la voz al final) ---
import numpy as np
def _load(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "2", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
v = _load(str(ROOT / "voz-SOLA.wav")); s = _load(str(ROOT / "sonido-SFX.wav"))
n = max(len(v), len(s)); v = np.pad(v, ((0, n - len(v)), (0, 0))); s = np.pad(s, ((0, n - len(s)), (0, 0)))
lvl = np.abs(v).max(1)
win = 2400                                              # 50 ms
env = np.convolve(lvl, np.ones(win) / win, mode="same")
duck = np.where(env > 0.01, 10 ** (-8 / 20), 1.0)       # efectos 8 dB más bajos mientras habla la voz
k = np.exp(-1 / (0.12 * 48000)); g = np.empty_like(duck); acc = 1.0
for i in range(len(duck)):
    acc = duck[i] + (acc - duck[i]) * k; g[i] = acc
mu = _load(str(ROOT / "musica.m4a"))[:n]; mu = np.pad(mu, ((0, n - len(mu)), (0, 0)))
fo = int(2.5 * 48000); end = min(n, int(TOTAL * 48000)); mu[end:] = 0
mu[max(0, end - fo):end] *= np.linspace(1, 0, min(fo, end))[:, None]
mu[:int(0.3*48000)] *= np.linspace(0, 1, int(0.3*48000))[:, None]
vr = np.sqrt((v[env > 0.01] ** 2).mean()); mr = np.sqrt((mu[:end] ** 2).mean()) + 1e-9
mu *= vr / mr * 10 ** (-13 / 20)
gm = np.where(env > 0.01, 10 ** (-5 / 20), 1.0); acc = 1.0; g2 = np.empty_like(gm); k2 = np.exp(-1 / (0.35 * 48000))
for i in range(len(gm)):
    acc = gm[i] + (acc - gm[i]) * k2; g2[i] = acc
mix = v + s * 10 ** (-4 / 20) * g[:, None] + mu * g2[:, None]
mix /= max(1.0, np.abs(mix).max() / 0.95)
raw = str(ROOT / "_mezcla_raw.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "-", raw], input=mix.astype(np.float32).tobytes(), check=True)
m = subprocess.run(["ffmpeg", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=20:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
js = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=20:linear=true:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
      f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']},alimiter=limit=0.89:level=false")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", "48000", "-c:a", "pcm_s24le", str(ROOT / "mezcla-voz-sfx.wav")], check=True)
pathlib.Path(raw).unlink()
if len(sys.argv) >= 3:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sys.argv[1], "-i", str(ROOT / "mezcla-voz-sfx.wav"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", sys.argv[2]], check=True)
print("mezcla numpy lista")
