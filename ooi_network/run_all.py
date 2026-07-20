"""
OOI — Combined launcher.
Starts the SoA mock server and the Gateway in a single process.

Usage:
  python run_all.py

Then open client/index.html in as many browser tabs as you like.
Each tab is automatically a separate node on the network.
"""
import asyncio
import logging
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("run_all")

import uvicorn
from soa.mock_server import app as soa_app
from daemon.gateway import Gateway


async def main():
    # Start the SoA via uvicorn as a background task
    soa_config = uvicorn.Config(
        soa_app,
        host="127.0.0.1",
        port=8000,
        log_level="warning",   # quieter — gateway logs are more interesting
    )
    soa_server = uvicorn.Server(soa_config)

    gateway = Gateway({
        "soa_url": "http://localhost:8000",
        "gateway_port": 8765,
    })

    async def start_gateway():
        # Give the SoA a moment to finish binding before the gateway connects
        await asyncio.sleep(1.0)
        log.info("SoA is up — starting Gateway…")
        await gateway.start()

    log.info("Starting SoA on http://localhost:8000")
    log.info("Starting Gateway on ws://localhost:8765")
    log.info("Open client/index.html in your browser when ready.")

    await asyncio.gather(
        soa_server.serve(),
        start_gateway(),
    )


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("Shutting down.")
    finally:
        # Tear down the [ENDO-perf] VDF worker pool cleanly.
        from daemon.crypto_core import shutdown_vdf_pool
        shutdown_vdf_pool()
