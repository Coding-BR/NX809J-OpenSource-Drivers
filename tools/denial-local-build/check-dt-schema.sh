#!/usr/bin/env bash
set -o pipefail
cd /src/linux-perpetua
devices/check nx809j /out/build-nx809j 2>&1 | tee /out/logs/device-check-dtschema.log
status=$?
printf '%s\n' "$status" > /out/logs/device-check-dtschema.status
exit "$status"
