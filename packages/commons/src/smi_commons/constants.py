"""Configuration constants - the same names as ``smi_python_commons.config.constants``
and ``SetmyInfo.Commons.Config.Constants``."""

SMI_CONFIG_PATHS = "SMI_CONFIG_PATHS"
"""Environment variable naming the comma separated config directories."""

SMI_PROFILES = "SMI_PROFILES"
"""Environment variable naming the comma separated active profiles."""

SMI_OPTIONAL_CONFIG_FILES = "SMI_OPTIONAL_CONFIG_FILES"
"""Environment variable naming extra, comma separated config files."""

SMI_NAME = "SMI_NAME"
"""Environment variable carrying the application name."""

RESERVED_ENVIRONMENT_VARIABLES = (
    SMI_CONFIG_PATHS,
    SMI_PROFILES,
    SMI_OPTIONAL_CONFIG_FILES,
    SMI_NAME,
)
"""The four control variables never act as value overrides: an ``smi.profiles`` key in
someone's YAML must not silently pick up ``SMI_PROFILES``, which selects *which files
load* rather than carrying a value."""

SMI_CONFIG_PATHS_OPTION = "--smi-config-paths"
SMI_PROFILES_OPTION = "--smi-profiles"
SMI_OPTIONAL_CONFIG_FILES_OPTION = "--smi-optional-config-files"
SMI_NAME_OPTION = "--smi-name"

APPLICATION_FILE_PREFIX = "application"
"""Base name of the configuration files, as in ``application.yml``."""

APPLICATION_FILE_SUFFIXES = ("json", "yml", "yaml")
"""In overloading order - a later suffix overrides an earlier one from the same directory."""

DEFAULT_PROFILES = ("local",)
"""``local`` is active unless ``SMI_PROFILES`` or ``--smi-profiles`` says otherwise: the
developer machine is the only profile that can be right without being told."""

DEFAULT_CONFIG_PATHS = ("./resources", "./test/resources")
"""Later path wins. ``./test/resources`` lets a test run override ``./resources``."""

DEFAULT_OVERRIDE_ROOT_KEYS = ("smi",)
"""Only keys under these roots can be overridden from the environment or the CLI
(``smi:`` in YAML, ``SMI_`` in the environment, ``--smi-`` on the command line).
``None`` means every root key, Spring Boot style - unsafe by default, since a top-level
``name:`` key would then bind to whatever ``$NAME`` happens to be in the shell."""
