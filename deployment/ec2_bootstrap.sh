#!/usr/bin/env bash
set -euo pipefail

# Run as ec2-user on Amazon Linux 2023
sudo dnf update -y
sudo dnf install -y docker git
sudo systemctl enable docker
sudo systemctl start docker
sudo usermod -aG docker ec2-user

if [ ! -x /usr/local/lib/docker/cli-plugins/docker-compose ]; then
  sudo mkdir -p /usr/local/lib/docker/cli-plugins
  sudo curl -SL \
    https://github.com/docker/compose/releases/download/v2.29.7/docker-compose-linux-x86_64 \
    -o /usr/local/lib/docker/cli-plugins/docker-compose
  sudo chmod +x /usr/local/lib/docker/cli-plugins/docker-compose
fi

docker compose version

echo "Bootstrap done. Re-login (or run: newgrp docker) before starting containers."
