#!/usr/bin/env python
"""Post step of the integration tier: cleanup after the tier. Runs after a failed tier too
(the Jenkinsfile's post section calls it again), so every step here must be idempotent.

    python scripts/post_integration_test.py
"""

import servers


def main() -> None:
    servers.stop_all()


if __name__ == "__main__":
    main()
