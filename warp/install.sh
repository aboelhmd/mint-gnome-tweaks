#!/bin/bash
# Installs Cloudflare WARP from Cloudflare's official apt repository (Mint 22.x = Ubuntu noble).
# Run with: sudo bash install.sh
set -euo pipefail
KEY=/usr/share/keyrings/cloudflare-warp-archive-keyring.gpg
curl -fsSL https://pkg.cloudflareclient.com/pubkey.gpg | gpg --yes --dearmor --output "$KEY"
echo "deb [signed-by=$KEY] https://pkg.cloudflareclient.com/ noble main" > /etc/apt/sources.list.d/cloudflare-client.list
apt-get update
apt-get install -y cloudflare-warp
echo
echo "Installed. Now run, WITHOUT sudo:  warp-cli registration new"
