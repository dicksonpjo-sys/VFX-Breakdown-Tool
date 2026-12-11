"""Double-click entry point. Starts the window. (The .exe is built from this file.)"""
import multiprocessing
import sys

if __name__ == "__main__":
    multiprocessing.freeze_support()      # render workers (spawn) must start cleanly inside the packaged .exe
    from breakdown_tool.app import main
    sys.exit(main())
