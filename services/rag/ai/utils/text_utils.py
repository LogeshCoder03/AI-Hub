from collections import Counter
import re

def detect_repeated_lines(
    pages_raw_text: list[str], min_repeat_fraction: float = 0.5
) -> set[str]:
    repeated: set = set()
    first_lines: list[str] = []
    last_lines: list[str] = []
    threshold: float = len(pages_raw_text) * min_repeat_fraction

    for text in pages_raw_text:
        if not text:
            continue
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        if lines:
            first_lines.append(lines[0])
            last_lines.append(lines[-1])

    first_counter: Counter = Counter(first_lines)
    last_counter: Counter = Counter(last_lines)

    for line, count in first_counter.items():
        if count >= threshold:
            repeated.add(line)
    for line, count in last_counter.items():
        if count >= threshold:
            repeated.add(line)
    return repeated


def remove_repeated_lines(text: str, repeated_lines: set) -> str:
    if not repeated_lines:
        return text
    lines = text.split("\n")
    filtered = [line for line in lines if line.strip() not in repeated_lines]
    return "\n".join(filtered)


def clean_page_text(text:str)->str:
    if not text:
        return " "
    text=re.sub(r'-\n([a-z])',r'\1',text)
    text=re.sub(r'\s+',' ',text)
    return text.strip()
