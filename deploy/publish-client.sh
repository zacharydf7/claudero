#!/usr/bin/env bash
# Zips a working game client with the launcher and uploads it as the site's client.zip, from your PC:
#   deploy/publish-client.sh "C:/Games/ClaudeRO"
# Only needed when the base client changes (a new Ragexe or GRF); everything else ships as a patch.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
host="$(cat "$repo/deploy/.server")"
client="${1:?Usage: deploy/publish-client.sh <client-folder>}"
[ -f "$client/data.grf" ] || { echo "$client doesn't look like a game client (no data.grf)." >&2; exit 1; }

portal_host="$(ssh "root@$host" "grep '^PORTAL_HOST=' /opt/claudero/deploy/.env | cut -d= -f2")"
out="$repo/launcher/publish"
dotnet publish "$repo/launcher/src/Launcher/Launcher.csproj" -c Release -r win-x64 -o "$out" --nologo -v quiet
printf '{\n  "manifestUrl": "https://%s/patch/manifest.json"\n}\n' "$portal_host" > "$out/launcher.json"

staging="$(mktemp -d)"
trap 'rm -rf "$staging"' EXIT
zip="$staging/client.zip"
echo ">> Zipping $client (several minutes for ~5 GB)"
python -I "$repo/deploy/make-client-zip.py" "$client" "$out" "$zip"

echo ">> Uploading $(du -h "$zip" | cut -f1) (this depends on your upload speed)"
scp "$zip" "root@$host:/srv/claudero/downloads/client.zip.part"
ssh "root@$host" 'mv /srv/claudero/downloads/client.zip.part /srv/claudero/downloads/client.zip'
echo "Published client.zip"
