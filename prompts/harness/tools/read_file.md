<!--
Tool description of read_file (bench/construction/mcp_server.py, bench/workspace.py).
The agent has no other way to read files: claude -p offers it no built-in file
tools (bench/claude_runner.py --tools), so the workspace is all it can see. The
argument name (path) is fixed by the code.
-->

Read a file from your workspace - the only files you can see. path is relative to the workspace (e.g. inputs/case/task.md); a folder (e.g. "." or inputs) lists the files in it. Images come back as images, text as text (a very long file is cut). inputs/ holds what you were given: the task and its figures, the parts catalogue and the Python helpers. Nothing outside the workspace can be read.
