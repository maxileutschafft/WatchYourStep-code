"""Geometric queries on an assembly's STEP file: which parts touch a part and where (`contacts`), what a
part runs into when moved (`move_test`), along which straight lines a part
can leave (`removal_directions`), whether a tool-sized cylinder fits
(`tool_access`).

Facts of the geometry only: no part recognition from names, no parts
catalogue, no rules or thresholds of the validator, no verdicts. Parts are
addressed by their names in the file (or by the position number those names
start with); which parts move together is the caller's statement. The
geometry helpers are in geom.py and rays.py (faces, distances, booleans, rays); none
of the validator's semantics is used.

    python -m geoquery <file.step> contacts '{"part": "4"}'
"""
