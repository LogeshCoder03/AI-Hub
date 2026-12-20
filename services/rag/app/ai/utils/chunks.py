import re

def split_into_paragaraph(text:str)->list[str]:
    paragraphs=re.split(r'\n\s*\n',text)
    if len(paragraphs) == 1:
        paragraphs=text.split("\n")
    return [p.strip() for p in paragraphs if p.strip()]

def split_into_sentences(text:str)->list[str]:
    sentences=re.split(r'(?<=[.!?])\s+(?=[A-Z])',text)
    return [s.strip() for s in sentences if s.strip()]