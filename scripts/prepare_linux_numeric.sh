#!/bin/sh
set -eu
research_root='/mnt/e/ai startup'
/usr/bin/python3 -m venv "$research_root/.dist/linux-env"
"$research_root/.dist/linux-env/bin/python" -m pip install --only-binary=:all: numpy==2.3.5
"$research_root/.dist/linux-env/bin/python" -m pip freeze
