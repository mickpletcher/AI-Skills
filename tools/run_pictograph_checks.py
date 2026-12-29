"""Required pictograph validation gate; no installs, native host calls or silent suite skips."""
import importlib.metadata
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "master-skills/social-media-pictograph"


def main():
    try:
        import PIL
        version = tuple(int(x) for x in PIL.__version__.split(".")[:2])
        if version < (10, 1):
            raise ValueError("Pillow 10.1+ required")
    except (ImportError, ValueError) as exc:
        print(f"Required pictograph test dependency unavailable: {exc}", file=sys.stderr)
        return 2
    suite = unittest.defaultTestLoader.discover(str(MASTER / "tests"))
    if suite.countTestCases() < 32:
        print("Expected complete pictograph feature suite, not an empty/subset run", file=sys.stderr)
        return 2
    print(f"Pictograph test gate: Python {sys.version.split()[0]}, Pillow {importlib.metadata.version('Pillow')}", flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    unexpected = [(str(test), reason) for test, reason in result.skipped
                  if not str(test).startswith("test_optional_explicit_latin_font ")]
    if unexpected:
        print(f"Unexpected skips: {unexpected}", file=sys.stderr)
    return 0 if result.wasSuccessful() and not unexpected else 1


if __name__ == "__main__":
    sys.exit(main())
