import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image
import pytest
import soundfile as sf


ROOT = Path(__file__).resolve().parents[2]
CONTRACT = ROOT / "core/contracts/default-pixel-2d.contract.json"
ART = ROOT / "core/validators/validate_art.py"
AUDIO = ROOT / "core/validators/validate_audio.py"
FOUNDRY = ROOT / "core/skills/pipeline/pixel-asset-foundry/scripts"
PALETTE = json.loads(CONTRACT.read_text())["palette_hex"]
INK = tuple(bytes.fromhex(PALETTE[0][1:])) + (255,)
ACCENT = tuple(bytes.fromhex(PALETTE[8][1:])) + (255,)
RATE = 48_000


def run(script, *args, env=None):
    return subprocess.run(
        [sys.executable, "-B", str(script), *map(str, args)],
        cwd=ROOT, env=env, capture_output=True, text=True,
    )


def check(script, source, report_path, *args, ok):
    result = run(script, source, "--json-out", report_path, *args)
    assert result.returncode == (0 if ok else 1), result.stderr
    report = json.loads(report_path.read_text())
    assert report["passed"] is ok, report
    assert bool(report["errors"]) is not ok
    return report["checks"]


def art_file(tmp_path, data):
    path = tmp_path / "sprite.png"
    Image.fromarray(data).save(path)
    return path


def sprite():
    art = np.zeros((16, 16, 4), dtype=np.uint8)
    art[3:14, 4:12] = INK
    art[6:9, 6:10] = ACCENT
    return art


def tone():
    # A whole number of periods with equal endpoints and immediate attack.
    return 0.2 * np.cos(2 * np.pi * np.arange(4801) / 100)


def audio_file(tmp_path, samples):
    path = tmp_path / "clip.wav"
    sf.write(path, samples, RATE, subtype="PCM_24")
    return path


def test_normal_sprite_and_loop(tmp_path):
    report = tmp_path / "report.json"
    art = art_file(tmp_path, np.concatenate([sprite(), sprite()], axis=1))
    checks = check(ART, art, report, "--contract", CONTRACT, "--frames", 2, ok=True)
    assert checks["baseline"]["frame_bottoms_px"] == [13, 13]
    assert checks["palette"]["max_delta_e"] == 0
    sound = audio_file(tmp_path, np.column_stack([tone(), -tone()]))
    checks = check(AUDIO, sound, report, "--category", "bgm", "--loop", ok=True)
    assert checks["loop_seam"]["channel_jumps"] == [0, 0]


def test_alpha_fringe_and_fix(tmp_path):
    data = sprite()
    data[3, 4:8, 3] = [75, 127, 128, 200]
    art = art_file(tmp_path, data)
    report = tmp_path / "report.json"
    checks = check(ART, art, report, ok=False)
    assert checks["alpha_fringe"]["ratio"] == 4 / (16 * 16)

    soft_contract = tmp_path / "soft.json"
    contract = json.loads(CONTRACT.read_text())
    contract["alpha_mode"] = "soft"
    soft_contract.write_text(json.dumps(contract))
    check(ART, art, report, "--contract", soft_contract, "--fix-alpha", ok=True)
    np.testing.assert_array_equal(np.asarray(Image.open(art)), data)

    checks = check(ART, art, report, "--fix-alpha", ok=True)
    assert checks["alpha_fringe"]["pixels_fixed"] == 4
    output = np.asarray(Image.open(art))
    assert output[3, 4:8, 3].tolist() == [0, 0, 255, 255]
    assert np.all(output[3, 4:6] == 0)
    check(ART, art, report, ok=True)


def test_palette_distance_and_quantization(tmp_path):
    data = sprite()
    data[3, 4] = (0, 255, 0, 255)
    art = art_file(tmp_path, data)
    report = tmp_path / "report.json"
    checks = check(ART, art, report, ok=False)
    assert checks["palette"]["out_of_palette_ratio"] == pytest.approx(1 / 88)
    assert checks["palette"]["max_delta_e"] > 3.5
    checks = check(ART, art, report, "--fix-quantize", ok=True)
    assert checks["palette"]["pixels_quantized"] == 1
    assert np.asarray(Image.open(art))[3, 4].tolist() == [56, 183, 100, 255]
    check(ART, art, report, ok=True)


@pytest.mark.parametrize("axis", [0, 1])
def test_noninteger_edge_grid(tmp_path, axis):
    source = np.tile(np.array([INK, ACCENT], dtype=np.uint8), (1, 12, 1))
    source = np.concatenate([source] * 10, axis=0)
    if axis == 0:
        source = source.transpose(1, 0, 2)
    original = Image.fromarray(source)
    multiplier = tuple(1.5 if dim == 1 - axis else 1 for dim in range(2))
    mixed = original.resize(tuple(int(a * b) for a, b in zip(original.size, multiplier)), Image.Resampling.NEAREST)
    art = art_file(tmp_path, np.asarray(mixed))
    report = tmp_path / "report.json"
    checks = check(ART, art, report, ok=False)
    assert checks["mixel"]["frames"][0]["xy"[1 - axis]]["period_px"] == 1.5

    original.resize((original.width * 2, original.height * 2), Image.Resampling.NEAREST).save(art)
    check(ART, art, report, ok=True)


def test_baseline_jitter(tmp_path):
    reference = sprite()
    art = art_file(tmp_path, np.concatenate([reference, np.roll(reference, -3, axis=0)], axis=1))
    checks = check(ART, art, tmp_path / "report.json", "--frames", 2, ok=False)
    assert checks["baseline"]["frame_bottoms_px"] == [13, 10]
    assert checks["baseline"]["jitter_px"] == 3


def test_attack_latency_and_trim(tmp_path):
    samples = tone()
    audio = audio_file(tmp_path, np.r_[np.zeros(1200), samples])
    report = tmp_path / "report.json"
    checks = check(AUDIO, audio, report, "--category", "sfx", ok=False)
    assert checks["attack_latency"]["latency_ms"] == 25
    checks = check(AUDIO, audio, report, "--category", "sfx", "--fix-trim", ok=True)
    assert checks["attack_latency"]["trimmed_samples"] == 1200
    assert checks["attack_latency"]["latency_ms"] == 0
    decoded, rate = sf.read(audio)
    assert rate == RATE
    assert sf.info(audio).subtype == "PCM_24"
    np.testing.assert_allclose(decoded, samples, atol=2 ** -23)
    check(AUDIO, audio, report, "--category", "sfx", ok=True)


def test_loop_seam_only_fails_with_loop_flag(tmp_path):
    samples = np.column_stack([tone(), tone()])
    samples[-1, 1] = 0
    audio = audio_file(tmp_path, samples)
    report = tmp_path / "report.json"
    check(AUDIO, audio, report, "--category", "bgm", ok=True)
    checks = check(AUDIO, audio, report, "--category", "bgm", "--loop", ok=False)
    assert checks["loop_seam"]["channel_jumps"] == pytest.approx([0, 0.2], abs=1e-6)


def test_clipping_and_rms(tmp_path):
    samples = tone()
    samples[100:102] = 1
    audio = audio_file(tmp_path, samples)
    report = tmp_path / "report.json"
    checks = check(AUDIO, audio, report, "--category", "sfx", ok=False)
    assert checks["clipping"]["consecutive_clipped_pairs"] == 1
    assert checks["clipping"]["peak_dbfs"] > -1
    audio = audio_file(tmp_path, np.zeros(500))
    checks = check(AUDIO, audio, report, "--category", "bgm", ok=False)
    assert checks["rms"]["dbfs"] is None
    assert checks["clipping"]["peak_dbfs"] is None


@pytest.mark.parametrize("suffix", [".json", ".yaml"])
def test_fixture_provider_is_deterministic_and_valid(tmp_path, suffix):
    spec = tmp_path / ("spec" + suffix)
    if suffix == ".json":
        spec.write_text(json.dumps({"frame_size": [16, 12], "frames": 5, "pixel_scale": 2}))
    else:
        pytest.importorskip("yaml")
        spec.write_text("frame_size: [16, 12]\nframes: 5\npixel_scale: 2\n")
    env = os.environ.copy()
    for key in ("OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY"):
        env.pop(key, None)
    outputs = [tmp_path / "one.png", tmp_path / "two.png"]
    for output in outputs:
        result = run(FOUNDRY / "generate_asset.py", "--spec", spec, "--provider", "fixture",
                     "--out", output, env=env)
        assert result.returncode == 0, result.stderr
    assert outputs[0].read_bytes() == outputs[1].read_bytes()
    with Image.open(outputs[0]) as image:
        assert image.size == (160, 24)
    check(ART, outputs[0], tmp_path / "report.json", "--contract", CONTRACT, ok=True)
    checks = check(ART, outputs[0], tmp_path / "report.json", "--contract", CONTRACT, "--frames", 5, ok=True)
    assert checks["baseline"]["jitter_px"] == 0


def test_foundry_contract_integration_and_legacy_generation_cli(tmp_path):
    directory = tmp_path / "assets/raw/test"
    directory.mkdir(parents=True)
    raw = directory / "canonical-base.png"
    original = sprite()
    original[original[:, :, 3] == 255, :3] = (0, 255, 0)
    Image.fromarray(original).save(raw)
    options = ("--root", tmp_path, "--entity-id", "test", "--track", "B", "--size", "16x16",
               "--single-image", raw)
    process = FOUNDRY / "process_and_validate.py"
    generated = tmp_path / "assets/generated/test"
    report_path = generated / "test_qa_report.json"

    result = run(process, *options, "--contract", CONTRACT)
    assert result.returncode == 1, result.stderr
    report = json.loads(report_path.read_text())
    assert not report["art_contract"]["animations"]["default"]["passed"]
    assert not (generated / "test_atlas.png").exists()

    result = run(process, *options)
    assert result.returncode == 0, result.stderr
    assert "art_contract" not in json.loads(report_path.read_text())

    result = run(process, *options, "--contract", CONTRACT, "--fix-quantize")
    assert result.returncode == 0, result.stderr
    check(ART, generated / "test_atlas.png", tmp_path / "report.json", "--frames", 1, ok=True)

    dry_run = run(FOUNDRY / "generate_gpt_image26.py", "--root", tmp_path, "--mode", "pixel-intermediate",
                  "--entity-id", "test", "--name", "base", "--tier", "draft", "--prompt", "fox", "--dry-run")
    assert dry_run.returncode == 0, dry_run.stderr
    request = json.loads(dry_run.stdout)
    assert request["payload"]["model"] == "gpt-image-2.6-flare"
    assert Path(request["output"]) == directory / "base-v1.png"
    assert not (directory / "base-v1.png").exists()


def test_native_texture_does_not_match_fractional_grid(tmp_path):
    pixels = np.array([INK, ACCENT], dtype=np.uint8)
    texture = pixels[np.random.default_rng(10).integers(0, 2, (64, 64))]
    art = art_file(tmp_path, texture)
    check(ART, art, tmp_path / "report.json", ok=True)


def test_online_provider_requests_use_spec_model_and_emit_png(tmp_path, monkeypatch):
    import base64
    import runpy

    monkeypatch.syspath_prepend(str(FOUNDRY))
    monkeypatch.setenv("OPENAI_API_KEY", "stub")
    monkeypatch.setenv("GEMINI_API_KEY", "stub")
    adapter = runpy.run_path(str(FOUNDRY / "generate_asset.py"))
    png = art_file(tmp_path, sprite()).read_bytes()
    encoded = base64.b64encode(png).decode("ascii")
    requests = []

    def fake_request(endpoint, body, headers):
        requests.append((endpoint, json.loads(body), headers))
        if endpoint.startswith("https://api.openai.com/"):
            return {"data": [{"b64_json": encoded}]}
        return {"candidates": [{"content": {"parts": [
            {"text": "generated"},
            {"inlineData": {"mimeType": "image/png", "data": encoded}},
        ]}}]}

    main = adapter["main"]
    monkeypatch.setitem(main.__globals__, "request_json", fake_request)
    spec = tmp_path / "online.json"
    spec.write_text(json.dumps({"prompt": "A fox sprite", "model": "custom-model"}))
    for provider in ("openai", "gemini"):
        output = tmp_path / f"{provider}.png"
        assert main(["--spec", str(spec), "--out", str(output), "--provider", provider]) == 0
        assert output.read_bytes() == png
    assert requests[0][0].endswith("/images/generations")
    assert requests[0][1]["model"] == "custom-model"
    assert requests[1][0].endswith("/models/custom-model:generateContent")
    assert requests[1][1]["contents"][0]["parts"][0]["text"] == "A fox sprite"


def test_blended_edge_grid(tmp_path):
    pixels = np.array([INK, (255, 255, 255, 255)], dtype=np.uint8)
    original = Image.fromarray(np.tile(pixels, (8, 12, 1)))
    report = tmp_path / "report.json"
    blurred = original.resize((36, 8), Image.Resampling.BILINEAR)
    art = art_file(tmp_path, np.asarray(blurred))
    checks = check(ART, art, report, ok=False)
    evidence = checks["mixel"]["frames"][0]["x"]
    assert evidence["edge_source"] == "color_midpoint"
    assert evidence["period_px"] == 1.5

    original.resize((48, 8), Image.Resampling.BILINEAR).save(art)
    checks = check(ART, art, report, ok=False)
    assert checks["mixel"]["frames"][0]["x"] is None
    assert checks["palette"]["out_of_palette_pixels"] > 0
