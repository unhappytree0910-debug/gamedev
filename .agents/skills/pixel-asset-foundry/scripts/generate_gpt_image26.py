#!/usr/bin/env python3
"""Send generation or reference edit requests to the OpenAI Images API."""

import argparse
import base64
import binascii
import json
import mimetypes
import os
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import uuid4

from foundry_paths import phaser_public, slug, within, write_atomic

API = "https://api.openai.com/v1/images"
SUNBURST = "gpt-image-2.6-sunburst"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def options():
    cli = argparse.ArgumentParser(description=__doc__)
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
    return cli.parse_args()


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
    endpoint = f"{API}/{'edits' if references else 'generations'}"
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


def main():
    args = options()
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
        content_type, body = multipart(payload, references) if references else (
            "application/json", json.dumps(payload).encode()
        )
        request = Request(endpoint, data=body, headers={
            "Authorization": f"Bearer {key}", "Content-Type": content_type,
        })
        with urlopen(request, timeout=300) as response:
            data = base64.b64decode(json.load(response)["data"][0]["b64_json"], validate=True)
        if not data.startswith(PNG_SIGNATURE):
            raise ValueError("Expected PNG bytes from the Images API")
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


if __name__ == "__main__":
    raise SystemExit(main())
