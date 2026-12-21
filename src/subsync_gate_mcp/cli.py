"""CLI entry point for subsync-gate (exit 0 on gate pass, 1 on fail/error)."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from . import __version__
from .auditor import audit_subtitle, diff_sync_subtitles, inspect_subtitle
from .fixer import convert_subtitle, fix_subtitle


def _print_result(res: dict[str, Any]) -> int:
    print(json.dumps(res, ensure_ascii=False, indent=2))
    gate = res.get("gate", {})
    return 0 if gate.get("passed") is True else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="subsync-gate",
        description="Deterministic SRT/VTT/ASS subtitle QA gate, auto-repair, conversion, and sync diff CLI.",
    )
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    # inspect
    p_ins = sub.add_parser("inspect", help="Inspect subtitle metadata and stats.")
    p_ins.add_argument("path", help="Path to subtitle file (.srt, .vtt, .ass)")
    p_ins.add_argument("--media", dest="media_path", default=None, help="Optional media file for ffprobe duration")
    p_ins.add_argument("--samples", type=int, default=5, help="Sample cues to preview (max 20)")

    # audit
    p_aud = sub.add_parser("audit", help="Run deterministic QA audit against a profile.")
    p_aud.add_argument("path", help="Path to subtitle file")
    p_aud.add_argument("--profile", default="youtube", choices=["youtube", "netflix_ko", "netflix_en", "shorts", "bbc", "custom"])
    p_aud.add_argument("--media", dest="media_path", default=None, help="Optional media file for overflow check")
    p_aud.add_argument("--strict", action="store_true", help="Promote warnings to FAIL")
    p_aud.add_argument("--max-issues", type=int, default=100)

    # fix
    p_fix = sub.add_parser("fix", help="Auto-repair subtitle defects and re-audit.")
    p_fix.add_argument("path", help="Input subtitle file")
    p_fix.add_argument("-o", "--output", dest="output_path", default=None, help="Output path (default: <stem>.fixed.<ext>)")
    p_fix.add_argument("--profile", default="youtube", choices=["youtube", "netflix_ko", "netflix_en", "shorts", "bbc", "custom"])
    p_fix.add_argument("--shift-ms", type=int, default=0, help="Global timestamp shift in ms")
    p_fix.add_argument("--wrap", action="store_true", help="Apply balanced line wrapping")
    p_fix.add_argument("--split-long", action="store_true", help="Split overly long cues")
    p_fix.add_argument("--clamp-duration", action="store_true", help="Clamp cue durations to profile bounds")
    p_fix.add_argument("--dry-run", action="store_true", help="Preview changes without writing file")
    p_fix.add_argument("--allow-overwrite", action="store_true", help="Allow overwriting an existing output file")

    # convert
    p_cvt = sub.add_parser("convert", help="Convert subtitle format (srt/vtt/ass) with roundtrip verification.")
    p_cvt.add_argument("path", help="Input subtitle file")
    p_cvt.add_argument("--to", dest="target_format", required=True, choices=["srt", "vtt", "ass"])
    p_cvt.add_argument("-o", "--output", dest="output_path", default=None)
    p_cvt.add_argument("--no-styling", action="store_true", help="Strip inline styling tags")
    p_cvt.add_argument("--allow-overwrite", action="store_true")

    # diff-sync
    p_dif = sub.add_parser("diff-sync", help="Compare source and target subtitles for drift and CPS expansion.")
    p_dif.add_argument("source_path", help="Source/reference subtitle")
    p_dif.add_argument("target_path", help="Translated/edited subtitle")
    p_dif.add_argument("--max-drift-ms", type=int, default=100)
    p_dif.add_argument("--max-cps-ratio", type=float, default=1.6)
    p_dif.add_argument("--allow-count-diff", action="store_true", help="Do not fail on cue count mismatch")

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "inspect":
        res = inspect_subtitle(args.path, media_path=args.media_path, sample_cues=args.samples)
    elif args.command == "audit":
        res = audit_subtitle(
            args.path,
            profile=args.profile,
            media_path=args.media_path,
            strict=args.strict,
            max_issues=args.max_issues,
        )
    elif args.command == "fix":
        ops: dict[str, Any] = {
            "shift_ms": args.shift_ms,
            "wrap_lines": bool(args.wrap),
            "split_long_cues": bool(args.split_long),
            "clamp_duration": bool(args.clamp_duration),
        }
        res = fix_subtitle(
            args.path,
            output_path=args.output_path,
            allow_overwrite=args.allow_overwrite,
            dry_run=args.dry_run,
            profile=args.profile,
            operations=ops,
        )
    elif args.command == "convert":
        res = convert_subtitle(
            args.path,
            target_format=args.target_format,
            output_path=args.output_path,
            allow_overwrite=args.allow_overwrite,
            preserve_styling=not args.no_styling,
        )
    elif args.command == "diff-sync":
        res = diff_sync_subtitles(
            args.source_path,
            args.target_path,
            max_drift_ms=args.max_drift_ms,
            max_cps_ratio=args.max_cps_ratio,
            check_exact_cue_count=not args.allow_count_diff,
        )
    else:
        parser.error(f"Unknown command: {args.command}")
        return 1

    code = _print_result(res)
    sys.exit(code)


if __name__ == "__main__":
    main()
