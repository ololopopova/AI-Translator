import json
import logging

logger = logging.getLogger(__name__)

_DATA_FILE = "allowed_users.json"
_admin_ids: set[int] = set()
_allowed_ids: set[int] = set()


def init(admin_ids_str: str) -> None:
    """Call once at startup. Loads admins from env and persisted allowed users from disk."""
    for part in admin_ids_str.split(","):
        uid = part.strip()
        if uid.isdigit():
            _admin_ids.add(int(uid))
    _allowed_ids.update(_admin_ids)
    _allowed_ids.update(_load_from_disk())


def _load_from_disk() -> set[int]:
    try:
        with open(_DATA_FILE) as f:
            return set(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()


def _save_to_disk() -> None:
    try:
        # Save only non-admin allowed users (admins are always loaded from env)
        with open(_DATA_FILE, "w") as f:
            json.dump(list(_allowed_ids - _admin_ids), f)
    except Exception:
        logger.exception("Failed to persist allowed users")


def is_allowed(user_id: int) -> bool:
    return user_id in _allowed_ids


def is_admin(user_id: int) -> bool:
    return user_id in _admin_ids


def allow_user(user_id: int) -> None:
    _allowed_ids.add(user_id)
    _save_to_disk()


def revoke_user(user_id: int) -> None:
    _admin_ids.discard(user_id)  # no-op for admins, but don't crash
    _allowed_ids.discard(user_id)
    _save_to_disk()


def get_admins() -> frozenset[int]:
    return frozenset(_admin_ids)


def get_allowed_users() -> frozenset[int]:
    """All allowed non-admin users."""
    return frozenset(_allowed_ids - _admin_ids)
