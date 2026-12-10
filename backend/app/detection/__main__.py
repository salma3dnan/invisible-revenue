"""Run the offline detector or retrieve a saved evidence set."""

import argparse
import getpass
import json
from datetime import date
from decimal import Decimal

from app.db import get_engine
from app.detection.model import Policy
from app.detection.service import encode, read_detection_run, run_detection


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("organization_id", type=int)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--as-of", type=date.fromisoformat)
    target.add_argument("--run-id")
    parser.add_argument("--billing-grace-days", type=int, default=7)
    parser.add_argument("--payment-grace-days", type=int, default=30)
    parser.add_argument("--discount-limit-bps", type=int, default=0)
    parser.add_argument("--minimum-variance", type=Decimal, default=Decimal("0.01"))
    args = parser.parse_args()
    credential = getpass.getpass("Tenant import credential: ")
    engine = get_engine()
    if args.run_id:
        result = read_detection_run(engine, args.organization_id, credential, args.run_id)
    else:
        policy = Policy(args.as_of, args.billing_grace_days, args.payment_grace_days,
                        args.discount_limit_bps, args.minimum_variance)
        result = run_detection(engine, args.organization_id, credential, policy)
    print(json.dumps(json.loads(encode(result)), indent=2))


if __name__ == "__main__":
    main()
