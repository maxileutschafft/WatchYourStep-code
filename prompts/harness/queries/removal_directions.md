<!--
Tool description of removal_directions (bench/construction/mcp_server.py, geoquery/tools.py).
Argument names are fixed by the code. Neutral (user, 2026-10-23).
-->

Along which straight lines parts can leave the model, everything else standing still - measured on the hand-in handin/assembly.step as it is now (file: another STEP file of your workspace). parts: the parts that move together (names as in the model, or position numbers: "3" = 3 and all its instances, "3.1" = that instance). Tried: both ways along the model axes, along the axes of the parts' round faces, and any directions you add ("+x", "-z", ... or [dx, dy, dz]). For each direction: free all the way out, or which bodies are in the way and after how many mm, nearest first. ignore: parts to leave out, as if already removed. Bodies that already share volume with the moving parts are named and left out.
