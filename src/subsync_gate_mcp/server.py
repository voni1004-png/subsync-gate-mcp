"""FastMCP stdio server for subsync-gate-mcp."""

from __future__ import annotations

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from .auditor import audit_subtitle, diff_sync_subtitles, inspect_subtitle
from .fixer import convert_subtitle, fix_subtitle

mcp = FastMCP("subsync-gate-mcp")


@mcp.tool()
def subsync_inspect(
    path: str,
    media_path: str | None = None,
    sample_cues: int = 5,
    include_styles: bool = True,
) -> str:
    """Inspect SRT/VTT/ASS subtitle metadata, encoding, CPS/CPL stats, and overlap counts without dumping the full file."""
    res = inspect_subtitle(
        path=path,
        media_path=media_path,
        sample_cues=sample_cues,
        include_styles=include_styles,
    )
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def subsync_audit(
    path: str,
    profile: str = "youtube",
    media_path: str | None = None,
    overrides: dict[str, Any] | None = None,
    strict: bool = False,
    max_issues: int = 100,
) -> str:
    """Run deterministic subtitle QA gate (youtube/netflix_ko/netflix_en/shorts/bbc/custom) and return structured PASS/WARN/FAIL verdict."""
    res = audit_subtitle(
        path=path,
        profile=profile,
        media_path=media_path,
        overrides=overrides,
        strict=strict,
        max_issues=max_issues,
    )
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def subsync_fix(
    path: str,
    output_path: str | None = None,
    allow_overwrite: bool = False,
    dry_run: bool = False,
    profile: str = "youtube",
    operations: dict[str, Any] | None = None,
    target_encoding: str = "utf-8",
    target_line_ending: str = "lf",
) -> str:
    """Deterministically repair subtitles (overlaps, gaps, durations, FPS scale, shift, line wrapping, encoding) with before/after re-audit. Omitting operations applies safe defaults (sort, resolve overlaps, normalize whitespace, drop empty cues, renumber); dry_run=true recommended first."""
    res = fix_subtitle(
        path=path,
        output_path=output_path,
        allow_overwrite=allow_overwrite,
        dry_run=dry_run,
        profile=profile,
        operations=operations,
        target_encoding=target_encoding,
        target_line_ending=target_line_ending,
    )
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def subsync_convert(
    path: str,
    target_format: str,
    output_path: str | None = None,
    allow_overwrite: bool = False,
    preserve_styling: bool = True,
    ass_style_preset: dict[str, Any] | None = None,
    target_encoding: str = "utf-8",
    target_line_ending: str = "lf",
) -> str:
    """Deterministically convert subtitles across SRT, WebVTT, and ASS with roundtrip integrity verification."""
    res = convert_subtitle(
        path=path,
        target_format=target_format,
        output_path=output_path,
        allow_overwrite=allow_overwrite,
        preserve_styling=preserve_styling,
        ass_style_preset=ass_style_preset,
        target_encoding=target_encoding,
        target_line_ending=target_line_ending,
    )
    return json.dumps(res, ensure_ascii=False, indent=2)


@mcp.tool()
def subsync_diff_sync(
    source_path: str,
    target_path: str,
    max_drift_ms: int = 100,
    max_cps_ratio: float = 1.6,
    check_exact_cue_count: bool = True,
    max_mismatches: int = 100,
) -> str:
    """Compare source and translated/edited subtitles for cue count mismatch, timestamp drift, and CPS expansion ratio."""
    res = diff_sync_subtitles(
        source_path=source_path,
        target_path=target_path,
        max_drift_ms=max_drift_ms,
        max_cps_ratio=max_cps_ratio,
        check_exact_cue_count=check_exact_cue_count,
        max_mismatches=max_mismatches,
    )
    return json.dumps(res, ensure_ascii=False, indent=2)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
