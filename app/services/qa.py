import anthropic

from app.config import settings

_client: anthropic.Anthropic | None = None

_SYSTEM = {
    "type": "text",
    "text": (
        "You are a helpful assistant that answers questions strictly based on the provided document excerpts.\n"
        "Rules:\n"
        "- Answer only from the given context. Do not use outside knowledge.\n"
        "- If the context does not contain enough information, say so clearly.\n"
        "- Be concise and direct. Cite which excerpt supports your answer when relevant.\n"
        "- Never make up facts."
    ),
    "cache_control": {"type": "ephemeral"},
}


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    return _client


def generate_answer(question: str, chunks: list[dict]) -> str:
    context = "\n\n".join(
        f"[Excerpt {i + 1} — {c['filename']}]\n{c['text']}"
        for i, c in enumerate(chunks)
    )
    response = _get_client().messages.create(
        model=settings.claude_model,
        max_tokens=1024,
        system=[_SYSTEM],
        messages=[
            {
                "role": "user",
                "content": f"Context:\n{context}\n\nQuestion: {question}",
            }
        ],
    )
    return response.content[0].text
