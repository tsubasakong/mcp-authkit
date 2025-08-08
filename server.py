import os
from pathlib import Path
from fastmcp import FastMCP
from dotenv import load_dotenv

try:
    # Explicitly import the provider so it is registered and available
    from fastmcp.server.auth.providers.workos import AuthKitProvider  # type: ignore
except Exception:
    AuthKitProvider = None  # type: ignore


def build_server() -> FastMCP:
    """Create a FastMCP server, enabling AuthKit when configured via env vars.

    Supported env vars (either pair works):
      - FASTMCP_SERVER_AUTH_AUTHKITPROVIDER_AUTHKIT_DOMAIN / AUTHKIT_DOMAIN
      - FASTMCP_SERVER_AUTH_AUTHKITPROVIDER_BASE_URL / BASE_URL
    """

    # Load .env next to this file (and also respect CWD .env)
    load_dotenv()
    load_dotenv(Path(__file__).with_name(".env"))

    authkit_domain = os.getenv("FASTMCP_SERVER_AUTH_AUTHKITPROVIDER_AUTHKIT_DOMAIN") or os.getenv(
        "AUTHKIT_DOMAIN"
    )
    base_url = os.getenv("FASTMCP_SERVER_AUTH_AUTHKITPROVIDER_BASE_URL") or os.getenv("BASE_URL")

    if AuthKitProvider and authkit_domain and base_url:
        auth_provider = AuthKitProvider(authkit_domain=authkit_domain, base_url=base_url)
        return FastMCP(name="AuthKit Secured App", auth=auth_provider)

    # Fallback: run without auth if not configured
    return FastMCP(name="AuthKit Secured App")


mcp = build_server()


@mcp.tool
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


if __name__ == "__main__":
    mcp.run()


