import io, wave
import numpy as np

def make_audio(text, cp=60, tone=650, volume=0.65, noise="Không"):
    # C/P is treated as target average transmitted characters per minute.
    # Timing is calibrated against actual encoded symbol duration for this generated text.
    from .morse import MORSE
    units = []
    for wi, word in enumerate(text.upper().split()):
        for ci, ch in enumerate(word):
            code = MORSE.get(ch, "")
            for si, symbol in enumerate(code):
                units.append((1 if symbol == "." else 3, True))
                if si < len(code)-1: units.append((1, False))
            if ci < len(word)-1: units.append((3, False))
        if wi < len(text.split())-1: units.append((7, False))
    if not units: return np.zeros(1, dtype=np.float32), 8000
    # Adjust unit length so total duration approximates requested C/P.
    total_units = sum(u for u, _ in units)
    target_seconds = max(len(text.replace(" ", "")) * 60 / max(1, cp), 0.5)
    dot = target_seconds / max(1, total_units)
    sr = 22050
    chunks = []
    rng = np.random.default_rng()
    for length, on in units:
        n = max(1, int(length * dot * sr))
        t = np.arange(n) / sr
        if on:
            chunk = np.sin(2*np.pi*tone*t) * volume
            fade = min(int(sr*0.005), n//2)
            if fade:
                chunk[:fade] *= np.linspace(0,1,fade)
                chunk[-fade:] *= np.linspace(1,0,fade)
        else:
            chunk = np.zeros(n)
            if noise != "Không":
                level = {"Ít":0.008, "Vừa":0.025, "Nhiều":0.06}.get(noise,0.0)
                chunk += rng.normal(0, level, n)
        chunks.append(chunk.astype(np.float32))
    return np.concatenate(chunks), sr

def export_wav(path, samples, sr):
    pcm = np.int16(np.clip(samples, -1, 1) * 32767)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr)
        f.writeframes(pcm.tobytes())

def export_mp3(path, samples, sr):
    import lameenc
    pcm = np.int16(np.clip(samples, -1, 1) * 32767).tobytes()
    enc = lameenc.Encoder()
    enc.set_bit_rate(128); enc.set_in_sample_rate(sr); enc.set_channels(1); enc.set_quality(2)
    with open(path, "wb") as f:
        f.write(enc.encode(pcm)); f.write(enc.flush())
