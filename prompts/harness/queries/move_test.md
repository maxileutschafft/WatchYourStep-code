<!--
Tool description of move_test (bench/construction/mcp_server.py, geoquery/tools.py).
Argument names are fixed by the code. Neutral (user, 2026-10-23).
-->

Move parts along a straight line, everything else standing still, and see what they run into - measured on the hand-in handin/assembly.step as it is now (file: another STEP file of your workspace). parts: the parts that move together (names as in the model, or position numbers: "3" = 3 and all its instances, "3.1" = that instance). direction: "+x", "-z", ... or [dx, dy, dz]. distance: how far in mm (leave it out to go as far as the model reaches). ignore: parts to leave out, as if removed. The answer lists each body met, after how many mm and where, nearest first. Bodies that already share volume with the moving parts at the start are named and left out. Distances to about 0.1 mm; faces that only slide along each other do not count.
