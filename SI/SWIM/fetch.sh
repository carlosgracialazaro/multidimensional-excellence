#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p raw
while IFS=, read -r year city url hash; do
    if [ "$year" = year ]; then continue; fi
    hash=$(printf '%s' "$hash" | tr -d '\r')
    path="raw/$year.${url##*.}"
    if [ ! -f "$path" ]; then
        curl --fail --location --retry 2 --silent --show-error "$url" -o "$path.tmp.$$"
        printf '%s  %s\n' "$hash" "$path.tmp.$$" | sha256sum --check
        mv "$path.tmp.$$" "$path"
    fi
    printf '%s  %s\n' "$hash" "$path" | sha256sum --check
done <sources.csv
