def generate_human_prompt(query:str,context:str)->str:
    return """
<context>
{context}
</context>

<question>
{query}
</question>
""".format(context=context,query=query)