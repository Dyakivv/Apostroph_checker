import re

HARD_CONSONANTS = "бпвмфгкхґ"
APOSTROPHES = ["'", "’", "‘", "ʼ", "ˮ", "´", "`", "ʹ", "ʽ", "ˈ"]
CORRECT_AP = "'"
APOSTROPHE_CHARS = "".join(APOSTROPHES)
LETTER_CHARS = "а-яА-ЯіїєґІЇЄҐ"

LUCKYAN_RULE_WORDS = ["лук'ян", "лук'яненко", "лук'янівка", "лук'янов"]

APOSTROPHE_REQUIRED_EXCEPTIONS = {
    "м'ясо", "п'ять", "п'ятеро", "п'ятірка", "п'ятка", "п'ятниця",
    "під'їзд", "під'їхати", "під'їсти",
    "розп'ястись", "розп'ясти", "розп'ятий",
    "з'ясувати", "з'їсти", "з'їхати", "з'їзд", "з'явитися",
    "без'ядерний",
    "об'єкт", "об'єднати", "об'єктив", "об'єднання", "об'єм", "об'ємистий",
    "від'їзд", "від'ємний", "від'їсти", "від'єднати",
    "роз'яснення", "роз'яснити", "роз'юшити", "роз'ярити", "роз'їхатися"
}

APOSTROPHE_NOT_ALLOWED = {
    "цвях", "морквяний", "мавпячий", "тьмяний", "свято"
}

def normalize_apostrophes(text: str) -> str:
    for sym in APOSTROPHES:
        text = text.replace(sym, CORRECT_AP)
    return text
def check_word(word):
    clean = word.lower()

    if clean in APOSTROPHE_REQUIRED_EXCEPTIONS:
        return False  

    for correct in APOSTROPHE_REQUIRED_EXCEPTIONS:
        if clean == correct.replace("'", ""):
            return True 
    
    return False

def check_mavpabuf(word: str) -> bool:
    word = normalize_apostrophes(word)
    w = word.lower()

    for i in range(1, len(w)-1):
        prev = w[i-1]
        cur = w[i]
        nxt = w[i+1]

        if nxt in "яюєї":
            if word[i] == CORRECT_AP:
                if prev not in HARD_CONSONANTS and prev != "р" and prev not in "аеєиіїоуюя":
                    return False
                continue

            if cur in "мвпбф":
                if prev in "аеєиіїоуюя" or prev == "р":
                    return False
                else:
                    continue
    return True

def check_lukyan_rule(word: str) -> bool:
    w = normalize_apostrophes(word.lower())

    for base in LUCKYAN_RULE_WORDS:
        plain = base.replace("'", "")
        if w.startswith(plain):
            if "'" not in w:
                return False
    return True

def get_violations(text: str) -> dict:
    entities = []
    word_pattern = rf"[{LETTER_CHARS}{APOSTROPHE_CHARS}]+"

    for match in re.finditer(word_pattern, text):
        token = match.group(0)
        token_norm = normalize_apostrophes(token.lower())
        start, end = match.start(), match.end()

        if token_norm.replace("'", "") in {w.replace("'", "") for w in APOSTROPHE_REQUIRED_EXCEPTIONS}:
            if "'" not in token_norm:
                entities.append({
                    "entity": "Помилка",
                    "start": start,
                    "end": end,
                    "word": token
                })
                continue

        if token_norm.replace("'", "") in APOSTROPHE_NOT_ALLOWED:
            if "'" in token_norm:
                entities.append({
                    "entity": "Помилка",
                    "start": start,
                    "end": end,
                    "word": token
                })
                continue

        if token_norm in APOSTROPHE_REQUIRED_EXCEPTIONS:
         continue
        mavpa_ok = check_mavpabuf(token)
        luk_ok = check_lukyan_rule(token)

        if not (mavpa_ok and luk_ok):
            entities.append({
                "entity": "Помилка",
                "start": start,
                "end": end,
                "word": token
    })

    return {"text": text, "entities": entities}

def get_highlight(text: str) -> dict:
    return get_violations(text)
