"""python -m vpa demo | serve [port]"""
import sys

from . import pipeline, web

command = sys.argv[1] if len(sys.argv) > 1 else ""
if command == "demo":
    pipeline.run_demo(pipeline.ROOT / "examples")
elif command == "serve":
    web.serve(int(sys.argv[2]) if len(sys.argv) > 2 else 8765)
else:
    print(__doc__)
