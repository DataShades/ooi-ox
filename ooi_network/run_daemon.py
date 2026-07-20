"""
Launch an OOI Node Daemon.

Usage:
  python run_daemon.py --display-name Alice
  python run_daemon.py --display-name Bob --client-port 8767
  python run_daemon.py --display-name Charlie --client-port 8768

Each instance gets a random node_id unless --node-id is specified.
The --client-port must be unique per daemon on the same machine.
"""
import asyncio
import argparse
import uuid
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from daemon.daemon import OOIDaemon


def main():
    parser = argparse.ArgumentParser(description="OOI Node Daemon")
    parser.add_argument("--node-id", default=None, help="Unique node identifier")
    parser.add_argument("--display-name", default=None, help="Human-readable name shown in chat")
    parser.add_argument("--soa-url", default="http://localhost:8000", help="SoA base URL")
    parser.add_argument("--client-port", type=int, default=8766, help="Local UI WebSocket port")
    args = parser.parse_args()

    node_id = args.node_id or f"node_{uuid.uuid4().hex[:6]}"
    display_name = args.display_name or node_id

    cfg = {
        "node_id": node_id,
        "display_name": display_name,
        "soa_url": args.soa_url,
        "client_port": args.client_port,
    }

    print(f"[OOI Daemon] node_id={node_id}  display_name={display_name}")
    print(f"[OOI Daemon] SoA={args.soa_url}  UI WebSocket=ws://localhost:{args.client_port}")
    print(f"[OOI Daemon] Open client/index.html in your browser to connect.")
    print()

    daemon = OOIDaemon(cfg)
    asyncio.run(daemon.start())


if __name__ == "__main__":
    main()
