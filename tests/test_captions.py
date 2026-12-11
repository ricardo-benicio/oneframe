from oneframe import captions


def W(text, start, end):
    return {"text": text, "start": start, "end": end}


def test_group_lines_breaks_on_sentence_end():
    words = [W("Hello", 0.0, 0.3), W("world.", 0.3, 0.7), W("Next", 0.8, 1.0), W("line", 1.0, 1.3)]
    lines = captions.group_lines(words)
    assert [len(l["words"]) for l in lines] == [2, 2]
    assert lines[0]["start"] == 0.0 and lines[0]["end"] == 0.7


def test_group_lines_breaks_on_max_words_and_gap():
    words = [W(f"w{i}", i * 0.2, i * 0.2 + 0.1) for i in range(8)]
    assert [len(l["words"]) for l in captions.group_lines(words, max_words=6)] == [6, 2]
    gap = [W("a", 0.0, 0.2), W("b", 2.0, 2.2)]
    assert len(captions.group_lines(gap, max_gap=0.6)) == 2


def test_group_lines_empty():
    assert captions.group_lines([]) == []


def test_to_srt_format(tmp_path):
    lines = [{"start": 0.0, "end": 1.5, "words": [W("Olá", 0, 0.7), W("mundo", 0.7, 1.5)]},
             {"start": 3725.25, "end": 3726.0, "words": [W("fim", 3725.25, 3726.0)]}]
    out = tmp_path / "c.srt"
    captions.to_srt(lines, out)
    text = out.read_text(encoding="utf-8")
    assert "1\n00:00:00,000 --> 00:00:01,500\nOlá mundo" in text
    assert "2\n01:02:05,250 --> 01:02:06,000\nfim" in text


# --- align: texto do roteiro + tempos do Whisper (casos reais de erro do Whisper em pt) ---


def _asr(text, start=0.0, step=0.3):
    return [W(w, round(start + i * step, 3), round(start + (i + 1) * step - 0.05, 3)) for i, w in enumerate(text.split())]


def test_align_uses_script_text_for_garbled_numbers():
    script = "num carro anunciado por R$ 81.950. A IA redigiu o texto"
    asr = _asr("num carro anunciado por R $ 1 ,81 ,950. Aí há redigir o texto")
    out = captions.align(script, asr)
    assert [w["text"] for w in out] == script.split()  # texto exato do roteiro, com R$ e 81.950.
    starts = [w["start"] for w in out]
    assert starts == sorted(starts) and all(w["end"] >= w["start"] for w in out)
    assert out[0]["start"] == asr[0]["start"]  # palavras que casam mantêm o tempo
    assert out[-1]["end"] == asr[-1]["end"]


def test_align_fixes_acronyms_and_keeps_question_mark_for_line_breaks():
    script = "A tabela FIPE é gratuita. Esse carro já bateu? Pedido de PIX."
    asr = _asr("A tabela FIP é gratuita. Esse carro já bateu. Pedido de PX.")
    out = captions.align(script, asr)
    assert [w["text"] for w in out] == script.split()
    assert [len(l["words"]) for l in captions.group_lines(out)] == [5, 4, 3]  # quebra em . e ?


def test_align_handles_words_the_asr_swallowed_and_empty_asr():
    out = captions.align("um dois três quatro", [W("um", 0.0, 0.4), W("quatro", 1.0, 1.4)])
    assert [w["text"] for w in out] == ["um", "dois", "três", "quatro"]
    assert 0.4 <= out[1]["start"] <= out[2]["end"] <= 1.0
    assert [w["text"] for w in captions.align("sem asr aqui", [], duration=3.0)] == ["sem", "asr", "aqui"]
    assert captions.align("sem duração", []) == [] and captions.align("", _asr("ruído")) == []
