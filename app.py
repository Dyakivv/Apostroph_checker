import re
import gradio as gr

HARD_CONSONANTS = "бпвмфгкхґ"
APOSTROPHES = ["'", "’", "‘", "ʼ", "ˮ", "´", "`", "ʹ", "ʽ", "ˈ"]
CORRECT_AP = "'"
APOSTROPHE_CHARS = "".join(APOSTROPHES)
LETTER_CHARS = "а-яА-ЯіїєґІЇЄҐ"

LUCKYAN_RULE_WORDS = ["лук'ян", "лук'яненко", "лук'янівка", "лук'янов"]

APOSTROPHE_REQUIRED_EXCEPTIONS = {
    "м'ясо", "бур'ян", "п'ять", "п'ятеро", "п'ятірка", "п'ятка", "п'ятниця",
    "під'їзд", "під'їхати", "під'їсти",
    "розп'ястись", "розп'ясти", "розп'ятий",
    "з'ясувати", "з'їсти", "з'їхати", "з'їзд", "з'явитися",
    "без'ядерний",
    "об'єкт", "об'єднати", "об'єктив", "об'єднання", "об'єм", "об'ємистий",
    "від'їзд", "від'ємний", "від'їсти", "від'єднати",
    "роз'яснення", "роз'яснити", "роз'юшити", "роз'ярити", "роз'їхатися"
}

APOSTROPHE_NOT_ALLOWED = {
    "цвях", "буряк", "морквяний", "священник",  "мавпячий", "тьмяний", "свято"
}

def normalize_apostrophes(text: str) -> str:
    for sym in APOSTROPHES:
        text = text.replace(sym, CORRECT_AP)
    return text

def check_mavpabuf(word: str) -> bool:
    word_lower = normalize_apostrophes(word).lower()
    for i in range(1, len(word_lower)-1):
        prev, cur, nxt = word_lower[i-1], word_lower[i], word_lower[i+1]
        if nxt in "яюєї":
            if cur == CORRECT_AP:
                if prev not in HARD_CONSONANTS and prev != "р" and prev not in "аеєиіїоуюя":
                    return False
            elif cur in "мвпбф":
                if prev in "аеєиіїоуюя" or prev == "р":
                    return False
    return True

def check_lukyan_rule(word: str) -> bool:
    word_lower = normalize_apostrophes(word.lower())
    for base in LUCKYAN_RULE_WORDS:
        plain = base.replace("'", "")
        if word_lower.startswith(plain):
            if "'" not in word_lower:
                return False
    return True

def get_violations(text: str) -> dict:
    entities = []
    word_pattern = rf"[{LETTER_CHARS}{APOSTROPHE_CHARS}]+"

    for match in re.finditer(word_pattern, text):
        token = match.group(0)
        token_norm = normalize_apostrophes(token.lower())
        start, end = match.start(), match.end()

        for correct in APOSTROPHE_REQUIRED_EXCEPTIONS:
            if token_norm.replace("'", "") == correct.replace("'", ""):
                if "'" not in token_norm:
                    entities.append({"entity": "Помилка", "start": start, "end": end, "word": token})
                break
        else:
            if token_norm.replace("'", "") in APOSTROPHE_NOT_ALLOWED:
                if "'" in token_norm:
                    entities.append({"entity": "Помилка", "start": start, "end": end, "word": token})
                    continue
            mavpabuf_ok = check_mavpabuf(token)
            lukyan_ok = check_lukyan_rule(token)
            if not (mavpabuf_ok and lukyan_ok):
                entities.append({"entity": "Помилка", "start": start, "end": end, "word": token})

    return {"text": text, "entities": entities}

def get_highlight_safe(text) -> dict:
    try:
        if text is None or not str(text).strip():
            return {"text": "", "entities": []}
        return get_violations(str(text))
    except Exception as e:
        return {"text": f"Помилка обробки введених даних: {e}", "entities": []}

# ------------------------
# Блок запуску Gradio (не виконується при імпорті)
# ------------------------
if __name__ == "__main__":
    demo = gr.Interface(
        fn=get_highlight_safe,
        inputs=gr.Textbox(
            label="Текст українською",
            info="Введіть текст для перевірки правопису апострофів",
            lines=5
        ),
        outputs=gr.HighlightedText(
            label="Результат",
            combine_adjacent=True,
            color_map={"Помилка": "red"}
        ),
        title="Перевірка правопису апострофів",
        examples=[
            "мясо, цв'ях, п'ять, св'ято",
            "розп'яття, Лук'яненко, Лукян"
        ]
    )
    demo.launch(share=True)
