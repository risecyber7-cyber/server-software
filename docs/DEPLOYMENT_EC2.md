# EC2 Deployment (Amazon Linux / ec2-user)

## 1. Prerequisites
- EC2 instance with public IP / Elastic IP
- Security Group inbound rules:
  - `22/tcp` from your IP
  - `80/tcp` from `0.0.0.0/0`
  - `443/tcp` from `0.0.0.0/0`

## 2. Install Docker + Compose plugin
```bash
sudo dnf update -y
sudo dnf install -y docker git
sudo systemctl enable docker
sudo systemctl start docker
sudo usermod -aG docker ec2-user
newgrp docker
sudo mkdir -p /usr/local/lib/docker/cli-plugins
sudo curl -SL https://github.com/docker/compose/releases/download/v2.29.7/docker-compose-linux-x86_64 -o /usr/local/lib/docker/cli-plugins/docker-compose
sudo chmod +x /usr/local/lib/docker/cli-plugins/docker-compose
docker compose version
```

## 3. Clone and configure
```bash
git clone <your-repo-url> aegisscan
cd aegisscan
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Set secure values:
```bash
# backend/.env
SECRET_KEY=<strong-random-secret>
CORS_ORIGINS=http://<EC2_PUBLIC_IP>,https://<your-domain>
```

```bash
# .env
NEXT_PUBLIC_API_BASE_URL=/api/v1
```

## 4. Start stack
```bash
cd deployment
docker compose --env-file ../.env up -d --build
```

## 5. Verify
```bash
docker compose ps
curl http://<EC2_PUBLIC_IP>/health
```

## 6. Optional TLS
- Use domain + ACM/ALB or certbot-based Nginx certificate provisioning.
- Update `deployment/nginx/nginx.conf` server blocks for TLS termination.
