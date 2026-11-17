#!/bin/sh
# Stop every search started from this folder. Safe to run at any time: results already found are on disk.
pkill -f "search/sweep_lift.py" 2>/dev/null
pkill -f "degree-diameter/search/bin/lift" 2>/dev/null
pkill -f "degree-diameter/search/bin/exhaust" 2>/dev/null
echo "stopped"
