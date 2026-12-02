# Narration and music sources

This explainer uses repository-authored narration and an original instrumental bed. It does not use a cloned personal voice, a commercial stock recording or a named artist/song imitation. No provider credentials or account/session material belongs in this repository.

## Narration

- Engine: [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx), version **0.6.1**, MIT-licensed runtime.
- Model: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), v1.0, Apache-2.0-licensed weights; the model card identifies its training and contributor acknowledgements.
- Exported model and voice data: the runtime maintainer's [official model-files-v1.1 release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.1).
- Voice: **af_heart**, an American English synthetic preset. It is not a recording or clone of the maintainer or another selected real person.
- Audio generation runs locally on CPU. Each scene is synthesized separately and measured against its window; timing metadata records the actual text and generation speed. No voice API or cloud upload is used.
- The voice archive is NPZ data despite its `.bin` filename. It is read with NumPy pickle loading disabled. Model and voice files are verified against the release's published SHA-256 digests before inference.

| Official artifact | Published SHA-256 |
| --- | --- |
| `kokoro-v1.0.onnx` | `beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a` |
| `voices-v1.0.bin` | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` |

The optional audio environment uses pinned packages in [`tools/video/requirements-audio.txt`](../../tools/video/requirements-audio.txt), separately from the skill and PDF-build dependencies. ONNX Runtime, NumPy, SoundFile, phonemizer, eSpeak NG and their loaders retain their own upstream licenses. Their executable libraries and pretrained model files are not distributed inside this repository.

## Original music

**A Shared Visual Language** is an original repository-authored instrumental composition and synthesis, using gentle plucked keys, warm sustained harmony and a restrained 92 BPM pulse. The composition and generator follow the repository's MIT license. No third-party music recording, musical sample, pretrained music model or stock track was used.

The deterministic generator is [`tools/video/scripts/compose-music.py`](../../tools/video/scripts/compose-music.py), with seed `6112026`. Its unprocessed 60-second stereo 44.1 kHz PCM master, `tools/video/public/audio/music-bed.wav`, has SHA-256:

```text
ddc8e2d03e4365624a17c34acc20ac45f81484914165d4836b33a4fb07d1a70f
```

The delivery mix may normalize, duck and fade this master beneath the narration. Check the final audio verification record for actual delivery levels and files; a source hash is not evidence of listening quality.

## Recreate the narration

From the repository root, make a new isolated Python 3.12 environment, then install the pinned audio requirements from official PyPI wheels:

```sh
python -m venv .local/audio-build/venv
# Activate that environment using your shell's command, then:
python -m pip install --only-binary=:all: --index-url https://pypi.org/simple -r tools/video/requirements-audio.txt
```

Download the two artifacts from the linked official release into `.local/audio-build/models/`. Keep the downloaded files outside version control. Then run:

```sh
python tools/video/scripts/generate-voice.py
```

The helper verifies artifact hashes, preserves existing scene files by default, and writes eight measured WAV clips plus a timing ledger under `.local/audio-build/voice/`. Choose a fresh `--out` directory for another take. The script's timing guard requires a 0.3-second entrance and at least a 0.3-second scene-ending margin, without generation speeds above 1.10. Review the actual audio and final mix before publishing.

## Narration content check

The eight source clips were independently transcribed locally using [faster-whisper](https://github.com/SYSTRAN/faster-whisper) 1.2.1 and the official [Systran base.en conversion](https://huggingface.co/Systran/faster-whisper-base.en), pinned to revision `3d3d5dee26484f91867d81cb899cfcf72b96be6c`. This checker is an optional QA tool, not a narration build dependency, and receives decoded local audio arrays without uploading them. All intended words were recovered, including AI, PDF, GitHub and Stage One. Raw and speech-filtered passes differed in their interpretation of quiet tails; those low-confidence recognizer additions are retained in the ignored working evidence rather than reported as actual extra narration. Speech recognition supports the content check but does not establish subjective voice quality or replace listening to the delivery mix.

The actual encoded LinkedIn delivery MP4 was also checked after the narration and music were mixed. All eight scene extracts recovered the intended spoken wording with zero token differences after normalizing punctuation, hyphenation and “One”/“1”. This final-mix pass produced none of the quiet-tail additions seen in the source-only check. Its ignored report records the delivery file's SHA-256 so this result is tied to that export. This remains an automated content/intelligibility check rather than a human listening review.
