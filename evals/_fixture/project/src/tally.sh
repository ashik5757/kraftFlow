#!/bin/sh
# tally - named counters in one text file.
here=$(dirname "$0")
. "$here/store.sh"
case "$1" in
  add)  store_add "$2" ;;
  show) store_show ;;
  *)    echo "usage: tally add <name> | show" >&2; exit 2 ;;
esac
