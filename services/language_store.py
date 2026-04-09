from dataclasses import dataclass, field

# Maximum number of past exchange turns to include as context
MAX_CONTEXT_TURNS = 6


@dataclass
class LangPair:
    lang_a: str = "Russian"
    lang_b: str = "English"


@dataclass
class UserState:
    pair: LangPair = field(default_factory=LangPair)
    # Each turn: {"original": str, "translation": str}
    context: list[dict] = field(default_factory=list)


_store: dict[int, UserState] = {}


def _state(user_id: int) -> UserState:
    if user_id not in _store:
        _store[user_id] = UserState()
    return _store[user_id]


def get_pair(user_id: int) -> LangPair:
    return _state(user_id).pair


def set_pair(user_id: int, lang_a: str, lang_b: str) -> None:
    _state(user_id).pair = LangPair(lang_a, lang_b)


def get_context(user_id: int) -> list[dict]:
    return _state(user_id).context


def add_to_context(user_id: int, original: str, translation: str) -> None:
    ctx = _state(user_id).context
    ctx.append({"original": original, "translation": translation})
    if len(ctx) > MAX_CONTEXT_TURNS:
        ctx.pop(0)


def reset_context(user_id: int) -> None:
    _state(user_id).context.clear()
