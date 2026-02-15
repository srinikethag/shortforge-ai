#!/usr/bin/env python3
"""CLI entrypoint. Run: python run.py --language hindi"""

import argparse
import os
import sys

# Ensure project root is on path (no global state; run.py is at root)
_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from config import get_config, print_config_summary
from core.workflow import run_workflow
from providers import build_providers
from utils.logger import get_logger


def main() -> int:
    parser = argparse.ArgumentParser(description="Shortforge AI: short video generation")
    parser.add_argument(
        "--language",
        default="hindi",
        help="Primary language (first in config.languages). Default: hindi",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Override OUTPUT_DIR env / config",
    )
    parser.add_argument(
        "--languages",
        default=None,
        help="Comma-separated languages, e.g. hindi,kannada (primary first)",
    )
    args = parser.parse_args()

    languages = None
    if args.languages:
        languages = [s.strip().lower() for s in args.languages.split(",") if s.strip()]

    config = get_config(output_dir=args.output_dir, languages=languages)
    if args.language:
        primary = args.language.strip().lower()
        rest = [l for l in config.languages if l != primary]
        ordered = [primary] + rest if rest else [primary]
        config = get_config(output_dir=args.output_dir, languages=ordered)

    print_config_summary(config)

    logger = get_logger(
        log_to_file=config.enable_file_logging,
        log_dir=config.log_dir,
    )
    if not config.enable_api_calls:
        logger.warning(
            "API calls are disabled (ENABLE_API_CALLS=false). Only stub/local providers will be used."
        )

    try:
        providers = build_providers(config)
        run_workflow(config, providers)
        return 0
    except Exception as e:
        logger.exception("Workflow failed: %s", e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
