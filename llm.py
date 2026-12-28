import ollama

MODEL = "qwen3:1.7b"


def ask(messages, format=None):
    """Send the messages and return the reply. `format` forces the shape of the reply."""
    response = ollama.chat(
        model=MODEL,
        messages=messages,
        think=False,
        format=format,
        options={"temperature": 0, "num_ctx": 4096, "num_predict": 1200},
    )
    return response.message.content
