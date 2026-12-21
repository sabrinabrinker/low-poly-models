# Blender MCP

## blmcp | Blender Lab MCP server
topic: Blender MCP
depth: 0
parent: -
from_lead: What tools does the Blender Lab MCP server provide?
sources: local install: ~/Library/Application Support/Claude/Claude Extensions/ant.dir.gh.blender.blender-mcp (manifest.json, README.md, blmcp/tools) ; ~/Library/Application Support/Blender/5.3/extensions/lab_blender_org/mcp (blender_manifest.toml, mcp_to_blender_server.py, cli.py, weak_sandbox.py) ; https://www.blender.org/lab/mcp-server/ (403 to automated fetch)
tags: blender, mcp, blender lab, add-on
leads: How does the add-on talk to the MCP server? ;; What does the weak sandbox block? ;; How does background mode differ from the interactive add-on? ;; How does the official server differ from the community blender-mcp?

The official Blender MCP comes from Blender Lab (GPL-3.0-or-later) in two parts. The MCP server (Claude extension "Blender" 1.0.1, a uv-run Python package, Python 3.10+; also pip install git+https://projects.blender.org/lab/blender_mcp.git) talks to the LLM client. The Blender add-on "MCP" (v1.0.3, requires Blender 5.1+, installed from the lab.blender.org extensions repository) runs inside Blender. Its pitch is a natural-language interface to the Python API plus the full API reference and user manual bundled as RST resources so the model reads current documentation. README examples: fixing data-block name typos, finding which objects use a material, and finding polygon-heavy small objects using the evaluated depsgraph.

## blmcp.arch | Add-on and server architecture
topic: Blender MCP
depth: 1
parent: blmcp
from_lead: How does the add-on talk to the MCP server?
sources: lab_blender_org/mcp/mcp_to_blender_server.py, __init__.py, blender_manifest.toml
tags: tcp, port 9876, timer, main thread
leads: Why must Blender code run on the main thread?

The add-on opens a local TCP socket server (manifest permission: "Runs a local TCP socket server for MCP client communication"), default port 9876, configurable 1024 to 65535 with a host setting in preferences, plus Start/Stop operators and Auto Start. Requests are processed from a main-thread timer that ticks every 0.05 s when active and every 1 s after 5 s idle, because bpy calls must run on Blender's main thread. Long tasks can return deferred responses polled with check_is_finished in interactive mode. Startup respects Blender's global Allow Online Access setting, so the server fails to start when online access is off.

## blmcp.mainthread | Blender main-thread constraint
topic: Blender MCP
depth: 2
parent: blmcp.arch
from_lead: Why must Blender code run on the main thread?
sources: Blender Python API docs (bpy is not thread-safe; use bpy.app.timers) ; lab_blender_org/mcp/mcp_to_blender_server.py
tags: threads, timers, bpy

Blender's data and UI aren't thread-safe; scripts from other threads must hand work to the main thread, typically with bpy.app.timers. Consequences for agents: each MCP call blocks Blender's UI while it runs, long operations (renders, big bakes) should be split or deferred, and code that loops forever freezes Blender. Background-mode Blender has no UI to freeze, so heavy batch work (building and exporting many props) suits a background process.

## blmcp.tools | Blender MCP tools
topic: Blender MCP
depth: 1
parent: blmcp
from_lead: What tools does the Blender Lab MCP server provide?
sources: ant.dir.gh.blender.blender-mcp/blmcp/tools directory listing ; tool descriptions in this session
tags: tools, execute_blender_code, screenshots, docs search
leads: Which Blender MCP tools give visual feedback?

Tools: execute_blender_code (run Python in the live Blender; described as a last resort when no dedicated tool fits) and execute_blender_code_for_cli (background Blender, needs BLENDER_PATH); summaries: get_objects_summary, get_object_detail_summary, get_blendfile_summary_datablocks, _missing_files, _of_linked_libraries, _path_info, _usage_guess (each with a _for_cli twin); views: get_screenshot_of_window_as_image, get_screenshot_of_window_as_json, get_screenshot_of_area_as_image, render_thumbnail_to_path, render_viewport_to_path; navigation: jump_to_tab_by_name, jump_to_tab_by_space_type, jump_to_view3d_object_by_name, jump_to_view3d_object_data_by_name; docs: search_api_docs, get_python_api_docs, search_manual_docs. The server's instructions stress respecting existing names, inspecting before assuming, not modifying destructively without confirmation, setting mode, active object and selection explicitly, updating the depsgraph before reading computed values, and flushing bmesh edits.

## blmcp.visual | Visual feedback loops through Blender MCP
topic: LLM-first game development
depth: 2
parent: blmcp.tools
from_lead: Which Blender MCP tools give visual feedback?
sources: blmcp/tools listing ; https://arxiv.org/html/2606.01057v1 (3DCodeBench) ; https://arxiv.org/html/2504.01786v1 (BlenderGym)
tags: renders, screenshots, visual critique, verification
leads: What do code-based 3D benchmarks teach about verification?

render_thumbnail_to_path and render_viewport_to_path produce images an agent can inspect, and window and area screenshots show the UI. Research suggests using renders for checklist questions (is the handle attached? does it read as a barrel?) from a fixed set of angles, not as the sole quality signal: in 3DCodeBench, visual self-critique changed similarity scores by under 0.01 while geometric checks matter more. Judges comparing renders agreed with humans more than judges reading code (about 63% versus 54%).

## blmcp.sandbox | The weak sandbox
topic: Blender MCP
depth: 1
parent: blmcp
from_lead: What does the weak sandbox block?
sources: lab_blender_org/mcp/weak_sandbox.py
tags: sandbox, safety, exec

LLM code runs through exec() inside a WeakSandboxForLLM context manager that temporarily overrides some functions, for example making sys.exit() raise "sys.exit() is not allowed in LLM-generated code". Its docstring states it is not a real sandbox: it is guidance enforced in code because prompt instructions can drop out of the context window, and a motivated model or user can work around it. Practical meaning: anything Python can do, the agent can do, so safety depends on the agent's own care and the user's oversight.

## blmcp.cli | Background mode
topic: Blender MCP
depth: 1
parent: blmcp
from_lead: How does background mode differ from the interactive add-on?
sources: lab_blender_org/mcp/cli.py ; lab_blender_org/mcp/__init__.py
tags: background, cli, batch
leads: How should batch prop builds use background Blender?

blender --background file.blend --command blender_mcp starts the bridge without a UI (with --host and --port options); the Start operator refuses to run in background mode and points to this command. Deferred responses aren't supported in background mode, so each request must finish synchronously. The server's *_for_cli tools launch Blender themselves when BLENDER_PATH is set.

## blmcp.batch | Batch prop builds in background Blender
topic: Creating assets for Roblox
depth: 2
parent: blmcp.cli
from_lead: How should batch prop builds use background Blender?
sources: lowpoly-props scripts/build_prop.py ; test run of 4 recipes in background mode
tags: batch, background, cli, export

Running /Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/build_prop.py -- <recipe> --export builds, checks and exports without touching the user's open scene and prints a machine-readable LOWPOLY {json} line, exiting non-zero on failure. This suits building many variants (all recipes with --all) and CI-like checks; the live MCP session is better for interactive preview where the user watches the result in their viewport.

## blmcp.community | Official server versus community blender-mcp
topic: Blender MCP
depth: 1
parent: blmcp
from_lead: How does the official server differ from the community blender-mcp?
sources: https://mcpplaygroundonline.com/blog/blender-mcp-server ; https://mcpservers.org/servers/blender-mcp
tags: community, blender-mcp, comparison

The community project, formerly blender-mcp and now "MCP for Blender", is unaffiliated with the Blender Foundation and predates the official server; it adds integrations such as asset-library downloads and AI generation services. The two use different add-ons and protocols, so a client configured for one fails against the other. The official server focuses on Python execution, scene inspection, screenshots and bundled documentation, and follows Blender's online-access gate.
