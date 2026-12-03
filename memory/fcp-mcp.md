---
name: fcp-mcp
description: FCP MCP = DareDev256 fcp-mcp-server (fcpxml) on original FCP; replaced SpliceKit 2026-11-09
metadata:
  type: reference
---

Server `fcpxml` in project .mcp.json -> ~/.venvs/fcp-mcp/bin/fcp-mcp-server (v0.30.0), FCP_PROJECTS_DIR=~/Movies. Works on the ORIGINAL FCP via FCPXML + `push_to_fcp` (Open Document event) + `list_fcp_libraries`.

**Why:** SpliceKit (patched 7.5 GB FCP copy) was flaky and removed. 
**How to apply:** workflow = user does File > Export XML, Claude edits, push_to_fcp. No live timeline control (Apple has no scripting for it).
