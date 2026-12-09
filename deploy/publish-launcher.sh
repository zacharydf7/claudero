#!/usr/bin/env bash
# Builds Launcher.exe and uploads it to the site's download page, from your PC: deploy/publish-launcher.sh
# Players who already have the client replace their Launcher.exe with it; new downloads of client.zip include it.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
host="$(cat "$repo/deploy/.server")"
out="$repo/launcher/publish"

dotnet publish "$repo/launcher/src/Launcher/Launcher.csproj" -c Release -r win-x64 -o "$out" --nologo -v quiet
scp -q "$out/Launcher.exe" "root@$host:/srv/claudero/downloads/Launcher.exe.part"
ssh "root@$host" 'mv /srv/claudero/downloads/Launcher.exe.part /srv/claudero/downloads/Launcher.exe'
echo "Published Launcher.exe"
