#!/bin/sh
set -eu
research_root='/mnt/e/ai startup'
exec bwrap --unshare-all --die-with-parent --new-session \
  --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
  --proc /proc --dev /dev --tmpfs /tmp --clearenv \
  --setenv PATH /venv/bin:/usr/bin --setenv HOME /nonexistent --setenv LANG C.UTF-8 \
  --setenv PYTHONUTF8 1 --ro-bind "$research_root/.dist/linux-env" /venv \
  --bind "$research_root/.dist/isolated-legacy-full" /work --chdir /work \
  /venv/bin/python -B /work/src/reproduce.py --fetch
