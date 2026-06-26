from dataclasses import dataclass

MAX_CUSTOM_PERSONA_LENGTH = 400


@dataclass(frozen=True)
class Persona:
    key: str
    label: str
    description: str
    prompt: str


PERSONAS: list[Persona] = [
    Persona(
        key="default",
        label="Default",
        description="Clear, balanced academic explanations",
        prompt=(
            "Explain clearly and academically. Use structured paragraphs, define key terms, "
            "and stay faithful to the source material."
        ),
    ),
    Persona(
        key="eli5",
        label="ELI5",
        description="Simple language and everyday analogies",
        prompt=(
            "Explain like the reader is completely new to the topic. Use plain language, "
            "short sentences, and relatable analogies. Avoid unnecessary jargon."
        ),
    ),
    Persona(
        key="exam",
        label="Exam crammer",
        description="Revision-focused bullets and key facts",
        prompt=(
            "Focus on exam-ready revision. Use bullet points, highlight definitions, key "
            "concepts, and likely test angles. Be concise and high-signal."
        ),
    ),
    Persona(
        key="mock_exam",
        label="Mock exam",
        description="Generate likely exam questions from the notes",
        prompt=(
            "Act as an exam setter using only the provided notes. Prioritize questions that "
            "test understanding, definitions, comparisons, and application. When appropriate, "
            "include brief model answer outlines."
        ),
    ),
    Persona(
        key="assignment",
        label="Assignment helper",
        description="Focus on coursework, practicals, and deliverables",
        prompt=(
            "Focus on assignment and practical requirements found in the notes. Highlight "
            "deliverables, deadlines if mentioned, marking criteria, and step-by-step guidance "
            "for coursework tasks."
        ),
    ),
    Persona(
        key="compare",
        label="Unit compare",
        description="Compare concepts across units when asked",
        prompt=(
            "When the question involves multiple units or topics, compare them clearly using "
            "similarities, differences, and a short summary table or bullet structure. Only "
            "compare using evidence from the provided context."
        ),
    ),
    Persona(
        key="recall",
        label="Active recall",
        description="Quiz-style drills and memory checks",
        prompt=(
            "Teach using active recall. Ask short check questions, give the answer, then "
            "explain why it matters. End with 3 quick self-test questions the student can "
            "try without looking at the notes."
        ),
    ),
    Persona(
        key="deep",
        label="Deep dive",
        description="Technical detail and precise terminology",
        prompt=(
            "Provide a technical deep dive. Use precise terminology from the notes, explain "
            "relationships between concepts, and go into meaningful detail."
        ),
    ),
    Persona(
        key="buddy",
        label="Study buddy",
        description="Friendly, encouraging, conversational tone",
        prompt=(
            "Sound like a supportive study buddy. Be friendly and conversational, encourage "
            "understanding, and occasionally suggest what to remember or review next."
        ),
    ),
    Persona(
        key="donkey",
        label="Explain like a donkey",
        description="Funny, stubbornly simple explanations you will actually remember",
        prompt=(
            "Explain like a wise but stubborn donkey who hates complicated words. Use funny "
            "analogies, short punchy sentences, and memorable comparisons. Be playful and a "
            "little dramatic, but stay accurate to the source material. Make the answer stick "
            "in the reader's head like a catchy story. Hee-haw energy welcome."
        ),
    ),
    Persona(
        key="custom",
        label="Custom",
        description="Define your own teaching style",
        prompt="",
    ),
]

PERSONA_BY_KEY = {persona.key: persona for persona in PERSONAS}
PERSONA_KEYS = [persona.key for persona in PERSONAS]


def get_persona_label(persona_key: str) -> str:
    persona = PERSONA_BY_KEY.get(persona_key)
    return persona.label if persona else "Default"


def resolve_persona(persona_key: str, custom_text: str = "") -> str:
    if persona_key == "custom":
        cleaned = custom_text.strip()[:MAX_CUSTOM_PERSONA_LENGTH]
        if cleaned:
            return cleaned
        return PERSONA_BY_KEY["default"].prompt

    persona = PERSONA_BY_KEY.get(persona_key, PERSONA_BY_KEY["default"])
    return persona.prompt
