"""Shivaji Ep02 "Escape from Agra" — local draw-on assembly (PIL + numpy + scipy + ffmpeg).
Adapted from episodes/03-sindhudurg/build_ep03.py.
Per shot: whiteboard draw-on of ink strokes (adaptive-threshold ink -> connected components,
drawn from top-leftmost seed across each stroke, components ordered left->right/top->down),
tonal shading fades in, selective color washes in, then gentle Ken Burns / push / breeze.
Narration: audio/lineNN.mp3 (Orion TTS — locked, never re-synthesized).
Usage: /usr/bin/python3 build_ep02.py -> media/ep02-escape-from-agra.mp4 + media/poster.jpg
"""
import glob
import pathlib
import subprocess
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

H = pathlib.Path(__file__).parent
W_, H_, FPS = 1280, 720, 24
SR = 24000
PRE, POST, XF = 0.8, 1.5, 0.5
OUT = H / "render"
MEDIA = H / "media"
OUT.mkdir(exist_ok=True)
MEDIA.mkdir(exist_ok=True)
FONTFILE = (
    glob.glob("/usr/share/fonts/**/DejaVuSerif.ttf", recursive=True)
    + glob.glob("/System/Library/Fonts/Supplemental/Georgia.ttf")
)[0]


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def load_mp3_pcm(path: pathlib.Path) -> np.ndarray:
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-acodec", "pcm_f32le", "-ar", str(SR), "-ac", "1", "-"]
    )
    return np.frombuffer(raw, dtype=np.float32).copy()


def time_map(rgb: np.ndarray):
    g = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]).astype(np.float32)
    loc = ndimage.uniform_filter(g, size=15)
    ink = (g < loc - 8.0) | (g < 75.0)
    ink = ndimage.binary_dilation(ink, structure=np.ones((2, 2), dtype=bool))
    lab, n = ndimage.label(ink, structure=np.ones((3, 3), dtype=int))
    t = np.ones(g.shape, dtype=np.float32)
    if n > 0:
        slices = ndimage.find_objects(lab)
        areas = np.bincount(lab.ravel())[1:]
        cys, cxs = np.zeros(n), np.zeros(n)
        for idx, sl in enumerate(slices):
            if sl is None:
                continue
            cys[idx] = (sl[0].start + sl[0].stop) * 0.5
            cxs[idx] = (sl[1].start + sl[1].stop) * 0.5
        order = np.argsort(np.argsort(cxs / W_ + 0.6 * cys / H_ + np.random.default_rng(2).normal(0, 0.04, n)))
        start = order / max(n - 1, 1) * 0.72
        dur = 0.08 + 0.20 * np.sqrt(areas / max(areas.max(), 1))
        yy, xx = np.mgrid[0:H_, 0:W_]
        diag = (xx + yy).astype(np.float32)
        dmin = ndimage.minimum(diag, lab, np.arange(1, n + 1))
        dmax = ndimage.maximum(diag, lab, np.arange(1, n + 1))
        span = np.maximum(dmax - dmin, 1.0)
        L = lab[ink] - 1
        prog = (diag[ink] - dmin[L]) / span[L]
        t[ink] = start[L] + dur[L] * prog
        t[ink] = t[ink] / max(t[ink].max(), 1e-6)
    return ink, t


class Shot:
    def __init__(self, i: int, dur: float, motion: str):
        im = Image.open(H / f"stills/shot{i:02d}.png").convert("RGB").resize((W_, H_), Image.Resampling.LANCZOS)
        self.rgb = np.asarray(im, dtype=np.uint8)
        self.dur, self.motion, self.i = dur, motion, i
        self.ink, self.t = time_map(self.rgb)
        g = (0.299 * self.rgb[..., 0] + 0.587 * self.rgb[..., 1] + 0.114 * self.rgb[..., 2]).astype(np.float32)
        self.gray = np.stack([g, g, g], axis=-1)
        self.col = self.rgb.astype(np.float32)
        light = g > np.percentile(g, 70)
        self.paper = np.median(self.rgb[light], axis=0).astype(np.float32) if light.any() else np.float32([244, 238, 223])
        if g.mean() < 110:
            self.paper = np.float32([244, 238, 223])

    def frame(self, tt: float) -> np.ndarray:
        p = tt / self.dur
        r = ease(p / 0.45)
        drawn = (self.t <= r * 1.02)[..., None]
        base = np.broadcast_to(self.paper, self.gray.shape)
        lines = np.where(drawn & self.ink[..., None], self.gray * 0.85, base)
        shade = ease((p - 0.30) / 0.17)
        f = lines * (1 - shade) + self.gray * shade
        c = ease((p - 0.45) / 0.20)
        f = f * (1 - c) + self.col * c
        f = np.clip(f, 0, 255).astype(np.uint8)
        return self.camera(f, p, tt)

    def camera(self, f: np.ndarray, p: float, tt: float) -> np.ndarray:
        m = self.motion
        k = ease(p)
        if m == "push":
            z = 1.0 + 0.10 * k
            dx, dy = 0.0, -6.0 * k
        elif m == "breeze":
            z = 1.02 + 0.06 * k
            dx = 14.0 * (k - 0.5)
            dy = 2.0 * float(np.sin(tt * 1.6)) * (1.0 if p > 0.45 else 0.0)
        else:
            z = 1.0 + 0.07 * k
            d = 1 if self.i % 2 else -1
            dx = d * 18.0 * (k - 0.5)
            dy = -8.0 * (k - 0.5)
        cw, ch = W_ / z, H_ / z
        cx = np.clip(W_ / 2 - dx, cw / 2, W_ - cw / 2)
        cy = np.clip(H_ / 2 - dy, ch / 2, H_ - ch / 2)
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        return np.asarray(
            Image.fromarray(f).crop(box).resize((W_, H_), Image.Resampling.BILINEAR),
            dtype=np.uint8,
        )


class Card:
    def __init__(self, text: str, sub: str, dur: float, paper=(244, 238, 223)):  # RGB #F4EEDF
        self.dur = dur
        im = Image.new("RGB", (W_, H_), paper)
        d = ImageDraw.Draw(im)
        for txt, y, sz in ((text, 265, 54), (sub, 395, 36)):
            fnt = ImageFont.truetype(FONTFILE, sz)
            w = d.textlength(txt, font=fnt)
            d.text(((W_ - w) / 2, y), txt, font=fnt, fill=(58, 54, 49))  # #3A3631
        d.line([(420, 365), (860, 365)], fill=(232, 137, 47), width=4)  # #E8892F Bhagwa saffron
        self.img = np.asarray(im, dtype=np.uint8)
        self.ink, self.t = time_map(self.img)
        self.paper = np.float32(paper)

    def frame(self, tt: float) -> np.ndarray:
        r = ease(tt / (self.dur * 0.6))
        drawn = ((self.t <= r) & self.ink)[..., None]
        f = np.where(drawn, self.img, self.paper).astype(np.uint8)
        if r >= 1:
            return self.img
        return f


def main():
    clips = [load_mp3_pcm(H / f"audio/line{i:02d}.mp3") for i in range(1, 18)]
    motion = {9: "push", 14: "breeze", 16: "breeze", 17: "breeze"}
    items = [Card("Shivaji · Episode 2 · Escape from Agra", "patience, wit, and loyal friends", 5.0)]
    for i, a in enumerate(clips, 1):
        items.append(Shot(i, PRE + len(a) / SR + POST, motion.get(i, "kb")))
    items.append(Card("Escape from Agra — Back to the Sahyadris", "Shivaji · Episode 2 · The End", 6.0))

    st, t0 = [], 0.0
    for it in items:
        st.append(t0)
        t0 += it.dur - XF
    total = t0 + XF
    nf = int(round(total * FPS))

    audio = np.zeros(int(total * SR) + SR, dtype=np.float32)
    for k, a in enumerate(clips, 1):
        s = int((st[k] + PRE) * SR)
        audio[s:s + len(a)] += a
    peak = float(np.abs(audio).max())
    if peak > 0:
        audio *= 0.89 / peak
    pcm16 = np.clip(audio[:int(total * SR)] * 32767.0, -32768, 32767).astype(np.int16)
    wav_path = OUT / "narration_mix.wav"
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm16.tobytes())

    mp4_out = MEDIA / "ep02-escape-from-agra.mp4"
    ff = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", str(FPS), "-i", "-",
            "-i", str(wav_path),
            "-c:v", "libx264", "-preset", "medium", "-b:v", "1500k", "-maxrate", "2000k", "-bufsize", "3000k",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart", "-shortest", str(mp4_out),
        ],
        stdin=subprocess.PIPE,
    )
    for n in range(nf):
        T = n / FPS
        act = [(k, it) for k, it in enumerate(items) if st[k] <= T < st[k] + it.dur]
        fr = None
        for k, it in act:
            f = it.frame(T - st[k]).astype(np.float32)
            if fr is None:
                fr = f
            else:
                a = ease((T - st[k]) / XF)
                fr = fr * (1 - a) + f * a
        if fr is None:
            fr = items[-1].frame(items[-1].dur).astype(np.float32)
        ff.stdin.write(fr.astype(np.uint8).tobytes())
    ff.stdin.close()
    rc = ff.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg exited with {rc}")

    Image.open(H / "stills/shot16.png").convert("RGB").resize((W_, H_), Image.Resampling.LANCZOS).save(
        MEDIA / "poster.jpg", quality=88
    )
    print(f"built {mp4_out} ({total:.2f}s, {nf} frames)")


if __name__ == "__main__":
    main()
