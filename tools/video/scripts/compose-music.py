"""Compose an original, restrained 60-second instrumental bed from synthesis.

No recordings, sample libraries, third-party songs, or generative music services
are used. The authored score and synthesis code use this repository's MIT license.
The generated WAV is intentionally un-ducked; mix it beneath the narration.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import wave

import numpy as np


SAMPLE_RATE = 44_100
DURATION = 60
BPM = 92
SEED = 6112026
BEAT = 60 / BPM
BAR = 4 * BEAT

# Original voicings and note ordering. Extended chords keep the bed open and warm.
CHORDS = {
    "Cmaj9": (36, (52, 55, 59, 62, 64)),
    "Am9": (33, (52, 55, 59, 60, 64)),
    "Fmaj9": (41, (53, 57, 60, 64, 67)),
    "G6": (43, (55, 59, 62, 64, 67)),
    "Dm9": (38, (53, 57, 60, 64, 69)),
    "C6": (36, (52, 55, 57, 60, 64)),
}
PROGRESSION = (
    "Cmaj9", "Cmaj9", "Am9", "Am9", "Fmaj9", "Fmaj9", "G6", "G6",
    "Cmaj9", "Cmaj9", "Am9", "Am9", "Fmaj9", "Fmaj9", "Dm9", "G6",
    "Am9", "Fmaj9", "Dm9", "G6", "Cmaj9", "C6",
)


def hz(midi: int) -> float:
    return 440 * 2 ** ((midi - 69) / 12)


def pan(signal: np.ndarray, position: float) -> np.ndarray:
    """Equal-power placement without a wide, distracting stereo image."""
    angle = (position + 1) * np.pi / 4
    return np.column_stack((signal * np.cos(angle), signal * np.sin(angle)))


def add(destination: np.ndarray, signal: np.ndarray, second: float, gain=1.0):
    offset = max(0, round(second * SAMPLE_RATE))
    length = min(len(signal), len(destination) - offset)
    if length > 0:
        destination[offset:offset + length] += signal[:length] * gain


def felt_key(midi: int, seconds: float, velocity: float, rng) -> np.ndarray:
    """Soft additive, slightly inharmonic string with a felted hammer attack."""
    t = np.arange(round(seconds * SAMPLE_RATE), dtype=np.float64) / SAMPLE_RATE
    frequency = hz(midi)
    result = np.zeros_like(t)
    # The lower partials ring, while upper strings lose energy quickly.
    for harmonic in range(1, 9):
        inharmonic = harmonic * np.sqrt(1 + 0.00010 * harmonic ** 2)
        decay = 2.65 / (harmonic ** 0.58) * (230 / frequency) ** 0.12
        amplitude = harmonic ** -1.65
        phase = rng.uniform(-.08, .08)
        main = np.sin(2 * np.pi * frequency * inharmonic * t + phase)
        paired = np.sin(2 * np.pi * frequency * inharmonic * 1.0017 * t - phase)
        result += amplitude * (.82 * main + .18 * paired) * np.exp(-t / decay)
    attack = 1 - np.exp(-t / .014)
    # A small, mellow mechanical transient adds a natural beginning, not a click.
    noise = rng.normal(0, 1, len(t))
    noise = np.convolve(noise, np.ones(7) / 7, mode="same")
    result = result * attack + noise * .012 * np.exp(-t / .024) * attack
    result *= np.minimum(1, (seconds - t) / .10).clip(0, 1)
    return result * velocity


def pad(midi: int, seconds: float, phase: float) -> np.ndarray:
    t = np.arange(round(seconds * SAMPLE_RATE), dtype=np.float64) / SAMPLE_RATE
    frequency = hz(midi)
    attack = (1 - np.exp(-t / .52)) ** 2
    release = np.minimum(1, (seconds - t) / 1.5).clip(0, 1) ** 1.4
    breath = .94 + .06 * np.sin(2 * np.pi * .19 * t + phase)
    result = np.zeros_like(t)
    # Sine-heavy, detuned voices make a soft pad rather than a bright lead.
    for detune, weight in ((.9987, .27), (1, .46), (1.0012, .27)):
        result += weight * (
            np.sin(2 * np.pi * frequency * detune * t + phase)
            + .18 * np.sin(2 * np.pi * frequency * 2 * detune * t + phase * .6)
            + .035 * np.sin(2 * np.pi * frequency * 3 * detune * t)
        )
    return result * attack * release * breath


def bass(midi: int, seconds=3.4) -> np.ndarray:
    t = np.arange(round(seconds * SAMPLE_RATE), dtype=np.float64) / SAMPLE_RATE
    f = hz(midi)
    result = np.sin(2 * np.pi * f * t) + .32 * np.sin(2 * np.pi * 2 * f * t)
    envelope = (1 - np.exp(-t / .04)) * np.exp(-t / 1.25)
    envelope *= np.minimum(1, (seconds - t) / .25).clip(0, 1)
    return result * envelope


def pulse() -> np.ndarray:
    t = np.arange(round(.22 * SAMPLE_RATE), dtype=np.float64) / SAMPLE_RATE
    # Quiet low drum, with a rounded attack and no sharp sub-bass impact.
    phase = 2 * np.pi * (48 * t + 28 * .027 * (1 - np.exp(-t / .027)))
    return np.sin(phase) * (1 - np.exp(-t / .006)) * np.exp(-t / .053)


def brush(rng) -> np.ndarray:
    t = np.arange(round(.065 * SAMPLE_RATE), dtype=np.float64) / SAMPLE_RATE
    noise = rng.normal(0, 1, len(t))
    mellow = np.convolve(noise, np.ones(4) / 4, mode="same")
    low = np.convolve(noise, np.ones(30) / 30, mode="same")
    envelope = (1 - np.exp(-t / .004)) * np.exp(-t / .018)
    return (mellow - low) * envelope


def compose() -> tuple[np.ndarray, dict]:
    rng = np.random.default_rng(SEED)
    count = DURATION * SAMPLE_RATE
    keys = np.zeros((count, 2), np.float64)
    pads = np.zeros_like(keys)
    rhythm = np.zeros_like(keys)
    key_events = 0

    for index, chord_name in enumerate(PROGRESSION):
        start = index * BAR
        root, notes = CHORDS[chord_name]
        # Two-bar pad phrases overlap softly across each harmonic movement.
        if index % 2 == 0 or index >= 16:
            hold = 2 * BAR + 1.6 if index < 16 else BAR + 1.6
            for j, note in enumerate(notes[:4]):
                add(pads, pan(pad(note, hold, rng.uniform(0, 6.28)), (j - 1.5) / 5), start, .013)

        # A sparse, independently authored keyboard pattern leaves room for speech.
        pattern = ((0, 0), (1.5, 2), (2.75, 4)) if index % 2 == 0 else ((.35, 1), (2, 3))
        if index == 0:
            pattern = ((.35, 0), (2.25, 3))
        for beat_offset, note_index in pattern:
            timing = start + beat_offset * BEAT + rng.uniform(-.011, .011)
            velocity = .061 * rng.uniform(.91, 1.08)
            if index >= 20:
                velocity *= .82
            position = (-.20, .13, .25, -.12, .07)[note_index]
            add(keys, pan(felt_key(notes[note_index], 3.5, velocity, rng), position), timing)
            key_events += 1

        # Restrained bass and pulse begin after the opening hook.
        if index >= 2 and index < 20:
            add(rhythm, pan(bass(root), 0), start + .04, .026)
            for beat_offset in (0, 2):
                add(rhythm, pan(pulse(), 0), start + beat_offset * BEAT, .018)
            for beat_offset, position in ((1, -.22), (3, .22)):
                add(rhythm, pan(brush(rng), position), start + beat_offset * BEAT + .015, .007)

    # A soft final tonic, voiced upward, closes naturally under the call to action.
    ending = 21 * BAR
    for j, note in enumerate((48, 55, 60, 64, 67)):
        add(keys, pan(felt_key(note, 5.2, .045, rng), (j - 2) / 8), ending + .055 * j)
    add(rhythm, pan(bass(36, 4.0), 0), ending, .020)
    dry = keys + pads + rhythm

    # Broad early reflections and a diffuse tail, without periodic slap echoes.
    room = np.zeros_like(dry)
    for delay, gain, swap in (
        (.043, .14, False), (.079, .12, True), (.131, .09, False),
        (.197, .072, True), (.283, .056, False), (.397, .042, True),
        (.563, .033, False), (.719, .025, True), (.937, .018, False),
        (1.173, .013, True), (1.467, .008, False), (1.831, .004, True),
    ):
        offset = round(delay * SAMPLE_RATE)
        reflected = dry[:-offset, ::-1] if swap else dry[:-offset]
        room[offset:] += reflected * gain
    result = np.tanh((dry + room) * 1.13) / 1.13
    timeline = np.arange(count) / SAMPLE_RATE
    fade_in = np.sin(np.minimum(timeline / 1.35, 1) * np.pi / 2) ** 2
    fade_out = np.sin(np.minimum((DURATION - timeline) / 2.35, 1) * np.pi / 2).clip(0, 1) ** 2
    result *= (fade_in * fade_out)[:, None]
    result -= result.mean(axis=0)
    # Normalize to -6 dBFS sample peak. Root's mix applies speech ducking/loudness.
    result *= (10 ** (-6 / 20)) / np.max(np.abs(result))
    assert np.isfinite(result).all()
    report = {
        "title": "A Shared Visual Language",
        "authorship": "Original synthesized score and sound design authored for Web Style System; no external recordings or samples.",
        "license": "MIT (repository-authored composition and generator)",
        "durationSeconds": DURATION,
        "sampleRate": SAMPLE_RATE,
        "channels": 2,
        "bitsPerSample": 16,
        "bpm": BPM,
        "seed": SEED,
        "progression": list(PROGRESSION),
        "keyEvents": key_events + 5,
        "samplePeakDbFS": float(20 * np.log10(np.max(np.abs(result)))),
        "rmsDbFS": float(20 * np.log10(np.sqrt(np.mean(result ** 2)))),
        "stereoCorrelation": float(np.corrcoef(result.T)[0, 1]),
        "clippedSamples": int(np.count_nonzero(np.abs(result) >= 1)),
        "audition": "Signal and timing verified; no claim of human/headphone listening.",
    }
    return result, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1] / "public/audio/music-bed.wav")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    if args.output.exists() and not args.overwrite:
        raise SystemExit("Refusing to replace existing music; use --overwrite deliberately.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    samples, report = compose()
    rng = np.random.default_rng(SEED + 1)
    dither = (rng.random(samples.shape) - rng.random(samples.shape)) / 65_536
    pcm = np.rint(np.clip(samples + dither, -1, 1) * 32767).astype("<i2")
    with wave.open(str(args.output), "wb") as output:
        output.setnchannels(2)
        output.setsampwidth(2)
        output.setframerate(SAMPLE_RATE)
        output.writeframes(pcm.tobytes())
    report["sizeBytes"] = args.output.stat().st_size
    report["sha256"] = hashlib.sha256(args.output.read_bytes()).hexdigest()
    root = Path(__file__).resolve().parents[3]
    info_path = root / ".local/audio-build/music-info.json"
    info_path.parent.mkdir(parents=True, exist_ok=True)
    info_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
