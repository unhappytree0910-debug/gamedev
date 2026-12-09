#!/usr/bin/env python3
"""Measure attack latency, clipping, RMS level and loop seams in audio assets."""

import argparse
import json
import math
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

import numpy as np
import soundfile as sf


ATTACK_THRESHOLD = 10 ** (-40 / 20)
ATTACK_LIMIT_MS = 15
PEAK_LIMIT_DBFS = -1.0
LOOP_JUMP_LIMIT = 0.02
RMS_LIMITS = {"sfx": (-28, -6), "bgm": (-32, -10)}
PCM_BITS = {"PCM_S8": 8, "PCM_U8": 8, "PCM_16": 16, "PCM_24": 24, "PCM_32": 32}


def dbfs(amplitude):
    return 20 * math.log10(amplitude) if amplitude > 0 else None


def read_audio(path):
    with sf.SoundFile(path) as audio:
        samples = audio.read(dtype="float64", always_2d=True)
        details = {name: getattr(audio, name) for name in ("samplerate", "format", "subtype", "endian")}
    if not len(samples) or not np.isfinite(samples).all():
        raise ValueError("Audio must contain finite samples")
    return samples, details


def first_attack(samples):
    audible = np.any(np.abs(samples) >= ATTACK_THRESHOLD, axis=1)
    index = int(np.argmax(audible))
    return index if audible[index] else None


def trim_audio(path, samples, details):
    with NamedTemporaryFile(dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
    try:
        sf.write(temporary, samples, **details)
        # Measure the encoded file, which may differ when using a lossy codec.
        reread, _ = read_audio(temporary)
        temporary.chmod(path.stat().st_mode & 0o777)
        temporary.replace(path)
        return reread
    finally:
        temporary.unlink(missing_ok=True)


def validate_audio(samples, details, category, *, loop=False, trimmed=0):
    errors = []
    rate = details["samplerate"]
    attack = None
    if category == "sfx":
        first = first_attack(samples)
        latency_ms = first * 1000 / rate if first is not None else None
        attack = {
            "first_sample": first, "latency_ms": latency_ms, "limit_ms": ATTACK_LIMIT_MS,
            "threshold_dbfs": -40, "trimmed_samples": trimmed,
        }
        if first is None or first * 1000 > ATTACK_LIMIT_MS * rate:
            errors.append("attack_latency: SFX does not reach -40 dBFS within 15 ms")

    peak = float(np.abs(samples).max())
    peak_dbfs = dbfs(peak)
    bits = PCM_BITS.get(details["subtype"])
    positive_rail = 1 - 2 ** (1 - bits) if bits else 1
    at_rail = (samples >= positive_rail) | (samples <= -1)
    consecutive = int(np.count_nonzero(at_rail[1:] & at_rail[:-1]))
    clipping = {
        "peak_amplitude": peak, "peak_dbfs": peak_dbfs, "limit_dbfs": PEAK_LIMIT_DBFS,
        "consecutive_clipped_pairs": consecutive,
    }
    if peak > 10 ** (PEAK_LIMIT_DBFS / 20) or consecutive:
        errors.append("clipping: peak exceeds -1 dBFS or consecutive samples reach full scale")

    # Normalize first so even finite but out-of-range float audio cannot overflow RMS.
    rms = peak * float(np.sqrt(np.mean((samples / peak) ** 2))) if peak else 0
    level = dbfs(rms)
    low, high = RMS_LIMITS[category]
    if level is None or not low <= level <= high:
        errors.append(f"rms: integrated level must be between {low} and {high} dBFS")

    seam = None
    if loop:
        with np.errstate(over="ignore"):
            jumps = np.abs(samples[-1] - samples[0])
        seam = {
            "channel_jumps": [float(jump) if np.isfinite(jump) else None for jump in jumps],
            "limit": LOOP_JUMP_LIMIT,
        }
        if np.any(jumps > LOOP_JUMP_LIMIT):
            errors.append("loop_seam: start/end amplitude jump exceeds 0.02")

    return {
        "passed": not errors, "errors": errors, "category": category,
        "sample_rate": rate, "channels": samples.shape[1], "sample_frames": len(samples),
        "checks": {
            "attack_latency": attack, "clipping": clipping,
            "rms": {"dbfs": level, "min_dbfs": low, "max_dbfs": high},
            "loop_seam": seam,
        },
    }


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("audio_file", type=Path)
    cli.add_argument("--category", required=True, choices=("sfx", "bgm"))
    cli.add_argument("--loop", action="store_true", help="Check the start/end seam on every channel")
    cli.add_argument("--fix-trim", action="store_true", help="Trim excessive leading silence from SFX in place")
    cli.add_argument("--json-out", type=Path)
    args = cli.parse_args(argv)
    if args.json_out and args.json_out.resolve() == args.audio_file.resolve():
        print("--json-out must differ from the audio file path", file=sys.stderr)
        return 1
    try:
        path = args.audio_file.resolve()
        samples, details = read_audio(path)
        trimmed = 0
        if args.fix_trim and args.category == "sfx":
            first = first_attack(samples)
            if first is not None and first * 1000 > ATTACK_LIMIT_MS * details["samplerate"]:
                samples = trim_audio(path, samples[first:], details)
                trimmed = first
        report = validate_audio(samples, details, args.category, loop=args.loop, trimmed=trimmed)
    except (OSError, ValueError, RuntimeError) as error:
        report = {"passed": False, "errors": [str(error)], "checks": {}, "category": args.category}
    report["audio_file"] = str(args.audio_file)
    output = json.dumps(report, indent=2, allow_nan=False) + "\n"
    try:
        if args.json_out:
            args.json_out.parent.mkdir(parents=True, exist_ok=True)
            args.json_out.write_text(output, encoding="utf-8")
        else:
            print(output, end="")
    except OSError as error:
        print(error, file=sys.stderr)
        return 1
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
