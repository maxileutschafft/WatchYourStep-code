<!--
Tool description of contacts (bench/construction/mcp_server.py, geoquery/tools.py).
Argument names are fixed by the code. Neutral: no example from a benchmark
case, no word of judgement (user, 2026-10-23).
-->

Which bodies touch a part, or come within max_gap mm of it, and how - measured on the hand-in handin/assembly.step as it is now (file: another STEP file of your workspace). part: the part's name as in the model, or the position number its name starts with ("3" = 3 and all its instances 3.1, 3.2, ...; "3.1" = that instance; a component's bodies count as one part). For every neighbour: touching or the distance; facing plane faces with their normal, position, gap and overlapping area; coaxial cylindrical faces with both diameters, the radial clearance or overlap and the axial length they share; shared volume where the bodies overlap; or an edge or point contact. Pure geometry: nothing is inferred from names, and nothing is judged.
