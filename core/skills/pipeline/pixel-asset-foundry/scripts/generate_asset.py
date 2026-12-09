#!/usr/bin/env python3
"""Generate a PNG from an asset specification or the legacy OpenAI CLI."""

import argparse
import base64
import binascii
from io import BytesIO
import json
import mimetypes
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import uuid4

from foundry_paths import phaser_public, slug, within, write_atomic

OPENAI_API = "https://api.openai.com/v1/images"
GEMINI_API = "https://generativelanguage.googleapis.com/v1beta/models"
SUNBURST = "gpt-image-2.6-sunburst"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def legacy_options(argv):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--provider", required=True, choices=("openai",))
    cli.add_argument("--root", type=Path, default=Path.cwd())
    cli.add_argument("--mode", choices=("pixel-intermediate", "hq-direct"), required=True)
    cli.add_argument("--name", required=True, help="Asset name, such as base, walk or title-art")
    cli.add_argument("--entity-id", help="Required for pixel-intermediate")
    cli.add_argument("--version", type=int, default=1)
    prompt = cli.add_mutually_exclusive_group(required=True)
    prompt.add_argument("--prompt")
    prompt.add_argument("--prompt-file", type=Path)
    cli.add_argument("--tier", choices=("draft", "prod"))
    cli.add_argument("--quality", choices=("high", "max"), help="For hq-direct. max requires API support.")
    cli.add_argument("--size", help="Image API output size. Defaults to 1024x1024 for pixel and auto for HQ.")
    cli.add_argument("--transparent", action="store_true")
    cli.add_argument("--reference", action="append", type=Path, default=[])
    cli.add_argument("--out", type=Path, help="Project-relative output directory for hq-direct")
    cli.add_argument("--targets", nargs="+", choices=("godot", "phaser4"), default=["godot"])
    cli.add_argument("--dry-run", action="store_true")
    return cli.parse_args(argv)


def request_spec(args):
    root = args.root.resolve()
    if args.version < 1:
        raise ValueError("version must be positive")
    prompt = args.prompt_file.read_text(encoding="utf-8") if args.prompt_file else args.prompt
    if not prompt.strip():
        raise ValueError("prompt is empty")
    name = slug(args.name)
    references = [path.resolve() for path in args.reference]
    if args.mode == "pixel-intermediate":
        if not args.entity_id or args.out or args.transparent or args.quality:
            raise ValueError("Pixel mode needs --entity-id and uses its own output, background and tier")
        folder = within(root, Path("assets/raw") / slug(args.entity_id))
        canonical = folder / "canonical-base.png"
        tier = args.tier or "prod"
        if tier == "prod" and name != "base" and canonical not in references:
            if not canonical.is_file():
                raise ValueError(f"Approve {canonical} before producing additional sheets")
            references.insert(0, canonical)
        if tier == "draft" and args.size not in (None, "1024x1024"):
            raise ValueError("Draft uses size 1024x1024")
        payload = {
            "model": "gpt-image-2.6-flare" if tier == "draft" else SUNBURST,
            "quality": "low" if tier == "draft" else "high",
            "size": args.size or "1024x1024",
            "background": "opaque",
            "prompt": prompt + "\nUse a flat, solid #FF00FF backdrop, including sheet gutters.",
            "output_format": "png",
        }
        if tier == "prod":
            payload["complexity"] = "low"
        public_copy = None
    else:
        if args.entity_id or args.tier:
            raise ValueError("hq-direct uses --name and --quality")
        folder = within(root, args.out or Path("assets/illustrations"))
        relative = folder.relative_to(root)
        if relative.parts[:2] in (("assets", "raw"), ("assets", "generated")) or folder == root:
            raise ValueError("Choose a separate HQ output directory")
        payload = {
            "model": SUNBURST,
            "quality": args.quality or "high",
            "size": args.size or "auto",
            "background": "transparent" if args.transparent else "opaque",
            "prompt": prompt,
            "output_format": "png",
        }
        public = phaser_public(root, args.targets)
        public_copy = None
        if public:
            if folder.is_relative_to(public):
                public_copy = None
            else:
                subdir = Path(*relative.parts[1:]) if relative.parts[0] == "assets" else relative
                public_copy = within(root, public / subdir / f"{name}-v{args.version}.png")
    for reference in references:
        if not reference.is_file():
            raise ValueError(f"Reference image not found: {reference}")
    output = within(root, folder / f"{name}-v{args.version}.png")
    endpoint = f"{OPENAI_API}/{'edits' if references else 'generations'}"
    return endpoint, payload, references, output, public_copy


def multipart(payload, references):
    boundary = uuid4().hex
    fields = []
    for name, value in payload.items():
        fields.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
    field = "image[]" if len(references) > 1 else "image"
    for index, path in enumerate(references):
        mime = mimetypes.guess_type(path)[0]
        if mime not in ("image/png", "image/jpeg", "image/webp"):
            raise ValueError(f"Use PNG, JPEG or WebP as a reference: {path}")
        suffix = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}[mime]
        fields.extend([
            (f'--{boundary}\r\nContent-Disposition: form-data; name="{field}"; '
             f'filename="reference-{index}.{suffix}"\r\nContent-Type: {mime}\r\n\r\n').encode(),
            path.read_bytes(), b"\r\n",
        ])
    fields.append(f"--{boundary}--\r\n".encode())
    return f"multipart/form-data; boundary={boundary}", b"".join(fields)


def legacy_main(argv):
    args = legacy_options(argv)
    try:
        endpoint, payload, references, output, public_copy = request_spec(args)
        if args.dry_run:
            print(json.dumps({
                "endpoint": endpoint, "encoding": "multipart/form-data" if references else "application/json",
                "payload": payload, "references": [str(path) for path in references],
                "output": str(output), "phaser_copy": str(public_copy) if public_copy else None,
            }, indent=2, ensure_ascii=False))
            return 0
        key = os.environ.get("OPENAI_API_KEY", "").strip()
        if not key:
            raise ValueError(
                "OPENAI_API_KEY is missing. Use Codex's built-in $imagegen to create the image "
                f"and place the original PNG at {output}. Keep the same prompt and reference."
            )
        for path in filter(None, [output, public_copy]):
            if path.exists():
                raise ValueError(f"Output already exists: {path}. Choose another --version.")
        data = openai_image(endpoint, payload, references, key)
        write_atomic(output, data)
        if public_copy:
            write_atomic(public_copy, data)
        print(output)
        return 0
    except HTTPError as error:
        try:
            detail = json.load(error).get("error", {}).get("message", "")
        except ValueError:
            detail = ""
        print(f"Images API HTTP {error.code}: {detail}. Check account model and parameter support.", file=sys.stderr)
    except (URLError, ValueError, KeyError, IndexError, TypeError, OSError, binascii.Error) as error:
        print(str(error), file=sys.stderr)
    return 1



def request_json(endpoint, body, headers):
    request = Request(endpoint, data=body, headers=headers)
    with urlopen(request, timeout=300) as response:
        return json.load(response)


def openai_image(endpoint, payload, references, key):
    content_type, body = multipart(payload, references) if references else (
        "application/json", json.dumps(payload).encode()
    )
    response = request_json(endpoint, body, {
        "Authorization": f"Bearer {key}", "Content-Type": content_type,
    })
    data = base64.b64decode(response["data"][0]["b64_json"], validate=True)
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("Expected PNG bytes from the Images API")
    return data


def load_spec(path):
    content = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()
    if suffix == ".json":
        spec = json.loads(content)
    elif suffix in (".yaml", ".yml"):
        try:
            import yaml
        except ImportError as error:
            raise ValueError("YAML specs require PyYAML. JSON specs need no YAML dependency.") from error
        try:
            spec = yaml.safe_load(content)
        except yaml.YAMLError as error:
            raise ValueError(str(error)) from error
    else:
        raise ValueError("--spec must be a .json, .yaml or .yml file")
    if not isinstance(spec, dict):
        raise ValueError("Asset spec must contain an object")
    return spec


def art_contract(spec, directory):
    validators = Path(__file__).resolve().parents[4] / "validators"
    sys.path.insert(0, str(validators))
    try:
        from validate_art import DEFAULT_CONTRACT, load_contract
    finally:
        sys.path.pop(0)

    path = directory / spec["contract"] if "contract" in spec else DEFAULT_CONTRACT
    return load_contract(path)


def png_bytes(image):
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def fixture_image(spec, directory):
    from PIL import Image, ImageDraw

    contract = art_contract(spec, directory)
    size = spec.get("frame_size", [16, 16])
    frames = spec.get("frames", 4)
    scale = spec.get("pixel_scale", 1)
    if not isinstance(size, list) or len(size) != 2 or any(
        type(span) is not int or span < 4 for span in size
    ):
        raise ValueError("Fixture frame_size must contain two integers >= 4")
    if type(frames) is not int or frames < 1 or type(scale) is not int or scale < 1:
        raise ValueError("Fixture frames and pixel_scale must be positive integers")
    width, height = size
    sheet_width, sheet_height = width * frames * scale, height * scale
    if max(sheet_width, sheet_height) > 32768 or sheet_width * sheet_height > 16_777_216:
        raise ValueError("Fixture sheet exceeds 32768 pixels per axis or 16 megapixels")

    palette = contract["palette_hex"]
    sheet = Image.new("RGBA", (width * frames, height))
    draw = ImageDraw.Draw(sheet)
    for index in range(frames):
        x = index * width
        draw.rectangle((x + 1, 1, x + width - 2, height - 2), fill=palette[index % len(palette)])
        eye_x = x + 1 + index % (width - 2)
        draw.point((eye_x, height // 2), fill=palette[(index + 1) % len(palette)])
    return png_bytes(sheet.resize((sheet_width, sheet_height), Image.Resampling.NEAREST))


def text_prompt(spec, directory):
    if "prompt" in spec and "prompt_file" in spec:
        raise ValueError("Use either prompt or prompt_file")
    prompt = spec.get("prompt", "")
    if "prompt_file" in spec:
        prompt = (directory / spec["prompt_file"]).read_text(encoding="utf-8")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Online providers require a nonempty prompt or prompt_file")
    if "contract" in spec:
        contract = art_contract(spec, directory)
        prompt += "\nUse this sRGB palette: " + ", ".join(contract["palette_hex"]) + "."
        prompt += "\nUse a uniform pixel grid with integer scaling."
    return prompt


def online_image(provider, spec, directory):
    prompt = text_prompt(spec, directory)
    paths = spec.get("references", [])
    if not isinstance(paths, list) or any(not isinstance(path, str) for path in paths):
        raise ValueError("references must be a list of image paths")
    references = [directory / path for path in paths]
    if provider == "openai":
        key = os.environ.get("OPENAI_API_KEY", "").strip()
        if not key:
            raise ValueError("OPENAI_API_KEY is missing")
        model = spec.get("model") or os.environ.get("OPENAI_IMAGE_MODEL") or "gpt-image-1.5"
        payload = {"model": model, "prompt": prompt, "output_format": "png"}
        payload.update({name: spec[name] for name in ("size", "quality", "background") if name in spec})
        endpoint = f"{OPENAI_API}/{'edits' if references else 'generations'}"
        return openai_image(endpoint, payload, references, key)
    model = spec.get("model") or os.environ.get("GEMINI_IMAGE_MODEL") or "gemini-2.5-flash-image"
    return gemini_image(model, prompt, references)


def gemini_image(model, prompt, references):
    from PIL import Image

    key = (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY", "")).strip()
    if not key:
        raise ValueError("GEMINI_API_KEY or GOOGLE_API_KEY is missing")
    if not isinstance(model, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+", model):
        raise ValueError("Gemini model must be a model ID without a models/ prefix")
    parts = [{"text": prompt}]
    for path in references:
        mime = mimetypes.guess_type(path)[0]
        if mime not in ("image/png", "image/jpeg", "image/webp"):
            raise ValueError(f"Use PNG, JPEG or WebP as a reference: {path}")
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        parts.append({"inlineData": {"mimeType": mime, "data": data}})
    body = {"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"]}}
    response = request_json(f"{GEMINI_API}/{model}:generateContent", json.dumps(body).encode(), {
        "x-goog-api-key": key, "Content-Type": "application/json",
    })
    for candidate in response.get("candidates", []):
        for part in candidate.get("content", {}).get("parts", []):
            inline = part.get("inlineData")
            if inline and inline.get("mimeType", "").startswith("image/"):
                data = base64.b64decode(inline["data"], validate=True)
                with Image.open(BytesIO(data)) as image:
                    return data if image.format == "PNG" else png_bytes(image.convert("RGBA"))
    raise ValueError("Gemini returned no image")


def main(argv=None, *, legacy=False):
    if legacy:
        return legacy_main(argv)
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--spec", required=True, type=Path)
    cli.add_argument("--provider", required=True, choices=("fixture", "openai", "gemini"))
    cli.add_argument("--out", required=True, type=Path)
    args = cli.parse_args(argv)
    try:
        if args.out.suffix.lower() != ".png":
            raise ValueError("--out must be a PNG path")
        spec_path = args.spec.resolve()
        spec = load_spec(spec_path)
        if args.provider == "fixture":
            data = fixture_image(spec, spec_path.parent)
        else:
            data = online_image(args.provider, spec, spec_path.parent)
        write_atomic(args.out, data)
        print(args.out)
        return 0
    except HTTPError as error:
        try:
            detail = json.load(error).get("error", {}).get("message", "")
        except (ValueError, AttributeError):
            detail = ""
        print(f"{args.provider} API HTTP {error.code}: {detail}", file=sys.stderr)
    except (ValueError, OSError, KeyError, IndexError, TypeError, ImportError, binascii.Error) as error:
        print(error, file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
