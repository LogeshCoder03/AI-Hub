from rag.ai.utils.chunks import split_into_paragaraph,split_into_sentences

def chunk_text(text,target_size=600,overlap_size=100):
    paragraphs=split_into_paragaraph(text)
    units=[]
    for para in paragraphs:
        if len(para) >target_size:
            units.extend(split_into_sentences(para))
        else:
            units.append(para)

    chunks=[]
    current_chunk=""

    for unit in units:
        if len(current_chunk)+len(unit)+1 <= target_size:
            current_chunk+=(current_chunk+""+unit).strip()

        else:
            if current_chunk:
                chunks.append(current_chunk)

            if len(unit)>target_size:
                for i in range(0, len(unit), target_size):
                    chunks.append(unit[i:i + target_size])

                current_chunk = ""
            elif chunks:    
                overlap=chunks[-1][-overlap_size:]
                current_chunk=overlap
                if len(current_chunk) + len(unit) + 1 <= target_size:
                    current_chunk = (current_chunk + " " + unit).strip()
                else:
                    chunks.append(current_chunk)
                    current_chunk = unit

            else:
                current_chunk=unit

    if current_chunk:
        chunks.append(current_chunk)

    return chunks
