#!/usr/bin/env python3
"""Backwards-compatible wrapper forwarding to calc_domain_metrics.py."""
from calc_domain_metrics import main

if __name__ == "__main__":
    raise SystemExit(main())
