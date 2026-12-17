<!--
Tool description of run (bench/construction/mcp_server.py, bench/sandbox.py).
The limits it states are the sandbox's: change them there and here together.
The argument name (command) is fixed by the code. The package list is the
environment's (envs/cad-2026-11/requirements.in).
-->

Run a shell command in your workspace, e.g. `python build.py` or `python -c "..."` - to build the assembly and for calculations. `python` is Python 3.11 with build123d, numpy, scipy, pint, sympy, networkx, shapely, trimesh, manifold3d and the helpers `fab` (catalog_query, insert_part, export, load). The command runs in a sandbox: no network, it can read and write only inside your workspace (inputs/ read-only), and it is killed after the time limit. Returns the exit code, stdout and stderr (long output is cut - print what you need, not whole arrays).
