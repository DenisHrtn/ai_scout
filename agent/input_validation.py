MIN_LEAD_TEXT_LEN = 10

_JUNK_EXACT_MESSAGES: frozenset[str] = frozenset(
    {
        "/start",
        "/help",
        "привет",
        "бла",
        "hello",
        "hi",
        "hey",
    }
)


def is_invalid_lead_text(text: str) -> bool:
    s = text.strip().lower()
    if len(s) < MIN_LEAD_TEXT_LEN:
        return True
    return s in _JUNK_EXACT_MESSAGES

