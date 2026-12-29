#!/bin/sh
set -eu
research_root='/mnt/e/ai startup'
exec bwrap --unshare-all --die-with-parent --new-session \
  --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
  --proc /proc --dev /dev --tmpfs /tmp --clearenv \
  --setenv PATH /usr/bin --setenv HOME /nonexistent --setenv LANG C.UTF-8 \
  --setenv PYTHONUTF8 1 --bind "$research_root/.dist/isolated-history" /work \
  --chdir /work /usr/bin/python3 -B /work/src/reproduce.py --fetch --quick
