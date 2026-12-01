"""Generate fixed, scene-aligned narration locally from verified Kokoro weights.

Download the official model/voice artifacts as described in AUDIO-SOURCES.md.
No API credentials, network calls, global installation or remote model code are
used here. Voice arrays are read with NumPy's pickle loading disabled.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import onnxruntime as rt
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = Path(__file__).resolve().parents[3]
SCENES = [
    (0, 6, "AI builds pages quickly. Over time, fonts and buttons drift."),
    (6, 6, "Web Style System brings one visual language to your entire website."),
    (12, 9, "First, define your standard: brand colors, headings, body text, buttons, and tables. Review examples before approving the rules."),
    (21, 9, "Next, audit pages against that standard. Document inconsistencies, show evidence, and record what could not be inspected."),
    (30, 9, "Then, apply approved changes through shared styles and components. Preserve content and workflows, and compare rendered results."),
    (39, 8, "Release with authorization. Verify changes, document the outcome, and keep the owner in control."),
    (47, 7, "Each stage gives you a visual PDF and your AI a clear handoff."),
    (54, 6, "Start with Stage One. Explore Web Style System on GitHub."),
]
HASHES = {
    "kokoro-v1.0.onnx": "beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, default=ROOT / ".local/audio-build/models")
    parser.add_argument("--out", type=Path, default=ROOT / ".local/audio-build/voice")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    outputs = [args.out / f"scene-{i:02d}.wav" for i in range(1, 9)]
    if not args.overwrite and any(p.exists() for p in outputs):
        raise SystemExit("Existing scene audio preserved; choose a fresh output directory.")
    for name, digest in HASHES.items():
        path = args.model_dir / name
        with path.open("rb") as source:
            actual = hashlib.file_digest(source, "sha256").hexdigest()
        if actual != digest:
            raise SystemExit(f"Official artifact digest mismatch: {name}")
    voice_path = args.model_dir / "voices-v1.0.bin"
    with np.load(voice_path, allow_pickle=False) as voices:
        assert voices["af_heart"].dtype == np.float32
    options = rt.SessionOptions()
    options.intra_op_num_threads = 4
    options.inter_op_num_threads = 1
    session = rt.InferenceSession(str(args.model_dir / "kokoro-v1.0.onnx"), sess_options=options, providers=["CPUExecutionProvider"])
    kokoro = Kokoro.from_session(session, str(voice_path))
    timing = []
    for index, ((start, window, text), output) in enumerate(zip(SCENES, outputs), 1):
        speed = 1.0
        audio, rate = kokoro.create(text, voice="af_heart", speed=speed, lang="en-us")
        limit = window - 0.6
        duration = len(audio) / rate
        if duration > limit:
            speed = min(1.10, duration / limit * 1.01)
            audio, rate = kokoro.create(text, voice="af_heart", speed=speed, lang="en-us")
            duration = len(audio) / rate
        if duration > limit:
            raise SystemExit(f"Scene {index} needs shorter copy: {duration:.3f}s exceeds {limit:.3f}s.")
        sf.write(output, audio, rate, subtype="PCM_16")
        item = {"scene": index, "sceneStart": start, "sceneDuration": window, "offset": 0.3, "duration": round(duration, 6), "speed": round(speed, 6), "sampleRate": rate, "file": output.name, "text": text}
        timing.append(item)
        (args.out / "timing.json").write_text(json.dumps(timing, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(item), flush=True)
    print("All eight narration clips fit their scene windows.", flush=True)


if __name__ == "__main__":
    main()
