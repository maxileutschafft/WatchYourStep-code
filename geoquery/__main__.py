"""python -m geoquery <file.step> <tool> '<json arguments>'  - one query, printed."""
import json
import sys
import time

from .model import Model, QueryError
from .tools import TOOLS


def main() -> int:
    if len(sys.argv) != 4 or sys.argv[2] not in TOOLS:
        print(__doc__ + "\ntools: " + ", ".join(TOOLS))
        return 2
    t0 = time.time()
    m = Model(sys.argv[1])
    t1 = time.time()
    try:
        print(TOOLS[sys.argv[2]](m, **json.loads(sys.argv[3])))
    except QueryError as exc:
        print(f"{sys.argv[2]}: {exc}")
    print(f"(load {t1 - t0:.1f} s, query {time.time() - t1:.1f} s)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
