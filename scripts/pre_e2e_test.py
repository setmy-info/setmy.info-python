#!/usr/bin/env python
"""Pre step of the e2e tier: everything that has to exist or run before the tier starts.
Add project steps here as they come (seed data, external stubs, ...).

    python scripts/pre_e2e_test.py
"""

import servers


def main() -> None:
    servers.start_all()


if __name__ == "__main__":
    main()
