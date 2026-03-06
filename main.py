import sys
import loop

if len(sys.argv) > 1:
    loop.run_once(" ".join(sys.argv[1:]))
else:
    loop.run()
