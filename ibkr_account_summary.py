#!/usr/bin/env python3
"""Print an Interactive Brokers account summary via the TWS/IB Gateway API.

Requires TWS or IB Gateway to be running locally with the API enabled
(File -> Global Configuration -> API -> Settings -> "Enable ActiveX and
Socket Clients").

Usage:
    python3 ibkr_account_summary.py [--host HOST] [--port PORT]
                                     [--client-id ID] [--account ACCOUNT]

Connection settings can also be supplied via environment variables:
    IBKR_HOST       (default: 127.0.0.1)
    IBKR_PORT       (default: 7497, TWS paper trading port)
    IBKR_CLIENT_ID  (default: 1)
    IBKR_ACCOUNT    (default: "All", i.e. every account under the login)
"""

import argparse
import os
import sys

from ib_insync import IB


DEFAULT_HOST = os.environ.get("IBKR_HOST", "127.0.0.1")
DEFAULT_PORT = int(os.environ.get("IBKR_PORT", "7497"))
DEFAULT_CLIENT_ID = int(os.environ.get("IBKR_CLIENT_ID", "1"))
DEFAULT_ACCOUNT = os.environ.get("IBKR_ACCOUNT", "All")


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default=DEFAULT_HOST, help="TWS/Gateway host")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="TWS/Gateway API port")
    parser.add_argument("--client-id", type=int, default=DEFAULT_CLIENT_ID, help="API client id")
    parser.add_argument("--account", default=DEFAULT_ACCOUNT, help="Account id, or 'All'")
    return parser.parse_args()


def fetch_account_summary(ib: IB, account: str):
    rows = ib.accountSummary(account)
    if not rows:
        rows = ib.reqAccountSummary()
    return rows


def print_account_summary(rows):
    if not rows:
        print("No account summary data returned.")
        return

    by_account = {}
    for row in rows:
        by_account.setdefault(row.account, []).append(row)

    for account, values in by_account.items():
        print(f"Account: {account}")
        print(f"{'Tag':<28}{'Value':>18}  Currency")
        print("-" * 56)
        for v in sorted(values, key=lambda r: r.tag):
            print(f"{v.tag:<28}{v.value:>18}  {v.currency}")
        print()


def main():
    args = parse_args()
    ib = IB()
    try:
        ib.connect(args.host, args.port, clientId=args.client_id, timeout=10)
    except Exception as exc:
        print(f"Failed to connect to IBKR at {args.host}:{args.port} - {exc}", file=sys.stderr)
        print(
            "Make sure TWS or IB Gateway is running and API access is enabled "
            "(File > Global Configuration > API > Settings).",
            file=sys.stderr,
        )
        sys.exit(1)

    try:
        rows = fetch_account_summary(ib, args.account)
        print_account_summary(rows)
    finally:
        ib.disconnect()


if __name__ == "__main__":
    main()
