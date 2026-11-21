"""Geração de roteiro via OpenRouter (API compatível com OpenAI)."""
from __future__ import annotations

import json
import re

import requests

from .config import CFG

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

SYSTEM_PROMPT = """You are a scriptwriter for an educational YouTube channel.
You write accurate, specific, opinionated scripts with a clear point of view —
never generic filler. Every claim must be something a careful expert would stand behind.

Return ONLY a JSON object, no markdown, with this exact shape:
{
  "title": "YouTube title, max 90 chars",
  "description": "YouTube description, 2-4 short paragraphs",
  "tags": ["tag1", "tag2"],
  "scenes": [
    {
      "narration": "What the narrator says in this scene (1-4 sentences).",
      "visual": <one of the visual objects below>
    }
  ]
}

Visual objects:
- {"type": "text", "heading": "short heading", "bullets": ["optional", "max 4"]}
- {"type": "stock", "query": "2-4 word English search for stock footage"}
- {"type": "ai", "prompt": "detailed English prompt for a 5-second cinematic AI video clip"}

Rules:
- The first scene is a hook (type "text" with a punchy heading).
- Use "ai" ONLY when no stock footage could show the idea. At most {max_ai} "ai" scenes.
- Prefer "text" scenes for key numbers, lists and definitions.
- Write the narration in {language}. Headings and bullets also in {language}.
- Target total narration length: about {words} words.
"""


def _extract_json(text: str) -> dict:
    text = text.strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    if fenced:
        text = fenced.group(1)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("O modelo não devolveu JSON.")
    return json.loads(text[start : end + 1])


def _validate(script: dict) -> dict:
    if not script.get("scenes"):
        raise ValueError("Roteiro sem cenas.")
    ai_count = 0
    for i, scene in enumerate(script["scenes"]):
        if not scene.get("narration", "").strip():
            raise ValueError(f"Cena {i + 1} sem narração.")
        visual = scene.get("visual") or {}
        vtype = visual.get("type")
        if vtype == "ai":
            ai_count += 1
            # Corta o excesso para controlar o custo da GPU.
            if ai_count > CFG.max_ai_scenes:
                scene["visual"] = {"type": "stock", "query": visual.get("prompt", "")[:40]}
        elif vtype not in ("text", "stock"):
            scene["visual"] = {"type": "text", "heading": scene["narration"][:60], "bullets": []}
    script.setdefault("tags", [])
    script.setdefault("description", "")
    script.setdefault("title", "Untitled")
    return script


def write_script(topic: str, minutes: float = 5.0, notes: str = "") -> dict:
    if not CFG.openrouter_key:
        raise RuntimeError("Defina OPENROUTER_API_KEY no .env")

    language = "Brazilian Portuguese" if CFG.language == "pt" else "English"
    words = int(minutes * 150)  # ~150 palavras por minuto narrado
    system = (
        SYSTEM_PROMPT.replace("{max_ai}", str(CFG.max_ai_scenes))
        .replace("{language}", language)
        .replace("{words}", str(words))
    )
    user = f"Topic: {topic}"
    if notes:
        user += f"\n\nCreator's own notes and point of view (use them, they matter most):\n{notes}"

    resp = requests.post(
        OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {CFG.openrouter_key}",
            "Content-Type": "application/json",
            "X-Title": "oneframe",
        },
        json={
            "model": CFG.openrouter_model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.7,
        },
        timeout=300,
    )
    if resp.status_code != 200:
        raise RuntimeError(f"OpenRouter {resp.status_code}: {resp.text[:500]}")
    data = resp.json()
    content = data["choices"][0]["message"]["content"]
    usage = data.get("usage", {})
    print(f"[llm] tokens: {usage.get('prompt_tokens')} in / {usage.get('completion_tokens')} out")
    return _validate(_extract_json(content))
