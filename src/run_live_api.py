from __future__ import annotations

import argparse
from pathlib import Path

from live_pipeline.api import create_server


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve the local Cyber TGNN AI read-only live API.")
    parser.add_argument("--db", default=str(PROJECT_ROOT / "data" / "live" / "cyber_tgnn_live.db"))
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    server = create_server(args.db, args.host, args.port)
    print(f"live_api=http://{args.host}:{args.port}")
    print("mode=read_only")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
