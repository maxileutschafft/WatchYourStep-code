<!--
Tool description of interference (bench/construction/mcp_server.py, geoquery/tools.py).
Argument names are fixed by the code. Neutral: no example from a benchmark
case, no word of judgement (user, 2026-11-04: like Fusion's interference check).
-->

Which bodies share volume with each other - measured on the hand-in handin/assembly.step as it is now (file: another STEP file of your workspace). parts: check only these parts against every other body (names as in the model, or position numbers: "3" = 3 and all its instances, "3.1" = that instance); leave it out to check every pair. include_touching: also list the pairs that touch without sharing volume. For every pair: the shared volume in mm^3, where its centre lies and the box it fills. Pure geometry: nothing is inferred from names, and nothing is judged.
