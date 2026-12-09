#!/usr/bin/env python3
"""Query the local Pixelbolt reference bundle without loading it into context."""

import argparse
import json
import re
from pathlib import Path


VENDOR = Path(__file__).resolve().parents[4] / "vendor" / "pixelbolt-pixel-art"
MAX_BYTES = 4096
SCHEMA_MAPS = {"properties", "patternProperties", "dependentSchemas"}
SCHEMA_LISTS = {"allOf", "anyOf", "oneOf", "prefixItems"}
SCHEMA_CHILDREN = {
    "additionalItems", "additionalProperties", "contains", "else", "if",
    "items", "not", "propertyNames", "then", "unevaluatedItems",
    "unevaluatedProperties",
}
DEFINITIONS = {"$defs", "definitions"}
HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)\s*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def json_text(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def byte_size(text):
    return len(text.encode("utf-8"))


def sample_values(values):
    return [value for value in values[:4] if byte_size(json_text(value)) <= 256]


def domain_paths():
    return {
        "base": VENDOR / "schema.json",
        **{path.name.removesuffix(".schema.json"): path
           for path in sorted(VENDOR.glob("*.schema.json"))},
    }


def list_domains(paths):
    lines = []
    for domain, path in paths.items():
        names = list(load_json(path).get("properties", {}))
        summary = ", ".join(names[:8])
        if len(names) > 8:
            summary += f", … (+{len(names) - 8})"
        lines.append(f"{domain}: {summary}\n")
    return "".join(lines)


def resolve_ref(node, root, seen=()):
    """Inline local JSON pointers, retaining external and recursive references."""
    while isinstance(node, dict):
        ref = node.get("$ref", "")
        if not isinstance(ref, str) or not ref.startswith(("#/$defs/", "#/definitions/")):
            break
        if ref in seen:
            break
        target = root
        for token in ref[2:].split("/"):
            token = token.replace("~1", "/").replace("~0", "~")
            target = schema_member(target, token)
        siblings = {key: value for key, value in node.items() if key != "$ref"}
        if siblings:
            if not isinstance(target, dict) or "$ref" in target or target.keys() & siblings.keys():
                node = {"allOf": [target, siblings]}
            else:
                node = {**target, **siblings}
        else:
            node = target
        seen = (*seen, ref)
    return node, seen


def schema_member(node, key):
    if isinstance(node, dict):
        return node[key]
    if isinstance(node, list) and re.fullmatch(r"0|[1-9][0-9]*", key):
        return node[int(key)]
    raise KeyError(key)


def select_schema(root, key):
    node = root
    keyword = None
    parts = key.split(".") if key is not None else ()
    for part in parts:
        seen = ()
        while True:
            node, seen = resolve_ref(node, root, seen)
            try:
                value = schema_member(node, part)
                is_schema = isinstance(node, dict) and keyword not in SCHEMA_MAPS | DEFINITIONS
                keyword = part if is_schema else None
                node = value
                break
            except (KeyError, IndexError):
                if isinstance(node, dict):
                    properties = node.get("properties", {})
                    if part in properties:
                        node = properties[part]
                        keyword = None
                        break
                    if isinstance(node.get("items"), dict):
                        node = node["items"]
                        continue
                raise ValueError(f"unknown schema key {key!r} (at {part!r})") from None
    return node, keyword


def slice_schema(node, root, depth, compact, seen=()):
    node, seen = resolve_ref(node, root, seen)
    if not isinstance(node, dict):
        return node

    result = {}
    for key, value in node.items():
        if key in DEFINITIONS:
            continue
        if key in SCHEMA_MAPS:
            result[key] = {
                name: slice_schema(child, root, depth - 1, compact, seen) if depth else {}
                for name, child in value.items()
            }
        elif key in SCHEMA_LISTS or (key == "items" and isinstance(value, list)):
            result[key] = (
                [slice_schema(child, root, depth - 1, compact, seen) for child in value]
                if depth else [{} for child in value]
            )
        elif key in SCHEMA_CHILDREN and isinstance(value, dict):
            result[key] = slice_schema(value, root, depth - 1, compact, seen) if depth else {}
        elif compact and key == "enum":
            sample = sample_values(value)
            if sample:
                result[key] = sample
            if len(sample) != len(value):
                result["_enum_count"] = len(value)
        elif compact and key == "description" and len(value) > 120:
            result[key] = value[:119] + "…"
        elif not compact or key not in {"default", "example", "examples"}:
            result[key] = value
    return result


def schema_output(root, domain, key, max_depth):
    node, keyword = select_schema(root, key)
    resolved, _ = resolve_ref(node, root)

    def project(depth, compact):
        if keyword in SCHEMA_MAPS | DEFINITIONS:
            return {name: slice_schema(value, root, depth, compact)
                    for name, value in resolved.items()}
        if keyword in SCHEMA_LISTS or (keyword == "items" and isinstance(resolved, list)):
            return [slice_schema(value, root, depth, compact) for value in resolved]
        return slice_schema(node, root, depth, compact)

    text = json_text(project(max_depth, compact=False))
    if byte_size(text) <= MAX_BYTES:
        return text

    paths = []
    if isinstance(resolved, dict):
        if keyword in SCHEMA_MAPS | DEFINITIONS:
            paths.extend(resolved)
        else:
            paths.extend(name for name in resolved
                         if name in SCHEMA_LISTS | SCHEMA_CHILDREN | {"enum"}
                         and isinstance(resolved[name], (dict, list)))
            properties = resolved.get("properties", {})
            nested = SCHEMA_MAPS | SCHEMA_LISTS | {"items", "additionalProperties"}
            expandable = [
                name for name, child in properties.items()
                if isinstance(child, dict) and any(isinstance(child.get(k), (dict, list)) for k in nested)
            ]
            paths.extend(expandable or properties)
    elif isinstance(resolved, list) and resolved:
        paths.append("0")
    prefix = f"{key}." if key else ""
    suggestions = [f"{prefix}{path}" for path in paths[:4]]
    note = f"Output summarized. Refine with --domain {domain} --key <dot.path>."
    if suggestions:
        note += " Try " + ", ".join(suggestions) + "."

    for depth in dict.fromkeys((max_depth, min(max_depth, 2), min(max_depth, 1), 0)):
        summary = project(depth, compact=True)
        if isinstance(summary, dict):
            text = json_text({**summary, "_query": note})
        elif isinstance(summary, list):
            text = json_text({"sample": sample_values(summary), "count": len(summary), "_query": note})
        else:
            break
        if byte_size(text) <= MAX_BYTES:
            return text

    return json_text({"_query": note})


def list_examples(domain, domains):
    root = VENDOR / "examples"
    for path in sorted(root.rglob("*.json")):
        suffix = path.with_suffix("").suffix.removeprefix(".")
        example_domain = suffix if suffix in domains else "base"
        if domain is None or example_domain == domain:
            yield path.relative_to(root).as_posix() + "\n"


def read_example(filename):
    root = (VENDOR / "examples").resolve()
    path = (root / filename).resolve()
    if Path(filename).is_absolute() or not path.is_relative_to(root) or path.suffix != ".json":
        raise ValueError("use a relative JSON filename from --examples")
    if not path.is_file():
        raise ValueError(f"unknown example {filename!r}; see --examples")
    return path.read_text(encoding="utf-8")


def markdown_sections(text):
    lines = text.splitlines(keepends=True)
    headings = []
    fence = ""
    for index, line in enumerate(lines):
        if match := FENCE.match(line):
            marker, rest = match.groups()
            if not fence:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence) and not rest.strip():
                fence = ""
            continue
        if not fence and (match := HEADING.match(line)):
            marks, title = match.groups()
            title = re.sub(r"[ \t]+#+$", "", title)
            headings.append((index, len(marks), title))

    for position, (start, level, title) in enumerate(headings):
        if level not in (2, 3):
            continue
        end = next((index for index, depth, _ in headings[position + 1:] if depth <= level),
                   len(lines))
        yield level, title, "".join(lines[start + 1:end]).strip()


def doc_headings(docs):
    for filename, sections in docs.items():
        yield f"{filename}\n"
        for level, title, _ in sections:
            yield f"{'#' * level} {title}\n"
        yield "\n"


def doc_section(docs, query):
    filename, separator, heading = query.partition("#")
    if separator and filename.endswith(".md"):
        if filename not in docs:
            raise ValueError(f"unknown document {filename!r}; see --doc-headings")
        docs = {filename: docs[filename]}
        query = heading
    query = query.replace("`", "").strip().casefold()
    if not query:
        raise ValueError("provide a heading search term")
    matches = []
    for sections in docs.values():
        for _, title, body in sections:
            normalized = title.replace("`", "").casefold()
            if query in normalized:
                matches.append((normalized != query, body))
    if not matches:
        raise ValueError(f"no document heading matches {query!r}; see --doc-headings")

    _, body = min(matches, key=lambda match: match[0])
    return bounded_text(
        body + "\n" if body else "",
        "\n[Section shortened. Use --doc-headings to find a more specific heading.]\n",
    )


def bounded_text(text, notice, limit=MAX_BYTES):
    if byte_size(text) <= limit:
        return text
    suffix = "\n" + notice.lstrip("\n")
    prefix = text.encode("utf-8")[:limit - byte_size(suffix)].decode("utf-8", errors="ignore")
    return prefix.rstrip() + suffix


def main():
    domains = domain_paths()
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--domains", action="store_true", help="list domains and top-level keys")
    mode.add_argument("--examples", action="store_true", help="list examples, optionally filtered by --domain")
    mode.add_argument("--example", metavar="FILENAME", help="print one example as complete JSON")
    mode.add_argument("--doc-headings", nargs="?", const="", metavar="FILE",
                      help="list section headings, optionally for one Markdown file")
    mode.add_argument("--doc-section", metavar="QUERY", help="read a heading by title or FILE#TITLE")
    parser.add_argument("--domain", choices=domains, help="inspect a schema domain")
    parser.add_argument("--key", metavar="DOT.PATH", help="select a schema field; properties and items may be implicit")
    parser.add_argument("--max-depth", type=int, default=None, help="schema nesting limit (default: 2)")
    args = parser.parse_args()

    other_modes = args.domains or any(
        value is not None for value in (args.example, args.doc_headings, args.doc_section)
    )
    if args.domain and other_modes:
        parser.error("--domain can only be combined with --examples, --key or --max-depth")
    if not (args.domain or args.examples or other_modes):
        parser.error("choose a query mode; see --help")
    if (args.key is not None or args.max_depth is not None) and (not args.domain or args.examples):
        parser.error("--key and --max-depth require a schema --domain")
    if args.max_depth is not None and args.max_depth < 0:
        parser.error("--max-depth must be nonnegative")
    try:
        if args.domains:
            output = bounded_text(list_domains(domains), "[See --help for all domains.]\n", limit=1024)
        elif args.examples:
            output = "".join(list_examples(args.domain, domains))
        elif args.example is not None:
            output = read_example(args.example)
        elif args.domain:
            depth = 2 if args.max_depth is None else args.max_depth
            output = schema_output(load_json(domains[args.domain]), args.domain, args.key, depth)
        else:
            docs = {path.name: list(markdown_sections(path.read_text(encoding="utf-8")))
                    for path in sorted((VENDOR / "docs").glob("*.md"))}
            if args.doc_headings is None:
                output = doc_section(docs, args.doc_section)
            else:
                if args.doc_headings:
                    if args.doc_headings not in docs:
                        raise ValueError(f"unknown document {args.doc_headings!r}; see --doc-headings")
                    docs = {args.doc_headings: docs[args.doc_headings]}
                output = bounded_text("".join(doc_headings(docs)),
                                      "[More headings available with --doc-headings FILE.]\n")
    except (OSError, ValueError, KeyError, IndexError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(output, end="")


if __name__ == "__main__":
    main()
