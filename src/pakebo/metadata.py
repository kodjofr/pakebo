"""Centralized PAKEBO package metadata."""

from importlib.metadata import metadata

_package_metadata = metadata("pakebo")

PAKEBO_NAME = _package_metadata["Name"]
PAKEBO_VERSION = _package_metadata["Version"]
PAKEBO_DESCRIPTION = _package_metadata["Summary"]
