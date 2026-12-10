#!/bin/sh
set -eu
mkdir -p "$ASSX_DATA_DIR"
chown www-data:www-data "$ASSX_DATA_DIR"
chmod 700 "$ASSX_DATA_DIR"
a2dismod mpm_event mpm_worker
a2enmod mpm_prefork
apache2ctl configtest
exec apache2-foreground
