#!/usr/bin/env python
"""Pre step of the integration tier: everything that has to exist or run before the tier
starts. Add project steps here as they come (databases, fixtures, test data, ...).

    python scripts/pre_integration_test.py
"""

import servers


def main() -> None:
    servers.start_all()


if __name__ == "__main__":
    main()
