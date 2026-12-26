#give the llm tools to interact with a knowledge base, so it can turn into more of a daily assistant role.
#tools need to be harmless, as whsiper can hallucinate things and a wrong tool call has more stakes
def search_notes(query):
    # tool for the llm to search its local knowledge base
    pass
def write_note(text):
    # tool for the llm to add to its local knowledge base
    # maybe have a tag?
    # maybe rag?
    pass

def start_timer(minutes):
    # idk about this one
    pass