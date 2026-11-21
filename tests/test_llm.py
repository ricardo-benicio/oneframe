import pytest

from oneframe import llm


def test_extract_json_plain():
    assert llm._extract_json('{"a": 1}') == {"a": 1}


def test_extract_json_fenced_and_noisy():
    text = 'Claro! Aqui está:\n```json\n{"title": "x", "scenes": []}\n```\nBoa sorte.'
    assert llm._extract_json(text)["title"] == "x"


def test_extract_json_without_json():
    with pytest.raises(ValueError):
        llm._extract_json("sem json aqui")


def _scene(visual, narration="Fala da cena."):
    return {"narration": narration, "visual": visual}


def test_validate_limits_ai_scenes_and_defaults():
    script = {"scenes": [
        _scene({"type": "ai", "prompt": "drone over forest at sunrise"}),
        _scene({"type": "ai", "prompt": "second ai scene should become stock"}),
    ]}
    out = llm._validate(script)
    assert out["scenes"][0]["visual"]["type"] == "ai"
    assert out["scenes"][1]["visual"]["type"] == "stock"  # MAX_AI_SCENES=1 nos testes
    assert out["title"] == "Untitled" and out["tags"] == [] and out["description"] == ""


def test_validate_unknown_visual_becomes_text():
    out = llm._validate({"scenes": [_scene({"type": "hologram"}, "Uma narração longa o bastante.")]})
    assert out["scenes"][0]["visual"]["type"] == "text"


def test_validate_rejects_empty():
    with pytest.raises(ValueError):
        llm._validate({"scenes": []})
    with pytest.raises(ValueError):
        llm._validate({"scenes": [_scene({"type": "text", "heading": "h"}, "   ")]})


def test_write_script_requires_key():
    with pytest.raises(RuntimeError, match="OPENROUTER_API_KEY"):
        llm.write_script("tema")
