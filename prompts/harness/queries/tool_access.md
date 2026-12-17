<!--
Tool description of tool_access (bench/construction/mcp_server.py, geoquery/tools.py).
Argument names are fixed by the code. Neutral (user, 2026-10-23).
-->

Whether a cylinder - the space a tool, a hand or a part needs - fits at a place, measured on the hand-in handin/assembly.step as it is now (file: another STEP file of your workspace). point: [x, y, z] in mm where the cylinder starts; direction: "+x", "-z", ... or [dx, dy, dz], the way its axis points; diameter and length in mm. ignore: bodies to leave out (for example the part the tool works on). The answer: free, or every body inside the cylinder, from how far along its axis and with how much volume.
