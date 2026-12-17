"""Re-encodes the CC0 background music tracks to small 96 kbps stereo mp3s in src/assets/music/.

Usage: python -I scripts/audio/make_music.py <folder with the downloaded originals>
Needs: pip install lameenc miniaudio (a scratch venv is fine; not a project dependency).
Sources and licences are listed in src/assets/music/CREDITS.md (all CC0, OpenGameArt).
"""
import sys
from pathlib import Path

import lameenc
import miniaudio

TRACKS = {  # output name: original file (relative to the folder given)
    "title": "FantasyOrchestralTheme_1.mp3",
    "map": "adventurers_path_0.mp3",
    "scripture": "jrpg/Calm3 - Peaceful Days.ogg",
    "intro": "ethereal_0.mp3",
    "battle": "boss_battle_loop_0.mp3",
}
OUT = Path(__file__).resolve().parents[2] / "src" / "assets" / "music"

src = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
for name, rel in TRACKS.items():
    d = miniaudio.decode_file(str(src / rel), output_format=miniaudio.SampleFormat.SIGNED16,
                              nchannels=2, sample_rate=44100)
    enc = lameenc.Encoder()
    enc.set_bit_rate(96)
    enc.set_in_sample_rate(44100)
    enc.set_channels(2)
    enc.set_quality(2)
    data = enc.encode(bytes(d.samples)) + enc.flush()
    (OUT / f"{name}.mp3").write_bytes(data)
    print(name, round(len(d.samples) / 2 / 44100, 1), "s", round(len(data) / 1e6, 2), "MB")
