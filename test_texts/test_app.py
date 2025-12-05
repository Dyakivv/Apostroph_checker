import sys
import os
import pytest

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app import get_violations

TEST_DIR = os.path.join(os.path.dirname(__file__), "test")
os.makedirs(TEST_DIR, exist_ok=True)

test_contents = {
    "test1.txt": "Петро пішов у школу, щоб взяти пять зошитів.",
    "test2.txt": "Лук’яненко написав листа, а Оля його прочитала.",
    "test3.txt": "М’ясо та бурян лежали поруч на столі."
}


for filename, content in test_contents.items():
    file_path = os.path.join(TEST_DIR, filename)
    if not os.path.exists(file_path):
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

TEST_FILES = [os.path.join(TEST_DIR, f) for f in test_contents.keys()]

@pytest.mark.parametrize("file_path", TEST_FILES)
def test_apostrophe_rules(file_path):
    with open(file_path, encoding="utf-8") as f:
        text = f.read()

    print(f"\n---\nВміст файлу {os.path.basename(file_path)}:\n{text}\n---")

    violations = get_violations(text)

    print(f"Знайдені порушення апострофів: {violations['entities']}")

    assert isinstance(violations, dict)
    assert "text" in violations
    assert "entities" in violations
    assert isinstance(violations["entities"], list)
