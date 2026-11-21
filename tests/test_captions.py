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
