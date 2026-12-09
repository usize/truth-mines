#!/bin/bash
# chain.sh pid listfile logfile : wait for pid to exit, then run mq.sh on listfile
while kill -0 $1 2>/dev/null; do sleep 15; done
exec ../mq.sh $2 > $3 2>&1
