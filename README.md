<!-- mcp-name: io.github.voni1004-png/subsync-gate-mcp -->
# subsync-gate-mcp

[![Subsync Gate MCP on Glama](https://glama.ai/mcp/servers/voni1004-png/subsync-gate-mcp/badges/score.svg)](https://glama.ai/mcp/servers/voni1004-png/subsync-gate-mcp)

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-voni1004-png-subsync-gate-mcp-bd3adfb9/badge.svg)](https://www.tensorblock.co/mcp/servers/github-voni1004-png-subsync-gate-mcp-bd3adfb9)

**Deterministic MCP server and CLI for SRT / WebVTT / ASS subtitle QA auditing, auto-repair, format conversion, and translation sync verification.**

Zero external binaries required for core execution — runs 100% locally via `uvx subsync-gate-mcp`. Optional `ffprobe` integration automatically checks subtitle overflow against video/audio duration when available.

## For AI Agents (Instant Run via GitHub)

PyPI publication is pending, so run the server straight from GitHub (requires [`uv`](https://docs.astral.sh/uv/)):

```bash
# MCP server over stdio (works now, no PyPI needed)
uvx --from git+https://github.com/voni1004-png/subsync-gate-mcp.git subsync-gate-mcp

# CLI
uvx --from git+https://github.com/voni1004-png/subsync-gate-mcp.git subsync-gate --help
```

MCP client config (Cursor / Claude Desktop / Claude Code):

```json
{
  "mcpServers": {
    "subsync-gate": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/voni1004-png/subsync-gate-mcp.git", "subsync-gate-mcp"]
    }
  }
}
```

After the PyPI release: `uvx subsync-gate-mcp`. Machine-readable metadata: [`llms.txt`](llms.txt), [`server.json`](server.json) (registry name `io.github.voni1004-png/subsync-gate-mcp`), [`smithery.yaml`](smithery.yaml), [`mcp.json`](mcp.json), Agent Skill [`skills/subsync-gate/SKILL.md`](skills/subsync-gate/SKILL.md).

## Why subsync-gate-mcp?

LLMs fail catastrophically at millisecond timecode math, overlap detection, CJK visual-width CPL/CPS calculations, and editing 500–3,000 subtitle cues without dropping lines or burning tens of thousands of tokens. `subsync-gate-mcp` replaces brittle LLM guesswork with a 100% deterministic local quality gate.

Pairs directly with [`sound-qc-mcp`](https://github.com/voni1004-png/sound-qc-mcp) for end-to-end AI media production QA (audio loudness/clipping/silence QC → subtitle timing/CPS/CPL/sync/format gate).

## Quick Start

### MCP Configuration (Claude Code, Cursor, Codex, OpenClaw)

```json
{
  "mcpServers": {
    "subsync-gate": {
      "command": "uvx",
      "args": ["subsync-gate-mcp"],
      "env": {
        "SUBSYNC_GATE_ALLOWED_DIRS": "/path/to/your/workspace"
      }
    }
  }
}
```

### CLI Usage

```bash
# Inspect metadata & stats without dumping the full file
subsync-gate inspect episode01.srt

# Run deterministic QA gate (exit 0 on PASS/WARN, 1 on FAIL)
subsync-gate audit episode01.srt --profile netflix_ko --strict

# Auto-repair overlaps, gaps, wrapping, encoding & re-audit
subsync-gate fix episode01.srt --profile netflix_ko --wrap --clamp-duration

# Convert SRT <-> VTT <-> ASS with roundtrip verification
subsync-gate convert episode01.fixed.srt --to vtt

# Cross-check translated subtitle against source for drift & CPS expansion
subsync-gate diff-sync source_en.srt translated_ko.srt --max-drift-ms 100
```

## MCP Tools (5)

| Tool | Purpose |
| :--- | :--- |
| `subsync_inspect` | Format, encoding, line endings, cue count, CPS/CPL stats, overlap count, truncated safe previews. |
| `subsync_audit` | Deterministic QA gate (`youtube`, `netflix_ko`, `netflix_en`, `shorts`, `bbc`, `custom`) with `SUB_E001`–`SUB_E012` & `SUB_W001`–`SUB_W015`. |
| `subsync_fix` | Auto-repair pipeline (shift, FPS scale, sort, overlap resolution, min gap, duration clamp, balanced wrap, split/merge, UTF-8/LF) + before/after re-audit. |
| `subsync_convert` | SRT ↔ VTT ↔ ASS conversion with inline tag mapping and mandatory roundtrip parse verification. |
| `subsync_diff_sync` | Source vs. target cue count, per-cue start/end drift, and CPS expansion ratio gate. |

## Built-in Profiles

| Profile | Max CPS | Max CPL | Mode | Max Lines | Min/Max Duration | Min Gap |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `youtube` | 20 | 42 | chars | 2 | 800–7000 ms | 0 ms |
| `netflix_ko` | 12 | 16 | chars | 2 | 833–7000 ms | 83 ms |
| `netflix_en` | 20 | 42 | chars | 2 | 833–7000 ms | 83 ms |
| `shorts` | 22 | 22 | visual_width | 2 | 500–4000 ms | 0 ms |
| `bbc` | 17 | 37 | chars | 2 | 1000–6000 ms | 80 ms |

## Security Defaults

- **Path Confinement**: Restricted to `SUBSYNC_GATE_ALLOWED_DIRS` (defaults to CWD). Blocks `..`, symlinks/junctions, UNC shares, URLs, Windows reserved names, and control/NUL characters.
- **Resource Caps**: `SUBSYNC_GATE_MAX_FILE_BYTES` (10 MB default), `SUBSYNC_GATE_MAX_CUES` (50,000 default).
- **Non-Destructive Atomic Writes**: `allow_overwrite=false` by default; writes via temporary file + `os.replace()`.
- **Safe Media Probing**: `ffprobe` runs with `shell=False` and a 10s timeout; disable completely via `SUBSYNC_GATE_ENABLE_MEDIA_PROBE=0`.

## License

MIT — see [LICENSE](LICENSE). 한국어 문서는 [README.ko.md](README.ko.md)를 참고하세요.
