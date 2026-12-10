"""Entry point for `python -m determinationdata_risk_desk`.

Runs the MCP stdio server, so the package can be wired into an MCP client as:

    command: python
    args: ["-m", "determinationdata_risk_desk"]
"""

from .mcp_server import main

if __name__ == "__main__":
    main()
