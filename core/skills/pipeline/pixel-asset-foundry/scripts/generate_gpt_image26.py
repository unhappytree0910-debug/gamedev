#!/usr/bin/env python3
"""Compatibility entry point for the OpenAI image generation CLI."""

import sys

from generate_asset import main


if __name__ == "__main__":
    raise SystemExit(main(["--provider", "openai", *sys.argv[1:]], legacy=True))
