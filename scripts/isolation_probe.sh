#!/bin/sh
set -eu
research_root='/mnt/e/ai startup'
exec bwrap --unshare-all --die-with-parent --new-session \
  --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
  --proc /proc --dev /dev --tmpfs /tmp --clearenv \
  --setenv PATH /usr/bin --setenv HOME /nonexistent --setenv LANG C.UTF-8 \
  --ro-bind "$research_root/scripts/isolation_probe.py" /probe.py \
  /usr/bin/python3 -I -B /probe.py
