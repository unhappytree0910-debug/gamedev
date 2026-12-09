"""Check active skill frontmatter, body size, and local references."""

import argparse
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml

MAX_BODY_BYTES = 4500
SIZE_EXCEPTIONS = {"pixel-asset-foundry", "pixelbolt-pixel-art"}
FRONTMATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.DOTALL)
MARKDOWN_LINK = re.compile(r"\]\(\s*(?:<([^>]+)>|([^\s)]+))")
LINK_DEFINITION = re.compile(r"^\s*\[[^\]\n]+\]:\s*(?:<([^>]+)>|([^\s]+))", re.MULTILINE)
CODE_PATH = re.compile(r"`((?:\.\.?/)*(?:references|scripts)/[\w./%#+-]+)`")


def local_references(body):
    links = {left or right for pattern in (MARKDOWN_LINK, LINK_DEFINITION)
             for left, right in pattern.findall(body)}
    links.update(CODE_PATH.findall(body))
    for link in sorted(links):
        url = urlsplit(link)
        path = unquote(url.path)
        if path and not (url.scheme or url.netloc or path.startswith("/")):
            yield path, bool({"references", "scripts"} & set(Path(path).parts))


def verify_skill(skill):
    # Keep the original line endings for the byte limit.
    text = skill.read_bytes().decode("utf-8")
    frontmatter = FRONTMATTER.match(text)
    if not frontmatter:
        yield "missing YAML frontmatter enclosed in ---"
        return

    header = frontmatter[1]
    try:
        node = yaml.compose(header, Loader=yaml.SafeLoader)
        fields = yaml.safe_load(header)
    except yaml.YAMLError as error:
        yield f"invalid YAML frontmatter ({error})"
    else:
        if not isinstance(fields, dict):
            yield "frontmatter must be a mapping"
        else:
            keys = [(key.tag, key.value) for key, _ in node.value
                    if isinstance(key, yaml.ScalarNode)]
            if len(keys) != len(set(keys)):
                yield "frontmatter contains duplicate keys"
            if fields.get("name") != skill.parent.name:
                yield f"name must match directory {skill.parent.name!r}"
            description = fields.get("description")
            if not isinstance(description, str) or not description.strip():
                yield "description must be a non-empty string"

    body = text[frontmatter.end():]
    size = len(body.encode("utf-8"))
    if size > MAX_BODY_BYTES and skill.parent.name not in SIZE_EXCEPTIONS:
        yield f"body is {size} bytes, max {MAX_BODY_BYTES}"

    for path, require_file in local_references(body):
        target = skill.parent / path
        if not target.exists() or (require_file and not target.is_file()):
            yield f"missing local {'file' if require_file else 'target'}: {path}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", type=Path, nargs="+", help="directories containing skill folders")
    args = parser.parse_args()
    total = errors = 0
    for root in dict.fromkeys(args.roots):
        skills = sorted(root.glob("*/SKILL.md"))
        if not skills:
            print(f"{root}: no SKILL.md files found")
            errors += 1
            continue
        for skill in skills:
            total += 1
            try:
                for message in verify_skill(skill):
                    print(f"{skill}: {message}")
                    errors += 1
            except (OSError, UnicodeError, ValueError) as error:
                print(f"{skill}: {error}")
                errors += 1
    print(f"Skill health check: {total} skills, {errors} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
