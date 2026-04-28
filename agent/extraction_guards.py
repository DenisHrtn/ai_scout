import re

FX_RUB_PER_UNIT = 95

BUDGET_MARKERS = (
    "бюджет",
    "зарплат",
    "зп",
    "вилка",
    "оплат",
    "ставк",
    "гонорар",
    "руб",
    "₽",
    "$",
    "€",
    "usd",
    "eur",
    "тыс",
    "k",
    "к",
)

ROLE_OR_META_TERMS = {
    "developer",
    "engineer",
    "senior",
    "middle",
    "junior",
    "lead",
    "teamlead",
    "team lead",
    "разработчик",
    "разработчика",
    "питонист",
    "питониста",
    "программист",
    "инженер",
    "аналитик",
    "специалист",
    "сеньор",
    "мидл",
    "джун",
    "команда",
    "отдел",
    "бэкенд",
    "бекенд",
    "backend",
    "фронтенд",
    "frontend",
}

NON_DEVELOPER_ROLE_MARKERS = (
    "бизнес-ассистент",
    "личный ассистент",
    "ассистент руководителя",
    "помощник руководителя",
    "продаж",
    "sales",
    "маркетолог",
    "маркетинг",
    "smm",
    "hr",
    "рекрутер",
    "аккаунт",
    "account manager",
    "контент",
)

DEVELOPER_ROLE_MARKERS = (
    "backend",
    "frontend",
    "full stack",
    "fullstack",
    "разработчик",
    "developer",
    "engineer",
    "devops",
    "ml",
    "machine learning",
    "computer vision",
    "data science",
    "data engineer",
    "qa automation",
    "python",
    "django",
    "fastapi",
    "react",
    "typescript",
)


def has_explicit_budget_marker(raw_text: str) -> bool:
    normalized = raw_text.lower()
    return any(marker in normalized for marker in BUDGET_MARKERS)


def parse_salary_to_rub(raw_text: str) -> int | None:
    if not raw_text:
        return None

    text = raw_text

    def _isolated(match: re.Match, group: int = 0) -> bool:
        span = match.span(group or 0)
        if span[0] > 0 and text[span[0] - 1].isdigit():
            return False
        if span[1] < len(text) and text[span[1]].isdigit():
            return False
        return True

    m = re.search(r"(?i)\$\s*(\d+)[,.](\d+)\s*([KkКк])", text)
    if m and _isolated(m, 0):
        usd_k = float(f"{m.group(1)}.{m.group(2)}") * 1000.0
        return int(round(usd_k * FX_RUB_PER_UNIT))

    m = re.search(r"(?i)\$\s*(\d{2,7})\b", text)
    if m and _isolated(m, 0):
        return int(round(int(m.group(1)) * FX_RUB_PER_UNIT))

    m = re.search(r"(?i)€\s*(\d+)[,.](\d+)\s*([KkКк])", text)
    if m and _isolated(m, 0):
        eur_k = float(f"{m.group(1)}.{m.group(2)}") * 1000.0
        return int(round(eur_k * FX_RUB_PER_UNIT))

    m = re.search(r"(?i)€\s*(\d{2,7})\b", text)
    if m and _isolated(m, 0):
        return int(round(int(m.group(1)) * FX_RUB_PER_UNIT))

    m = re.search(
        r"(?i)(?<!\d)(\d{1,4})\s*([KkКк])[^\S\n]{0,6}(?:руб|₽|rur)",
        text,
    )
    if m and _isolated(m, 0):
        return int(m.group(1)) * 1000

    return None


def normalize_budget(raw_text: str, budget: int) -> int:
    parsed = parse_salary_to_rub(raw_text)
    if parsed is not None and parsed > 0:
        return parsed

    if budget <= 0:
        return 0
    if not has_explicit_budget_marker(raw_text):
        return 0
    return budget


def clean_stack(stack: list[str]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()

    for item in stack:
        cleaned = item.strip()
        normalized = re.sub(r"\s+", " ", cleaned.lower())

        if not cleaned or normalized in ROLE_OR_META_TERMS:
            continue
        if normalized.isdigit():
            continue
        if normalized in seen:
            continue

        seen.add(normalized)
        result.append(cleaned)

    return result


def normalize_it_developer_role(raw_text: str, llm_value: bool, stack: list[str]) -> bool:
    normalized = raw_text.lower()

    has_non_dev_marker = any(marker in normalized for marker in NON_DEVELOPER_ROLE_MARKERS)
    has_dev_marker = any(marker in normalized for marker in DEVELOPER_ROLE_MARKERS)

    if has_non_dev_marker and not has_dev_marker:
        return False
    if stack and has_dev_marker:
        return True
    return llm_value
