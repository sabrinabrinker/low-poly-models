# Roblox MCP and AI workflows

Note format: `## <id> | <title>`, then `key: value` lines (topic, depth,
parent, from_lead, sources, leads separated by ` ;; `, tags), a blank line,
then the note text. Depth 0 = seed subject.

## rbx.mcp | Roblox Studio MCP server
topic: Roblox MCP
depth: 0
parent: -
sources: https://create.roblox.com/docs/en-us/studio/mcp.md
tags: mcp, studio, ai, tooling
leads: What do the MCP tool groups cover? ;; How is the server enabled and connected? ;; How do multiple Studio instances work? ;; How does Open Cloud work through MCP? ;; What are Assistant skills?

The Roblox Studio MCP server is built into Roblox Studio and implements the Model Context Protocol, so AI clients can drive an open Studio session: explore the data model, read and edit scripts, run Luau, insert assets, playtest, and open or close places from the start page. It runs as a local process and talks to the client over stdio transport. All actions are initiated by the client. It works with any stdio-capable MCP client; quick connect supports Antigravity, Codex CLI, Claude Code, Claude Desktop, Cursor, Gemini CLI and VS Code. Security note from Roblox: a connected client can read and modify content in any place the user can open, not only the open place, so only trusted clients should connect.

## rbx.mcp.tools | Studio MCP tool groups
topic: Roblox MCP
depth: 1
parent: rbx.mcp
from_lead: What do the MCP tool groups cover?
sources: https://create.roblox.com/docs/en-us/studio/mcp.md
tags: mcp, tools
leads: How do generate_mesh and generate_procedural_model compare with Blender-made assets? ;; How does insert_asset handle models and packages? ;; How do playtest input tools support automated QA? ;; What does the subagent tool do?

Tool groups: Scripts (script_read with dot paths and line ranges, multi_edit which can create scripts, script_search fuzzy up to 10, script_grep up to 50 matches). Asset and content generation (generate_animation for R15 from a prompt or R6-to-R15 conversion up to 10 s, generate_mesh for an AI textured mesh, generate_material for a material variant, generate_procedural_model for ProceduralModels made of primitive parts with attributes and optional reference images, wait_job_finished, generate_avatar for a rigged R15 avatar, search_asset across Creator Store and inventory, insert_asset by ID, upload_image from HTTP URLs, store_image from a local file). Data model exploration (subagent with explore and playtest types, search_game_tree as a flat JSON array with depth limits, inspect_instance). Luau execution (execute_luau with datamodel_type Edit, Client or Server). Playtesting (get_studio_state, start_stop_play, get_console_output, screen_capture with optional camera and video during playtests). Player input simulation (character_navigation, user_keyboard_input, user_mouse_input). Docs and skills (http_get restricted to Roblox docs, skill). Place management (list_place, open_place, save_place which never publishes, close_place). Session management (list_roblox_studios). Feedback (submit_feedback).

## rbx.mcp.setup | Enabling and connecting the Studio MCP server
topic: Roblox MCP
depth: 1
parent: rbx.mcp
from_lead: How is the server enabled and connected?
sources: https://create.roblox.com/docs/en-us/studio/mcp.md
tags: mcp, setup

Enable it in Studio: Assistant, then the ... menu, Manage MCP Servers, turn on Enable Studio as MCP server. A green indicator shows the number of connected clients. Connect by quick connect (Assistant Settings, MCP Servers, Quick connect), by JSON config (on macOS the command is /Applications/RobloxStudio.app/Contents/MacOS/StudioMCP; on Windows cmd.exe /c %LOCALAPPDATA%\Roblox\mcp.bat) or by CLI command. Troubleshooting: restart Studio and the client, check the binary path, check JSON syntax (a missing comma breaks loading).

## rbx.mcp.instances | Multiple Studio instances and studio_id
topic: Roblox MCP
depth: 1
parent: rbx.mcp
from_lead: How do multiple Studio instances work?
sources: https://create.roblox.com/docs/en-us/studio/mcp.md
tags: mcp, studio_id

One client can connect to several running Studio instances. Every tool call carries a studio_id naming the target instance, so agents address instances explicitly instead of relying on session state. list_roblox_studios returns names, IDs and place IDs. An instance can get a new ID when its place closes, so agents re-list after close_place. Each Studio instance has at most one open place. Playtest automation also works across teleports within one experience: an agent can teleport a player, read the destination server's output and fix issues without publishing.

## rbx.mcp.harness | Building with a coding harness (Script Sync + MCP)
topic: LLM-first game development
depth: 1
parent: rbx.mcp
from_lead: How is the server enabled and connected?
sources: https://create.roblox.com/docs/en-us/ai/coding-harness.md
tags: script sync, git, workflow, claude code
leads: How does Script Sync map folders to services? ;; How does Rojo compare with Script Sync? ;; What makes a good agent context file for a game?

Roblox's recommended AI-agent setup: an AI-enabled editor (VS Code with Claude Code, or Cursor), Studio and Git. A project folder mirrors Studio services (ServerScriptService for server logic, ReplicatedStorage for shared modules, StarterPlayerScripts for client scripts). The place is saved to file as .rbxlx and excluded from Git. Script Sync (a beta, enabled under File, Beta Features) links each service to the matching folder via right-click Script Sync, Sync to; .luau files then appear as scripts. MCP covers what Script Sync can't reach, such as StarterGui and StarterPack. Verification: ask the agent to read the game tree, then run an end-to-end check using InstanceFileSyncService:GetStatus(instance) during a playtest. The tutorial builds a wave survival game one tested phase at a time from a WAVE_SURVIVAL.md context file. Lesson for LLM-first development: give the agent a synced file tree, a live-engine connection, a spec file, and Git checkpoints after each verified phase.

## rbx.mcp.opencloud | Open Cloud through the Studio MCP server
topic: Roblox MCP
depth: 1
parent: rbx.mcp
from_lead: How does Open Cloud work through MCP?
sources: Roblox Studio MCP open_cloud_invoke tool description; rbx-import-asset skill
tags: open cloud, assets, permissions
leads: Which permissions gate uploads? ;; How does asset moderation affect pipelines?

open_cloud_invoke sends authenticated requests to apis.roblox.com with the Assistant's token, limited to the Open Cloud scopes the creator granted, so no API keys are handled by the agent. Endpoints are paths under apis.roblox.com. File uploads go as multipart form data with the field fileContent; accepted asset files include fbx, glb, gltf, rbxm, rbxmx, png, jpg, tga, bmp, audio and video formats, up to 5 files of 20 MB each. Files must be inside folders shared under Assistant Settings, MCP Permissions, Local file access. Asset uploads return an operation to poll at /assets/v1/operations/{id} until done. A 403 means a scope isn't granted; a 401 should be retried once; 415 means use multipart; a 9009 or WAF block is a request-level block, not permissions.

## rbx.mcp.permissions | Assistant MCP permissions and upload folders
topic: Roblox MCP
depth: 2
parent: rbx.mcp.opencloud
from_lead: Which permissions gate uploads?
sources: get_permissions tool output for the build experiments place (2026-12-20); rbx-import-asset skill
tags: permissions, security, upload
leads: How do experience-specific permissions differ from defaults?

Permissions are per experience, with defaults that owned experiences follow until they have their own (has_own_permissions). Keys are Open Cloud scopes (open-cloud:<scope>:<op>, e.g. asset:read and asset:write for uploads) and script capabilities. Presets exist (for example balanced). Network access for scripts and an HTTP domain allowlist are separate settings. Local file uploads also require an entry in upload_directories, which only the user can add in Studio (Assistant Settings, MCP Permissions, Local file access); agents must not copy files elsewhere to get around it. Agents can ask for scope changes with request_permission_change when requests are enabled. Observed in this project: asset scopes were allowed but upload_directories stayed empty after the user believed they had added folders, so the pipeline must verify the folder list before any upload.

## rbx.mcp.moderation | Asset moderation and permanent uploads
topic: Creating assets for Roblox
depth: 2
parent: rbx.mcp.opencloud
from_lead: How does asset moderation affect pipelines?
sources: rbx-import-asset skill (Roblox Studio MCP)
tags: moderation, assets, cost
leads: How can a pipeline minimise permanent asset creation?

Uploads create permanent assets: Open Cloud can't archive or delete Model or Image assets; only the Creator Dashboard can. After upload, read moderationResult.moderationState: Approved continues; Rejected for a Model stops (don't re-upload the same file); Reviewing or other pending states should be polled every 10 to 20 seconds for a few minutes, and never worked around by uploading again, which only creates duplicates. Images that fail moderation don't block a model import; the texture stays unrepaired. Single flat-colour images tend to be rejected and add nothing, so they shouldn't be uploaded.

## rbx.mcp.minimise-uploads | Minimising permanent assets in an asset pipeline
topic: Creating assets for Roblox
depth: 3
parent: rbx.mcp.moderation
from_lead: How can a pipeline minimise permanent asset creation?
sources: rbx-import-asset skill; Importer docs (Upload to Roblox setting); lowpoly-props design
tags: cost, pipeline, palette

Tactics: validate geometry (triangle limit, watertightness) before uploading, because a failed import still leaves a permanent asset; reuse existing asset IDs; export model files without embedded images when a shared texture (such as a palette atlas) is uploaded once and assigned in Studio, so each model upload doesn't spawn image assets; skip flat-colour maps; and for iteration, Studio's Importer can import with Upload to Roblox disabled, so test imports don't add copies to the Toolbox and Asset Manager.
