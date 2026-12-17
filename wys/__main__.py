"""python -m wys <command> ...

    run      run the harness on one task        (python -m wys.run --help)
    submit   upload hand-ins to the server      (python -m wys.submit --help)
    variants list the variants / build-env      (python -m wys.variants list)
"""
import sys


def main() -> int:
    cmd, rest = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("", [])
    sys.argv = [f"wys {cmd}", *rest]
    if cmd == "run":
        from .run import main as m
    elif cmd == "submit":
        from .submit import main as m
    elif cmd == "variants":
        from .variants import main as m
    else:
        print(__doc__)
        return 2
    return m()


if __name__ == "__main__":
    raise SystemExit(main())
