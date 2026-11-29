#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/pico-studio"
exec npm run electron:start
