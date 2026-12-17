"""A long-lived query process: one JSON request per line on stdin, one JSON
answer per line on stdout. The model of the last STEP file stays loaded
(with its meshes), so further questions about an unchanged model are quick.

    request  {"step": "/abs/model.step", "tool": "contacts", "args": {...}}
    answer   {"ok": true, "text": "...", "seconds": 1.2}
             (view: args carry "out", the PNG to write; the answer adds "image")
"""
from __future__ import annotations

import json
import sys
import time
import traceback


def main() -> int:
    from .model import Model, QueryError
    from .render import view
    from .tools import TOOLS
    tools = {**TOOLS, "view": view}
    model = None
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        t0 = time.time()
        try:
            req = json.loads(line)
            if model is None or str(model.path) != req["step"]:
                model = Model(req["step"])
            fn = tools[req["tool"]]
            got = fn(model, **(req.get("args") or {}))
            ans = {"ok": True, **got} if isinstance(got, dict) else {"ok": True, "text": got}
        except QueryError as exc:
            ans = {"ok": True, "text": f"{req.get('tool', 'query')}: {exc}"}
        except TypeError as exc:
            ans = {"ok": True, "text": f"{req.get('tool', 'query')}: arguments - {exc}"}
        except Exception as exc:
            ans = {"ok": False, "text": f"{type(exc).__name__}: {exc}", "trace": traceback.format_exc()[-3000:]}
        ans["seconds"] = round(time.time() - t0, 2)
        sys.stdout.write(json.dumps(ans) + "\n")
        sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
