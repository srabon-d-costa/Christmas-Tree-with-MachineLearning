from pathlib import Path
import wave
import numpy as np

TRACK = Path(__file__).with_name("Snowfall.wav")
HZ = 10


def analyze(path=TRACK):
    with wave.open(str(path)) as wav:
        rate = wav.getframerate()
        raw = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2")
        mono = raw.reshape(-1, wav.getnchannels()).mean(axis=1) / 32768
    n = rate // HZ
    frames = mono[:len(mono)//n*n].reshape(-1, n)
    power = abs(np.fft.rfft(frames * np.hanning(n))) ** 2
    freq = np.fft.rfftfreq(n, 1/rate)
    rms = np.sqrt((frames**2).mean(axis=1))
    features = np.column_stack([np.log(rms + 0.001)] + [
        np.log1p(power[:, (freq >= lo) & (freq < hi)].sum(axis=1))
        for lo, hi in [(30, 220), (220, 2000), (2000, 12000)]])
    # Average half a second of context, wrapping around the loop boundary.
    x = sum(np.roll(features, k, axis=0) for k in range(-2, 3)) / 5
    x = (x - x.mean(0)) / np.maximum(x.std(0), 1e-8)
    x = x.clip(-2.5, 2.5)
    # Lloyd's K-means with reproducible starting points and empty-cluster guards.
    centers = np.percentile(x, [15, 50, 85], axis=0)
    for _ in range(60):
        labels = ((x[:, None] - centers)**2).sum(2).argmin(1)
        updated = np.array([x[labels == i].mean(0) if i in labels else c
                            for i, c in enumerate(centers)])
        if np.allclose(updated, centers):
            break
        centers = updated
    order = centers[:, 0].argsort()
    states = np.eye(3)[order.argsort()[labels]]
    pulse = np.clip(rms / max(np.percentile(rms, 97), 1e-6), 0, 1)
    cues = np.column_stack((states, pulse))
    return sum(np.roll(cues, k, axis=0) for k in (-1, 0, 1)) / 3


def sample(cues, seconds):
    pos = seconds * HZ % len(cues)
    i = int(pos)
    return cues[i] + (pos-i) * (cues[(i+1) % len(cues)] - cues[i])


if __name__ == "__main__":
    data = analyze()
    print("Seconds by dominant state (frost, gold, rose):",
          np.bincount(data[:, :3].argmax(1), minlength=3) / HZ)
