"""In-memory registry for PAKEBO profile definitions."""

from pakebo.profiles.models import ProfileDefinition


class DuplicateProfileError(ValueError):
    """Raised when registering a profile that already exists."""


class ProfileNotFoundError(LookupError):
    """Raised when a requested profile does not exist."""


class ProfileRegistry:
    """Store and retrieve PAKEBO profile definitions."""

    def __init__(self) -> None:
        self._profiles: dict[str, ProfileDefinition] = {}

    def register(self, profile: ProfileDefinition) -> None:
        """Register a profile definition."""
        if profile.name in self._profiles:
            raise DuplicateProfileError(
                f"Profile '{profile.name}' is already registered."
            )

        self._profiles[profile.name] = profile

    def get(self, name: str) -> ProfileDefinition:
        """Retrieve a profile by its name."""
        try:
            return self._profiles[name]
        except KeyError:
            raise ProfileNotFoundError(f"Profile '{name}' is not registered.") from None

    def list(self) -> list[ProfileDefinition]:
        """Return all registered profiles in registration order."""
        return list(self._profiles.values())

    def exists(self, name: str) -> bool:
        """Check whether a profile is registered."""
        return name in self._profiles
