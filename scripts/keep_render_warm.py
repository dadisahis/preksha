"""Periodically ping Preksha's lightweight Render health endpoint."""

import argparse
import time
from datetime import datetime, timezone
from urllib.error import URLError
from urllib.request import Request, urlopen


DEFAULT_URL = "https://preksha-api.onrender.com/health"


def check(url: str, timeout: float) -> bool:
    request = Request(url, headers={"User-Agent": "Preksha-health-check/1.0"})
    started = time.monotonic()
    try:
        with urlopen(request, timeout=timeout) as response:
            status = response.status
            response.read(256)
    except (URLError, TimeoutError, OSError) as error:
        print(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} ERROR {error}", flush=True)
        return False

    elapsed = time.monotonic() - started
    print(
        f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} "
        f"HTTP {status} in {elapsed:.1f}s",
        flush=True,
    )
    return 200 <= status < 300


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=DEFAULT_URL, help="HTTP endpoint to check")
    parser.add_argument(
        "--interval-seconds",
        type=int,
        default=120,
        help="delay between checks (default: 120 seconds; minimum: 60)",
    )
    parser.add_argument(
        "--timeout-seconds",
        type=float,
        default=90,
        help="request timeout (default: 90 seconds)",
    )
    parser.add_argument("--once", action="store_true", help="check once and exit")
    args = parser.parse_args()

    if args.interval_seconds < 60:
        parser.error("--interval-seconds must be at least 60")
    if args.timeout_seconds <= 0:
        parser.error("--timeout-seconds must be greater than zero")

    if args.once:
        return 0 if check(args.url, args.timeout_seconds) else 1

    print(
        f"Pinging {args.url} every {args.interval_seconds} seconds. "
        "Press Ctrl+C to stop.",
        flush=True,
    )
    try:
        while True:
            check(args.url, args.timeout_seconds)
            time.sleep(args.interval_seconds)
    except KeyboardInterrupt:
        print("\nStopped.", flush=True)
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
