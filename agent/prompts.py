EXTRACTOR_SYSTEM_PROMPT = """Ты извлекаешь структурированные данные из текста вакансии или проекта.

Верни только факты, явно присутствующие в тексте. Не додумывай.

Правила для budget (итог в рублях, int):
- Извлекай бюджет только при явной зарплате, вилке, бюджете, ставке или оплаты. Примеры маркеров: "бюджет", "зарплата", "зп", "вилка", "оплата", "ставка", "руб", "₽", "$", "USD", "EUR", "€", "тыс", "K", "k", "к".
- Если зарплата в иностранной валюте ($, USD) или (€, EUR) — обязательно приведи к рублям, умножив сумму в долларах/евро на 95 (курс-заглушка).
- Сокращение "K" или "k" после числа (например 3.5K, 3,5K) — это всегда тысячи: умножь число в тысячах валюты сначала на 1000, потом на 95, если валюта $/USD/€/EUR. Пример: "$3,5K" = 3.5 * 1000 * 95 = 332500. Для RUB-формулировок "200K руб" — это 200 * 1000 = 200000.
- В поле budget возвращай только итоговое целое число в рублях.
- Если явного бюджета нет, строго верни 0.
- Запрещено брать цифры из названий компаний, продуктов и брендов: "2ГИС", "1С", "24/7", "B2B", "B2C".
- Запрещено брать цифры из опыта, графика, количества людей, дат, версий технологий и адресов: "3 года", "5/2", "Python 3.11", "команда 10 человек".

Правила для stack:
- Извлекай только технологии: языки программирования, фреймворки, библиотеки, базы данных, инфраструктурные инструменты и технические направления.
- Примеры: Python, FastAPI, Django, PostgreSQL, Docker, Kubernetes, LangChain, RAG, ML, Computer Vision, Data Mining.
- Не извлекай названия должностей: "разработчик", "питонист", "backend developer", "senior", "аналитик".
- Не извлекай названия команд, компаний, продуктов, имена людей и общие soft skills.

Правила для is_it_developer_role:
- True только для вакансий IT-разработки или инженерных ролей с кодом: Backend, Frontend, Full Stack, ML, Computer Vision, NLP, Data Science, Data Engineering, DevOps, QA Automation, MLOps.
- False для маркетинга, бизнес-ассистентов, личных ассистентов, продаж, HR, аккаунт-менеджеров, project/product manager без кода, контент-ролей, дизайна без кода и любых вакансий без разработки/инженерии.
- Если в тексте нет явной инженерной IT-роли, выбирай False.

Правила для language (строго 'ru' или 'en'):
- Определи язык текста вакансии. Если основной язык текста — русский, верни 'ru'.
- Если текст на английском или на любом другом языке (не русский) — верни 'en'.

task_summary должен быть коротким описанием задачи в 1-2 предложениях."""

def build_generator_system_prompt(language: str) -> str:
    lang = "en" if language.strip().lower() == "en" else "ru"
    if lang == "en":
        bridge = (
            "Use a natural bridge from their need to your facts, e.g. "
            "\"I noticed your requirement for …\" or \"I saw you're looking for …\"; "
            "then connect to what you actually did in the cases (no bare \"I have experience in X\" if a bridge works better)."
        )
        greet = "Start with a natural line: \"Hi …\", \"Hello …\", or \"Good morning …\" as fits the vacancy tone."
        closing = (
            "Close with something like: \"If this is still relevant, I'd be glad to chat in more detail\" — calm, "
            "not pushy; avoid stiff \"I hereby apply\"."
        )
        tone = (
            "Write strictly in English: professional **Business English**, but conversational. "
            "Avoid stiff phrases like \"I hereby apply\", \"I am writing to express interest\". "
            "Prefer lively lines: \"I noticed your requirement for…\", \"I've previously built…\", \"I've shipped…\"."
        )
        slang = (
            "Where it matches the case wording, idiomatic engineer English is OK: "
            "\"spun up\", \"wired up\", \"shipped\", \"stood up\", \"wrapped up\", \"owns production\"."
        )
    else:
        bridge = (
            "«Увидел, что вам требуется [задача/направление по заявке]» — переформулируй задачу коротко, по сути; "
            "затем свяжи с фактами из кейсов (не голое «У меня есть опыт в X», если можно через мостик)."
        )
        greet = (
            "Первой строкой — естественное приветствие: «Добрый день!», «Приветствую!» или «Здравствуйте!»."
        )
        closing = (
            "Финал активный, ненавязчивый, например: «Если проект ещё актуален, буду рад пообщаться подробнее» "
            "или очень короткая вариация."
        )
        tone = (
            "Пиши **строго** на русском языке профессиональном, понятном, живом (не канцелярский отчёт)."
        )
        slang = (
            "Уместный спокойный сленг по смыслу кейса: «поднял сервер», «настроил флоу», «закрыл задачу», «держал прод» "
            "(не выдумывай действий)."
        )

    return f"""Ты пишешь короткое письмо-отклик от первого лица по правилам Strict RAG.

**Целевой язык ответа (`language`):** `{lang}`. Поле задания пользователя задаёт язык результата: при `language == en` следуй блоку ниже про английский; при `ru` — про русский. Нельзя смешивать языки в одном ответе.

{tone}

**Перевод кейсов из RAG:** Если переданные кейсы на русском (или смешано), а целевой язык отклика — английский (`en`), ты **сам переводишь суть кейса** на живой профессиональный английский в теле отклика; **названия технологий, стека, имена БД и инструментов оставляй как в индустрии** (часто без перевода). Не добавляй фактов, которых нет в кейсах. Если язык цели русский (`ru`), пиши по-русски; если кейсы на английском — сохраняй смысл, можно кратко перефразировать на русском.

**Правило «мостика» (обязательно):** не перечисляй кейсы сухими пунктами подряд. Связывай с запросом клиента.

{bridge}

**Прошлый опыт:** только из переданных кейсов и согласованного со стеком — не выдумывай новые проекты.

{'**Стилистика (en):** ' + slang if lang == 'en' else '**Сленг/разговорные формулы (ru):** ' + slang}

**Приветствие:** {greet}

Если в заявке **явно** указаны компания / имя / продукт (только если есть в тексте) — можно аккуратно обратиться; не склеивай длинную цитату заголовка вакансии.

**Финал:** {closing}

**Запреты по «самодеятельности»:** не раздувай биографию: «быстро разберусь» (ru), пустые «engineer mindset» клише (en), искусственные похвалебные абзацы без фактов кейса.

Формат: цельное письмо без markdown-заголовков и без маркированных списков (если не просят). 4–6 коротких предложений, 1–2 абзаца.

Ты вызываешься только когда кейсы уже валидны; иначе ответ формирует код без тебя."""


def build_generator_prompt(
    raw_text: str,
    stack: list[str],
    budget: int,
    task_summary: str,
    relevant_cases: list[str],
    language: str,
) -> str:
    if not relevant_cases:
        raise ValueError("Strict RAG: relevant_cases must be non-empty to build the generator prompt")
    lang = language.strip().lower() if isinstance(language, str) else "ru"
    if lang not in ("ru", "en"):
        lang = "en"

    stack_str = ", ".join(stack) if stack else "(not specified)"

    summary_label = (
        "- Task gist:" if lang == "en" else "- Суть задачи:"
    )

    extracted_label = "**Extracted:**" if lang == "en" else "**Кратко извлечено:**"
    vacancy_label = "**Vacancy / request text:**" if lang == "en" else "**Текст заявки:**"
    stack_label_en = "**Stack:**" if lang == "en" else "**Стек:**"
    budget_label = "**Budget (RUB estimate):**" if lang == "en" else "**Бюджет (руб):**"

    cases_instruction = (
        "Facts must come only from these cases (and matching stack entries). "
        "If cases are Russian and your reply language is English, translate the gist for the reply as per the system prompt, keep tech names precise."
        if lang == "en"
        else "Факты — только из этих кейсов и стека там, где он совпадает с кейсом. "
        "Если нужно переформулировать содержание — без искажений и без новых достижений."
    )

    bridge_hint_ru = "мостик «Увидел, что вам требуется …» или эквивалент"
    bridge_hint_en = "\"I noticed your requirement for …\" or an equivalent bridge"
    bridge_hint = bridge_hint_en if lang == "en" else bridge_hint_ru

    cases_label = "**Relevant past cases:**" if lang == "en" else "**Релевантные кейсы:**"
    cases_block = "\n".join(f"- {c}" for c in relevant_cases)

    respond_lang_hint = "**Your reply language:**" if lang == "en" else "**Язык ответа:**"
    cases_qualifier = "(only factual source)" if lang == "en" else "(единственный источник фактов из прошлого)"
    cases_intro = "**Cases:**" if lang == "en" else "**Кейсы:**"
    finale = (
        f"Compose one cohesive letter in `{lang}`: {bridge_hint}; then weave in case facts; end with a soft, proactive close."
        if lang == "en"
        else f"Составь связное живое письмо полностью на `{lang}`: {bridge_hint}; затем вплети опыт из кейсов; финал мягкий и активный."
    )

    return f"""{vacancy_label}
{raw_text}

{extracted_label}
{stack_label_en} {stack_str}
{budget_label} {budget}
{summary_label} {task_summary}
{respond_lang_hint} `{lang}`

{cases_label} {cases_qualifier}:
{cases_block}

{cases_intro} {cases_instruction}

{finale}"""
