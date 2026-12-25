#!/usr/bin/env python3
"""Entry point — mirrors Stocks' run.py.

    py run.py                    API with autoreload
    py run.py --port 9000        override the port (or set PORT, which hosts inject)
"""

import argparse
import os

import uvicorn


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the portfolio backend.")
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.getenv("PORT", "8000")),
        help="port to bind (default: $PORT or 8000)",
    )
    parser.add_argument("--host", default=os.getenv("HOST", "127.0.0.1"))
    parser.add_argument("--no-reload", action="store_true", help="disable autoreload")
    args = parser.parse_args()

    print(f"  docs   http://{args.host}:{args.port}/docs")
    uvicorn.run("app.main:app", host=args.host, port=args.port, reload=not args.no_reload)


if __name__ == "__main__":
    main()
