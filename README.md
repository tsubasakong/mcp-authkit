## AuthKit-secured FastMCP server (uv-managed)

This repo contains a minimal [FastMCP 2.x] server secured with WorkOS AuthKit using the Remote OAuth flow.

- Guide followed: [AuthKit 🤝 FastMCP](https://gofastmcp.com/integrations/authkit)
- FastMCP intro: [Welcome to FastMCP 2.0](https://gofastmcp.com/getting-started/welcome)

### Requirements
- Python 3.10+
- `uv` package manager (recommended). Install instructions: `https://docs.astral.sh/uv/`.

### Install deps
```bash
uv sync
```

### Configure AuthKit
You can use a `.env` file in the project root (loaded automatically by `server.py`). Replace with your values from the WorkOS dashboard:

```env
FASTMCP_SERVER_AUTH=AUTHKIT
FASTMCP_SERVER_AUTH_AUTHKITPROVIDER_AUTHKIT_DOMAIN="https://your-project-12345.authkit.app"
FASTMCP_SERVER_AUTH_AUTHKITPROVIDER_BASE_URL="http://localhost:8002"
```

Notes:
- The server also accepts short names `AUTHKIT_DOMAIN` and `BASE_URL` in `.env`.
- `BASE_URL` must match the publicly reachable URL (port included). For dev here: `http://localhost:8002`.

### Run the server (HTTP transport)
```bash
uv run fastmcp run server.py --transport http --port 8002
```

### Test with the client
In a separate terminal (once the server is running):

```bash
uv run python client_test.py
```

This will trigger the OAuth flow handled by AuthKit and then call the demo `add` tool.

### Files
- `server.py`: FastMCP server using env-driven AuthKit config
- `client_test.py`: Minimal client using OAuth
- `pyproject.toml`: uv/PEP 621 project metadata and dependency on `fastmcp>=2.11.0`

### Alternate: configure provider in code
If you prefer code-based configuration, you can instantiate the provider directly (from the guide):

```python
from fastmcp import FastMCP
from fastmcp.server.auth.providers.workos import AuthKitProvider

auth_provider = AuthKitProvider(
    authkit_domain="https://your-project-12345.authkit.app",
    base_url="http://localhost:8000",
)

mcp = FastMCP(name="AuthKit Secured App", auth=auth_provider)
```

[FastMCP 2.x]: https://gofastmcp.com/getting-started/welcome


### Production deployment

Set up a public HTTPS URL and run the server behind a reverse proxy. Ensure `BASE_URL` is the public origin, e.g., `https://mcp.example.com`.

1) Environment
- Prefer system environment or an env file managed by your init system (rather than a project `.env`). Example `/etc/authkit-mcp.env`:

```env
FASTMCP_SERVER_AUTH=AUTHKIT
FASTMCP_SERVER_AUTH_AUTHKITPROVIDER_AUTHKIT_DOMAIN="https://your-project-12345.authkit.app"
FASTMCP_SERVER_AUTH_AUTHKITPROVIDER_BASE_URL="https://mcp.example.com"
```

2) Run the app as a service (systemd example)

```ini
[Unit]
Description=AuthKit-secured FastMCP
After=network-online.target

[Service]
User=ubuntu
WorkingDirectory=/opt/authkit-mcp
EnvironmentFile=/etc/authkit-mcp.env
ExecStart=/usr/local/bin/uv run fastmcp run server.py --transport http --host 127.0.0.1 --port 8080
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

Commands:
```bash
sudo systemctl daemon-reload
sudo systemctl enable authkit-mcp
sudo systemctl start authkit-mcp
sudo systemctl status authkit-mcp
```

3) Reverse proxy (choose one)

- Nginx (TLS termination + proxy to 127.0.0.1:8080):
```nginx
server {
    server_name mcp.example.com;
    listen 443 ssl http2;
    # ssl_certificate ...; ssl_certificate_key ...;

    location /mcp/ {
        proxy_pass http://127.0.0.1:8080/mcp/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_buffering off;           # important for SSE
        proxy_read_timeout 3600s;
    }
}
```

- Caddy:
```caddyfile
mcp.example.com {
    encode gzip
    reverse_proxy 127.0.0.1:8080 {
        header_up Host {host}
        header_up X-Forwarded-Proto https
        flush_interval -1s     # keep SSE flowing
    }
}
```

4) Verify
- Set `FASTMCP_SERVER_AUTH_AUTHKITPROVIDER_BASE_URL` to `https://mcp.example.com` (exactly how clients reach you)
- Restart the service, then test:
```bash
curl -i https://mcp.example.com/mcp/
```
Expect 401 without a Bearer token when AuthKit is enforced.

### Testing in production
- Python client (OAuth flow):
```python
from fastmcp import Client
import asyncio

async def main():
    async with Client("https://mcp.example.com/mcp/", auth="oauth") as client:
        print(await client.ping())

asyncio.run(main())
```

- MCP Inspector:
  - URL: `https://mcp.example.com/mcp/`
  - If 401, add `Authorization: Bearer <token>` header.

References:
- AuthKit + FastMCP: https://gofastmcp.com/integrations/authkit
- FastMCP basics: https://gofastmcp.com/getting-started/welcome

### Deploy to Render (Docker)

This repo includes a `Dockerfile` and `render.yaml` for Render.

Steps:
1. Push this repo to GitHub.
2. In Render, click New → Web Service → Connect the repo.
3. Render will build using the Dockerfile. Set environment variables:
   - `FASTMCP_SERVER_AUTH=AUTHKIT`
   - `FASTMCP_SERVER_AUTH_AUTHKITPROVIDER_AUTHKIT_DOMAIN=<your AuthKit domain>`
   - `FASTMCP_SERVER_AUTH_AUTHKITPROVIDER_BASE_URL=https://<your Render service host>`
4. Deploy. Render sets `PORT`; the container listens on it and serves at `/mcp/`.

Notes:
- After the first deploy, copy the public URL Render gives you and set it as the exact `BASE_URL` value.
- Health check path is `/mcp/`. Without a token you may see 401, which is expected when AuthKit is enforced.



