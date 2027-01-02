#!/usr/bin/env bash
# Make the release portable before archiving it. Only touches release metadata.
set -euo pipefail
release=${1:?usage: finalize-release.sh RELEASE_DIR}
test -f "$release/manifest.json"
cd "$release"
for link in modules-root/lib/modules/*/build modules-root/lib/modules/*/source; do
    [ ! -L "$link" ] || rm -- "$link"
done
find modules-root -type f -name '*.ko*' -print0 | sort -z | \
    xargs -0 -r sha256sum > artifacts/modules.sha256
python3 - <<'PY'
import hashlib, json, pathlib
manifest = pathlib.Path('manifest.json')
data = json.loads(manifest.read_text())
data['artifacts_sha256'] = {
    str(p): hashlib.file_digest(p.open('rb'), 'sha256').hexdigest()
    for p in sorted(pathlib.Path('artifacts').iterdir()) if p.is_file()
}
manifest.write_text(json.dumps(data, indent=2) + '\n')
PY
sha256sum -c --quiet artifacts/modules.sha256
printf 'Release metadata and module checksums verified.\n'
