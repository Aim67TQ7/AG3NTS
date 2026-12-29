#!/bin/sh
set -eu
cd /home/studio-dev/flux-studio
exec /usr/bin/flock -n .process.lock .venv/bin/python deploy/launch.py >> server.log 2>&1
