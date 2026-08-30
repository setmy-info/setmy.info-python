"""``python -m demo_module_c [--smi-profiles <p>] [--smi-server-port <n>]``: the module as a
running instance."""

import sys

from demo_module_c.server import serve

serve(sys.argv[1:])
