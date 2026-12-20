import ollama
from ai.prompts.system import generate_system_prompt
from ai.prompts.human import generate_human_prompt

def format_context(chunks):
        labeled_chunks = [
            f"[Page {chunk["page"]}] : {chunk["text"]}" for chunk in chunks
        ]
        return "\n\n".join(labeled_chunks)

def generate_answer(query: str,relevent_chunks,model: str):
    context_block = format_context(relevent_chunks["chunks"])
    human_prompt = generate_human_prompt(query, context_block)
    response = ollama.chat(
        model=model,
        messages=[
            {"role": "system", "content": generate_system_prompt()},
            {"role": "human", "content": human_prompt},
        ],
    )
    answer = response.message.content

    pages_used = sorted(set(chunk["page"] for chunk in relevent_chunks["chunks"]))
    sources_used = sorted(set(chunk["source"] for chunk in relevent_chunks["chunks"]))
    return {
        "answer": answer,
        "pages_used": pages_used,
        "sources_used": sources_used,
    }
