#!/bin/sh
set -eu
mkdir -p "$ASSX_DATA_DIR"
chown www-data:www-data "$ASSX_DATA_DIR"
chmod 700 "$ASSX_DATA_DIR"
exec apache2-foreground
