"""Assemble scene narration, duck original music, and mux the LinkedIn export.

Run after generate-voice.py and compose-music.py. All work is local. The silent
master is preserved; the final H.264 video stream is copied without re-encoding.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import textwrap
import wave

import numpy as np

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parents[1]
RATE = 48000
LENGTH = RATE * 60
STARTS = [0, 6, 12, 21, 30, 39, 47, 54]
ENDS = [6, 12, 21, 30, 39, 47, 54, 60]


def run(args):
    result = subprocess.run([str(a) for a in args], capture_output=True, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr.decode('utf-8', errors='replace')[-1800:])
    return result.stdout, result.stderr.decode('utf-8', errors='replace')


def read_pcm(path):
    with wave.open(str(path), 'rb') as source:
        assert source.getsampwidth() == 2 and source.getframerate() == RATE
        channels = source.getnchannels()
        audio = np.frombuffer(source.readframes(source.getnframes()), dtype='<i2').astype(np.float32) / 32768
    return audio.reshape(-1, channels)


def write_pcm(path, audio):
    assert np.max(np.abs(audio)) < 1, 'Refuse clipped working audio.'
    with wave.open(str(path), 'wb') as target:
        target.setnchannels(audio.shape[1])
        target.setsampwidth(2)
        target.setframerate(RATE)
        target.writeframes(np.round(audio * 32767).astype('<i2').tobytes())


def loudness(ffmpeg, source):
    _, log = run([ffmpeg, '-hide_banner', '-i', source, '-vn', '-af',
                  'loudnorm=I=-16:TP=-1.5:LRA=8:print_format=json',
                  '-ar', RATE, '-c:a', 'pcm_s16le', '-f', 'null', '-'])
    return json.loads(log[log.rfind('{'):log.rfind('}') + 1])


def stamp(seconds):
    milliseconds = round(seconds * 1000)
    return f'{milliseconds // 3600000:02d}:{milliseconds // 60000 % 60:02d}:{milliseconds // 1000 % 60:02d},{milliseconds % 1000:03d}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--voice-dir', type=Path, default=ROOT / '.local/audio-build/voice')
    parser.add_argument('--script', type=Path, required=True, help='Reviewed JSON list of eight {text} entries.')
    parser.add_argument('--work-dir', type=Path, default=ROOT / '.local/audio-build/mix')
    parser.add_argument('--output', type=Path, default=ROOT / 'docs/video/web-style-system-linkedin-60s.mp4')
    parser.add_argument('--audio-output', type=Path, default=PROJECT / 'public/audio/linkedin-mix.m4a')
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit('Output exists; choose a fresh path to preserve the reviewed version.')
    if args.audio_output.exists():
        raise SystemExit('Mixed audio exists; choose --audio-output with a fresh path.')
    work = args.work_dir
    work.mkdir(parents=True, exist_ok=False)
    ffmpeg = PROJECT / 'node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe'
    ffprobe = PROJECT / 'node_modules/@remotion/compositor-win32-x64-msvc/ffprobe.exe'
    if not ffmpeg.is_file():
        raise SystemExit('Use the bundled Windows media binaries or adapt their paths for your platform.')
    script = json.loads(args.script.read_text(encoding='utf-8'))
    assert len(script) == 8
    voice = np.zeros((LENGTH, 2), dtype=np.float32)
    duck = np.ones(LENGTH, dtype=np.float32)
    placements = []
    for index, (start, end) in enumerate(zip(STARTS, ENDS), 1):
        converted = work / f'scene-{index:02d}-48k.wav'
        run([ffmpeg, '-v', 'error', '-i', args.voice_dir / f'scene-{index:02d}.wav',
             '-ar', RATE, '-ac', 1, '-c:a', 'pcm_s16le', converted])
        clip = read_pcm(converted)[:, 0]
        active = np.where(np.abs(clip) > .0015)[0]
        if not len(active):
            raise ValueError(f'Scene {index} is silent.')
        clip = clip[max(0, active[0] - 1200):min(len(clip), active[-1] + 2400)]
        clip -= np.mean(clip)
        duration = len(clip) / RATE
        assert duration < end - start - .6, f'Scene {index} overlaps its next scene.'
        speech = clip[np.abs(clip) > .012]
        active_rms = float(np.sqrt(np.mean(speech ** 2)))
        gain = min(.135 / max(active_rms, .0001), .85 / max(float(np.max(np.abs(clip))), .0001))
        clip *= gain
        fade = min(240, len(clip) // 8)
        clip[:fade] *= np.linspace(0, 1, fade)
        clip[-fade:] *= np.linspace(1, 0, fade)
        offset = round((start + .3) * RATE)
        finish = offset + len(clip)
        voice[offset:finish] += clip[:, None]
        down = max(0, offset - round(.12 * RATE))
        recover = min(LENGTH, finish + round(.48 * RATE))
        duck[down:offset] = np.minimum(duck[down:offset], np.linspace(1, .35, offset - down))
        duck[offset:finish] = np.minimum(duck[offset:finish], .35)
        duck[finish:recover] = np.minimum(duck[finish:recover], np.linspace(.35, 1, recover - finish))
        placements.append({'scene': index, 'start': offset / RATE, 'end': finish / RATE,
                           'duration': duration, 'text': script[index - 1]['text'],
                           'activeRmsDbfs': 20 * float(np.log10(max(active_rms * gain, 1e-9)))})
    converted_music = work / 'music-48k.wav'
    run([ffmpeg, '-v', 'error', '-i', PROJECT / 'public/audio/music-bed.wav',
         '-ar', RATE, '-ac', 2, '-c:a', 'pcm_s16le', converted_music])
    music = read_pcm(converted_music)[:LENGTH]
    assert len(music) == LENGTH
    music_rms = float(np.sqrt(np.mean(music ** 2)))
    music *= .059 / max(music_rms, 1e-9)
    music *= duck[:, None]
    # The composer's own intro/outro envelopes remain intact.
    premix = voice + music
    peak = float(np.max(np.abs(premix)))
    if peak > .93:
        premix *= .93 / peak
    premix_path = work / 'premix.wav'
    write_pcm(premix_path, premix)
    measured = loudness(ffmpeg, premix_path)
    final_mix = work / 'linkedin-mix.wav'
    normalizer = (f'loudnorm=I=-16:TP=-1.5:LRA=8:measured_I={measured["input_i"]}'
                  f':measured_TP={measured["input_tp"]}:measured_LRA={measured["input_lra"]}'
                  f':measured_thresh={measured["input_thresh"]}:offset={measured["target_offset"]}'
                  ':linear=true:print_format=json')
    run([ffmpeg, '-v', 'error', '-i', premix_path, '-af', normalizer,
         '-ar', RATE, '-ac', 2, '-c:a', 'pcm_s16le', final_mix])
    audio_asset = args.audio_output
    run([ffmpeg, '-v', 'error', '-i', final_mix, '-c:a', 'aac', '-b:a', '192k',
         '-ar', RATE, '-movflags', '+faststart', '-f', 'mp4', audio_asset])
    silent = ROOT / 'docs/video/web-style-system-60s.mp4'
    run([ffmpeg, '-v', 'error', '-i', silent, '-i', audio_asset,
         '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy', '-t', '60',
         '-movflags', '+faststart', args.output])
    _, decode_log = run([ffmpeg, '-v', 'error', '-i', args.output,
                         '-c:v', 'rawvideo', '-c:a', 'pcm_s16le', '-f', 'null', '-'])
    assert not decode_log.strip(), decode_log
    info = json.loads(run([ffprobe, '-v', 'error', '-show_streams', '-show_format', '-of', 'json', args.output])[0])
    assert len(info['streams']) == 2 and abs(float(info['format']['duration']) - 60) < .03
    assert info['streams'][0]['nb_frames'] == '1800'
    final_levels = loudness(ffmpeg, args.output)
    subtitles = []
    for entry in placements:
        subtitles.extend([str(entry['scene']), f'{stamp(entry["start"])} --> {stamp(entry["end"] + .18)}',
                          textwrap.fill(entry['text'], width=48), ''])
    srt = args.output.with_suffix('.srt')
    srt.write_text('\n'.join(subtitles), encoding='utf-8')
    report = {'durationSeconds': 60, 'placements': placements, 'loudness': final_levels,
              'audioCodec': 'AAC', 'audioRate': 48000, 'channels': 2,
              'voice': 'Kokoro af_heart, synthetic American English',
              'music': 'Original deterministic instrumental score',
              'videoReencoded': False, 'fullDecodeErrors': 0,
              'sha256': hashlib.sha256(args.output.read_bytes()).hexdigest()}
    (work / 'audio-review.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
