#!/usr/bin/env python3
"""Generate original park/locker sound loops and connect them to game transitions."""
from pathlib import Path
import math
import random
import struct
import sys
import wave

RATE = 22050


def write_loop(path: Path, duration: float, generator) -> None:
    rng = random.Random(404 + sum(ord(c) for c in path.stem))
    frames = bytearray()
    for i in range(int(RATE * duration)):
        t = i / RATE
        sample = max(-1.0, min(1.0, generator(t, duration, rng)))
        frames.extend(struct.pack("<h", int(sample * 32767)))
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(frames)


def park_wind(t, duration, rng):
    fade = min(1.0, t * 5.0, (duration - t) * 5.0)
    wind = 0.11 * math.sin(2 * math.pi * 0.17 * t) + 0.055 * math.sin(2 * math.pi * 0.31 * t)
    traffic = 0.035 * math.sin(2 * math.pi * 47.0 * t) + 0.018 * math.sin(2 * math.pi * 73.0 * t)
    leaves = rng.uniform(-0.035, 0.035)
    bird = 0.0
    for start in (1.4, 5.8, 9.2, 13.6):
        local = t - start
        if 0.0 <= local <= 0.34:
            bird += 0.09 * math.sin(2 * math.pi * (1800.0 - 500.0 * local) * local) * math.sin(math.pi * local / 0.34)
    return fade * (wind + traffic + leaves + bird)


def locker_room(t, duration, rng):
    fade = min(1.0, t * 3.0, (duration - t) * 3.0)
    hum = 0.12 * math.sin(2 * math.pi * 39.0 * t) + 0.045 * math.sin(2 * math.pi * 78.0 * t)
    resonance = 0.035 * math.sin(2 * math.pi * 113.0 * t + math.sin(2 * math.pi * 0.21 * t))
    pulse_phase = t % 1.18
    heartbeat = 0.0
    if pulse_phase < 0.13:
        heartbeat = 0.11 * math.sin(2 * math.pi * 54.0 * pulse_phase) * math.exp(-18.0 * pulse_phase)
    elif 0.20 < pulse_phase < 0.30:
        q = pulse_phase - 0.20
        heartbeat = 0.055 * math.sin(2 * math.pi * 48.0 * q) * math.exp(-20.0 * q)
    air = rng.uniform(-0.012, 0.012)
    return fade * (hum + resonance + heartbeat + air)


def apply(root: Path) -> None:
    audio = root / "audio"
    audio.mkdir(parents=True, exist_ok=True)
    write_loop(audio / "park_ambience.wav", 16.0, park_wind)
    write_loop(audio / "locker_inside.wav", 8.0, locker_room)

    game_path = root / "scripts/game.gd"
    if not game_path.exists():
        raise SystemExit("scripts/game.gd is missing")
    game = game_path.read_text(encoding="utf-8")
    if "HOPPER_SOUNDSCAPE_EXPANSION_V1" in game:
        print("Soundscape transitions already applied.")
        return

    old_list = '["hum", "static", "knock", "steps", "sting", "power", "alarm", "metal", "whisper", "camera", "restroom_drip", "door_rattle", "crt_tone", "room404_hum"]'
    new_list = '["hum", "static", "knock", "steps", "sting", "power", "alarm", "metal", "whisper", "camera", "restroom_drip", "door_rattle", "crt_tone", "room404_hum", "park_ambience", "locker_inside"]'
    if game.count(old_list) != 1:
        raise SystemExit("Could not locate audio stream list")
    game = game.replace(old_list, new_list, 1)

    game = game.replace('''\tmode = "cinematic_intro"
\tending_layer.visible = false''','''\tmode = "cinematic_intro"
\t# HOPPER_SOUNDSCAPE_EXPANSION_V1: the park has its own exterior ambience.
\tif sfx_streams.has("park_ambience"):
\t\tambient_player.stream = sfx_streams["park_ambience"]
\t\tambient_player.play()
\tending_layer.visible = false''', 1)

    game = game.replace('''func _start_night(number: int, restore: bool = false) -> void:
\tplayer.camera.current = true''','''func _start_night(number: int, restore: bool = false) -> void:
\tif sfx_streams.has("hum"):
\t\tambient_player.stream = sfx_streams["hum"]
\t\tambient_player.play()
\tplayer.camera.current = true''', 1)

    game = game.replace('''\tplayer.hidden_in_locker = true
\tplayer.global_position = source.global_position''','''\tplayer.hidden_in_locker = true
\tif sfx_streams.has("locker_inside"):
\t\tambient_player.stream = sfx_streams["locker_inside"]
\t\tambient_player.play()
\tplayer.global_position = source.global_position''', 1)

    game = game.replace('''\tplayer.hidden_in_locker = false
\tplayer.visible = true''','''\tplayer.hidden_in_locker = false
\tif sfx_streams.has("hum"):
\t\tambient_player.stream = sfx_streams["hum"]
\t\tambient_player.play()
\tplayer.visible = true''', 1)

    if "HOPPER_SOUNDSCAPE_EXPANSION_V1" not in game:
        raise SystemExit("Soundscape transition marker was not inserted")
    game_path.write_text(game, encoding="utf-8")
    print("Generated seamless park and locker ambience loops and connected scene/hide transitions.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: pererabotka_soundscape_expansion.py PROJECT_DIR")
    apply(Path(sys.argv[1]))
