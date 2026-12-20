def compute_words_overlap(text1:str,text2:str)->float:
    words1=set(text1.lower().split())
    words2=set(text2.lower().split())

    if not words1 and not words2:
        return 0.0

    intersection=words1.intersection(words2)
    smallest_text_size=min(len(words1),len(words2))

    return len(intersection)/smallest_text_size

def deduplicate_chunks(chunks,overlap_threshold=0.8):
    deduped=[]

    for canditate in chunks:
        is_duplicate=False
        for kept in deduped:
            overlap=compute_words_overlap(canditate["text"],kept.get("text"))
            if overlap >= overlap_threshold:
                is_duplicate=True
                break

        if not is_duplicate:
            deduped.append(canditate)
    return deduped