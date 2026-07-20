"""
Launch the OOI Gateway.

The Gateway is a single process that accepts any number of browser clients
on ws://localhost:8765.  Each connecting client automatically receives its
own node identity and cryptographic state.

Requires the SoA to be running first:
  python run_soa.py        (separate terminal)
  python run_gateway.py    (this terminal)

Or use run_all.py to start both in one command.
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

from daemon.gateway import Gateway


async def main():
    gw = Gateway({
        "soa_url": "http://localhost:8000",
        "gateway_port": 8765,
    })
    await gw.start()


if __name__ == "__main__":
    asyncio.run(main())
