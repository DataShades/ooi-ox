"""Launch the OOI SoA mock server."""
import uvicorn
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

if __name__ == "__main__":
    uvicorn.run("soa.mock_server:app", host="0.0.0.0", port=8000, reload=False, log_level="info")
