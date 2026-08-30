"""setmy.info Python commons.

The Python row of ``clj-commons`` / ``python-commons`` / ``setmy.info-elixir``'s
``commons``: Spring Boot style layered application configuration, read from
``application*.yaml`` / ``.json`` files selected by profile, then overridden by
environment variables and CLI options. See `smi_commons.config`.
"""

from smi_commons.config import Application

__all__ = ["Application"]
