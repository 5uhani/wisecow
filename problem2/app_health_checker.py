#!/usr/bin/env python3
"""Application Health Checker.

Checks an application's URL and reports UP or DOWN based on the HTTP status
code. 2xx/3xx = UP; 4xx/5xx, timeouts and connection errors = DOWN.

Usage:
    python3 app_health_checker.py http://localhost:8080 [more urls...]
                                  [--timeout 5] [--interval 0]
Exit code is 0 if every app is UP, 1 otherwise.
"""
import argparse
import time
import urllib.error
import urllib.request
from datetime import datetime


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def check(url, timeout):
    opener = urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(url, timeout=timeout) as resp:
            code = resp.status
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:  # DNS failure, refused connection, timeout, ...
        return False, f"unreachable ({type(e).__name__}: {e})"
    if 200 <= code < 400:
        return True, f"HTTP {code}"
    return False, f"HTTP {code}"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("urls", nargs="+")
    p.add_argument("--timeout", type=float, default=5)
    p.add_argument("--interval", type=int, default=0, help="seconds between checks; 0 = run once")
    args = p.parse_args()

    while True:
        all_up = True
        for url in args.urls:
            up, detail = check(url, args.timeout)
            all_up &= up
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {url} is {'UP' if up else 'DOWN'} - {detail}")
        if args.interval <= 0:
            raise SystemExit(0 if all_up else 1)
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
