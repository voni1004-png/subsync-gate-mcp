"""Real MCP stdio client-server end-to-end tests for subsync-gate-mcp."""

from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def test_mcp_stdio_all_5_tools_e2e(tmp_path: Path) -> None:
    srt_a = tmp_path / "ep01_en.srt"
    srt_a.write_text(
        "1\n00:00:01,000 --> 00:00:03,500\nHello world.\n\n"
        "2\n00:00:03,000 --> 00:00:05,500\nOverlapping second line.\n",
        encoding="utf-8",
    )

    async def _run() -> None:
        env = dict(os.environ)
        env["SUBSYNC_GATE_ALLOWED_DIRS"] = str(tmp_path)
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "subsync_gate_mcp.server"],
            env=env,
        )
        async with stdio_client(params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                tools_res = await session.list_tools()
                names = sorted(t.name for t in tools_res.tools)
                assert names == [
                    "subsync_audit",
                    "subsync_convert",
                    "subsync_diff_sync",
                    "subsync_fix",
                    "subsync_inspect",
                ]

                # 1. inspect
                ins_res = await session.call_tool("subsync_inspect", {"path": str(srt_a)})
                ins = json.loads(ins_res.content[0].text)
                assert ins["gate"]["passed"] is True
                assert ins["stats"]["overlap_count"] == 1

                # 2. audit (must fail due to overlap)
                aud_res = await session.call_tool("subsync_audit", {"path": str(srt_a), "profile": "youtube"})
                aud = json.loads(aud_res.content[0].text)
                assert aud["gate"]["passed"] is False
                assert "SUB_E006_TIMECODE_OVERLAP" in aud["summary"]["counts_by_code"]

                # 3. fix
                fix_res = await session.call_tool("subsync_fix", {"path": str(srt_a), "profile": "youtube"})
                fix = json.loads(fix_res.content[0].text)
                assert fix["gate"]["passed"] is True
                fixed_path = fix["output_path"]

                # 4. convert
                cvt_res = await session.call_tool("subsync_convert", {"path": fixed_path, "target_format": "vtt"})
                cvt = json.loads(cvt_res.content[0].text)
                assert cvt["gate"]["passed"] is True
                assert cvt["verification"]["roundtrip_parse_ok"] is True

                # 5. diff_sync
                dif_res = await session.call_tool(
                    "subsync_diff_sync",
                    {"source_path": fixed_path, "target_path": cvt["output_path"], "max_drift_ms": 10},
                )
                dif = json.loads(dif_res.content[0].text)
                assert dif["gate"]["passed"] is True
                assert dif["gate"]["verdict"] == "PASS"

    asyncio.run(_run())
