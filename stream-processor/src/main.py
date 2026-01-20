"""
Entrypoint.

Initializes logging, loads configuration, starts the stream processor.
"""

from src.config import AppConfig
from src.logging_setup import setup_logging
from src.processor import StreamProcessor

import os


def main() -> None:
    setup_logging()

    # Optional remote debug (VS Code)
    if os.getenv("DEBUGPY", "false").lower() == "true":
        import debugpy
        debug_host = os.getenv("DEBUGPY_HOST", "0.0.0.0")
        debug_port = int(os.getenv("DEBUGPY_PORT", "5678"))
        debugpy.listen((debug_host, debug_port))
        if os.getenv("DEBUGPY_WAIT", "true").lower() == "true":
            print(f"[debug] Waiting for VS Code attach on {debug_host}:{debug_port} ...")
            debugpy.wait_for_client()
            print("[debug] Client attached.")

    cfg = AppConfig.from_env()
    StreamProcessor(cfg).run_forever()


if __name__ == "__main__":
    main()