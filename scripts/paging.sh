#!/usr/bin/env bash
# Project by Mehrdad Navid. Live paging is opt-in.
set -euo pipefail
event="${1:-}"
mode="${2:-}"
case "$event" in azan|salavat) ;; *) echo "Usage: paging.sh azan|salavat [--execute]" >&2; exit 2;; esac
case "$mode" in ""|--execute) ;; *) echo "Unknown mode" >&2; exit 2;; esac
config="${AZAN_CONFIG:-/etc/issabel-auto-azan/paging.conf}"
[[ -r "$config" ]] || { echo "Missing configuration: $config" >&2; exit 2; }
# This file is trusted shell configuration; restrict its write permissions.
source "$config"
: "${PAGING_GROUP:?Configure your test paging group}"
: "${PAGING_CONTEXT:=app-pagegroups}"
: "${ASTERISK_BIN:=/usr/sbin/asterisk}"
if [[ "$event" == azan ]]; then audio="${AZAN_AUDIO:?Configure AZAN_AUDIO}"; else audio="${SALAVAT_AUDIO:?Configure SALAVAT_AUDIO}"; fi
[[ "$PAGING_GROUP" =~ ^[0-9]+$ && "$PAGING_CONTEXT" =~ ^[A-Za-z0-9_-]+$ && "$audio" =~ ^[A-Za-z0-9_/-]+$ && "$audio" != /* && "$audio" != *..* ]] || { echo "Invalid paging or sound identifier" >&2; exit 2; }
command="channel originate Local/${PAGING_GROUP}@${PAGING_CONTEXT} application Playback ${audio}"
if [[ "$mode" != --execute ]]; then printf 'DRY RUN: %s\n' "$command"; exit 0; fi
output="$("$ASTERISK_BIN" -rx "$command")"
printf '%s\n' "$output"
if grep -Eiq 'no such command|failed|unable to|error' <<< "$output"; then exit 1; fi
