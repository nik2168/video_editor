#!/bin/sh
# sh heavy.sh <command...>   one heavy job at a time (8 GB Mac): renders, voice, Whisper wait for each other; Mac kept awake
exec lockf -k /tmp/heavy3d.lock caffeinate -i "$@"
