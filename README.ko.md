# subsync-gate-mcp

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-voni1004-png-subsync-gate-mcp-bd3adfb9/badge.svg)](https://www.tensorblock.co/mcp/servers/github-voni1004-png-subsync-gate-mcp-bd3adfb9)

**SRT · WebVTT · ASS 자막의 결정론적 QA 감사, 자동 보정, 포맷 변환, 번역 싱크 교차 검증을 제공하는 로컬 MCP 서버 및 CLI입니다.**

외부 시스템 바이너리 없이 순수 Python만으로 `uvx subsync-gate-mcp` 한 줄로 100% 로컬 실행됩니다. `ffprobe`가 설치된 환경에서는 영상/오디오 길이를 초과하는 자막까지 자동으로 검증합니다.

## 주요 기능 (MCP 툴 5종)

1. `subsync_inspect`: 자막 전문을 LLM 컨텍스트에 쏟아내지 않고 포맷·인코딩·줄바꿈·큐 수·CPS/CPL 통계·겹침 건수·안전 절단 미리보기(120자)를 반환합니다.
2. `subsync_audit`: `youtube`, `netflix_ko`, `netflix_en`, `shorts`, `bbc`, `custom` 프리셋 기준으로 치명적 결함(`SUB_E001`–`SUB_E012`)과 품질 경고(`SUB_W001`–`SUB_W015`)를 감사하고 `PASS`/`WARN`/`FAIL` 게이트 판정을 내립니다.
3. `subsync_fix`: 시간 이동(`shift_ms`), FPS 보정(`23.976→25.0`), 겹침 해소, 최소 간격, 길이 클램핑, 균형 줄바꿈, UTF-8/LF 정규화를 원본 보존(`allow_overwrite=false`, 원자적 쓰기)으로 수행하고 보정 전/후 재감사 결과를 반환합니다.
4. `subsync_convert`: SRT ↔ VTT ↔ ASS 변환 후 라운드트립 파싱 무결성과 타임코드 반올림 오차(<=10ms)를 자동 검증합니다.
5. `subsync_diff_sync`: 원본 자막과 번역/수정본 자막 간 큐 수 누락, 밀리초 드리프트, CPS 팽창률을 교차 검증합니다.

## 빠른 시작

```bash
# MCP 서버 실행 (stdio)
uvx subsync-gate-mcp

# CLI 감사 (통과 시 exit 0, 실패 시 exit 1)
subsync-gate audit ep01_ko.srt --profile netflix_ko --strict
subsync-gate fix ep01_ko.srt --profile netflix_ko --wrap --clamp-duration
subsync-gate convert ep01_ko.fixed.srt --to vtt
subsync-gate diff-sync ep01_en.srt ep01_ko.srt --max-drift-ms 100
```

## 보안 기본값

- `SUBSYNC_GATE_ALLOWED_DIRS` 경로 격리(미설정 시 CWD 한정), `..`·심볼릭 링크/Junction·UNC·URL·예약 디바이스명·제어문자 차단
- 파일 용량 상한(기본 10MB) 및 큐 수 상한(기본 50,000큐)
- `ffprobe` 호출 시 `shell=False`·10초 타임아웃 적용(`SUBSYNC_GATE_ENABLE_MEDIA_PROBE=0`으로 완전 비활성화 가능)

## 라이선스

MIT License
