"""Tests for transcribe.py — verbatim page transcription."""

import pytest

from tonywebb.transcribe import _strip_thinking, transcribe_page


class _FakeResponse:
    def __init__(self, text):
        self._text = text

    def text(self):
        return self._text


class _FakeModel:
    # no_thinking_kwargs() keys off model_id substrings (claude/opus/sonnet/haiku)
    # for non-Ollama modules, since it can't be told apart by module name here.
    model_id = "claude-sonnet-4.6"

    def __init__(self):
        self.calls = []
        self.prompts = []

    def prompt(self, *args, **kwargs):
        self.calls.append(kwargs)
        self.prompts.append(args[0] if args else "")
        return _FakeResponse("transcribed text")


class TestTranscribePage:
    def test_disables_thinking_like_extraction_commands(self):
        # Regression test: transcription used to be the only command that
        # didn't disable thinking, an asymmetry with every extraction command.
        model = _FakeModel()
        transcribe_page(model, 1, b"fake-bytes", "image/jpeg")
        assert model.calls[0].get("thinking") is False

    def test_empty_image_bytes_raises(self):
        model = _FakeModel()
        with pytest.raises(ValueError, match="empty"):
            transcribe_page(model, 1, b"", "image/jpeg")

    def test_returns_stripped_text(self):
        model = _FakeModel()
        result = transcribe_page(model, 1, b"fake-bytes", "image/jpeg")
        assert result == "transcribed text"


class TestStripThinking:
    def test_clean_transcription_untouched(self):
        # No reasoning markers -> passed through verbatim.
        text = "KENSWORTH v. DUNSTABLE.\nPlayed on Saturday.\nScores: 120 and 98."
        assert _strip_thinking(text) == text

    def test_orphaned_think_tag_split(self):
        # GLM emits a closing </think> with no opening tag; keep the tail.
        text = "Let me read this. The image shows a scorecard.</think>Bedfordshire Standard: Kensworth won."
        assert _strip_thinking(text) == "Bedfordshire Standard: Kensworth won."

    def test_marker_lines_above_threshold_stripped(self):
        # >= 3 reasoning-marker lines -> everything after the last is the answer.
        text = (
            "Hmm, let me look at this.\n"
            "I think the first team is Kensworth.\n"
            "The image shows two columns.\n"
            "Wait, I should transcribe as printed.\n"
            "Kensworth v Dunstable\n"
            "Scores: 120 all out."
        )
        assert _strip_thinking(text, untagged=True) == "Kensworth v Dunstable\nScores: 120 all out."

    def test_incidental_marker_below_threshold_untouched(self):
        # A genuine transcription may incidentally contain one marker phrase
        # ("looks like"); below the 3-line threshold it must be left alone.
        text = (
            "The bowling looks like it was hostile that afternoon.\n"
            "Kensworth won by 20 runs.\n"
            "A fine game."
        )
        assert _strip_thinking(text, untagged=True) == text

    def test_salvages_answer_joined_at_capital_boundary(self):
        # Reasoning runs straight into the answer on the boundary line at a
        # ".Capital" seam (period directly followed by a capital, no space).
        text = (
            "Hmm, let me look.\n"
            "I think the layout is two columns.\n"
            "I'll go with the printed order.Kensworth v Dunstable: scores 120 all out."
        )
        assert _strip_thinking(text, untagged=True) == "Kensworth v Dunstable: scores 120 all out."

    # Real 1895 scorecard lines. "not out <score>" was once a reasoning marker,
    # which deleted most of the text on ~40 pages.
    SCORECARD = (
        "HEATON MERSEY v. SOUTH MANCHESTER.\n"
        "J. Cooley not out 16\n"
        "H. Marsden not out 23\n"
        "Sawyer (not out) 2\n"
        "J Cookson not out 100\n"
        "Total 169"
    )

    def test_scorecard_not_out_lines_untouched(self):
        assert _strip_thinking(self.SCORECARD) == self.SCORECARD
        assert _strip_thinking(self.SCORECARD, untagged=True) == self.SCORECARD

    def test_marker_phrases_kept_unless_untagged(self):
        text = "I think so.\nIt could be.\nLet me add this.\nKENSWORTH v. DUNSTABLE."
        assert _strip_thinking(text) == text

    def test_transcribe_page_only_guesses_for_glm(self):
        text = "I think so.\nIt could be.\nLet me add this.\nKENSWORTH v. DUNSTABLE."

        class Response:
            def text(self):
                return text

        class Model:
            def __init__(self, model_id):
                self.model_id = model_id

            def prompt(self, *args, **kwargs):
                return Response()

        claude = Model("anthropic/claude-sonnet-5-6")
        assert transcribe_page(claude, 1, b"img", "image/jpeg") == text
        glm = Model("glm-5.2:cloud")
        assert transcribe_page(glm, 1, b"img", "image/jpeg") == "KENSWORTH v. DUNSTABLE."

    def test_contains_two_column_side_by_side_rule(self):
        # Regression test: qwen3.5:397b's real page-1 transcription split
        # side-by-side two-column scorecards (one row per player, both
        # columns on the same printed line -- confirmed against the scan)
        # into two separate sequential lists instead. This happened for BOTH
        # shapes seen on that page: a team's 1st/2nd innings printed side by
        # side, and two different teams' batting printed side by side. Either
        # way it made reconciling against other runs (which kept the correct
        # layout) treat the entire scorecard as one giant dispute. The prompt
        # must say to keep both columns on one line in either case.
        model = _FakeModel()
        transcribe_page(model, 1, b"fake-bytes", "image/jpeg")
        prompt = model.prompts[0]
        assert "SIDE BY SIDE" in prompt
        assert "F. Dickens c Gladman .. .. 6    b Tompkins .. .. 0" in prompt
        assert "F. Love, b L Samm .. 12   E. Goodyear, b Darby .. 33" in prompt
        assert "Do NOT un-flatten" in prompt


def test_transcribe_parser_accepts_collection_url():
    from tonywebb.cli import build_parser
    args = build_parser().parse_args([
        "transcribe",
        "--collection",
        "https://archive.acscricket.com/research/tw/tw_newspaper_cuttings_1939/index.html",
        "--pages", "1",
    ])
    assert args.collection.endswith("1939/index.html")


def test_transcribe_parser_engine_defaults_to_llm():
    from tonywebb.cli import build_parser
    args = build_parser().parse_args(["transcribe", "--pages", "1"])
    assert args.engine == "llm"


def test_transcribe_parser_accepts_paddleocr_engine():
    from tonywebb.cli import build_parser
    args = build_parser().parse_args(
        ["transcribe", "--pages", "1", "--engine", "paddleocr"]
    )
    assert args.engine == "paddleocr"


@pytest.mark.parametrize(
    "collection_arg, expected_dir",
    [
        (None, "data/1895/transcripts/PaddleOCR-VL-1.6"),
        ("tw_newspaper_cuttings_1939", "data/1939/transcripts/PaddleOCR-VL-1.6"),
    ],
)
def test_run_paddleocr_default_output_dir(monkeypatch, collection_arg, expected_dir):
    from tonywebb.cli import build_parser
    import tonywebb.transcribe as transcribe

    captured = {}

    def fake_run_bulk(engine, page_nums, local_dir, session, output_dir, collection):
        captured["output_dir"] = output_dir

    monkeypatch.setattr(transcribe, "_run_bulk", fake_run_bulk)
    monkeypatch.setattr(transcribe, "new_session", lambda: object())
    monkeypatch.setattr(transcribe.config, "paddleocr_token", lambda: "tok")

    argv = ["transcribe", "--pages", "1", "--engine", "paddleocr"]
    if collection_arg is not None:
        argv += ["--collection", collection_arg]
    transcribe.run(build_parser().parse_args(argv))

    assert captured["output_dir"] == expected_dir


def test_run_paddleocr_engine_calls_paddle_not_llm(monkeypatch):
    from tonywebb.cli import build_parser
    import tonywebb.transcribe as transcribe

    calls = {}

    def fake_run_bulk(engine, *rest):
        # Exercise the engine the way the loop would.
        calls["result"] = engine(3, b"img", "image/jpeg", "1895")

    def fake_paddle(session, token, page_num, image_bytes, media_type, model):
        calls["paddle"] = (token, page_num, model)
        return "md text"

    def boom_get_model(name):  # llm must not be touched on the paddle path
        raise AssertionError("llm.get_model should not be called for paddleocr")

    monkeypatch.setattr(transcribe, "_run_bulk", fake_run_bulk)
    monkeypatch.setattr(transcribe, "new_session", lambda: object())
    monkeypatch.setattr(transcribe.config, "paddleocr_token", lambda: "tok")
    monkeypatch.setattr(transcribe.paddle_ocr, "transcribe_page_paddle", fake_paddle)
    monkeypatch.setattr(transcribe.llm, "get_model", boom_get_model)

    transcribe.run(build_parser().parse_args(
        ["transcribe", "--pages", "1", "--engine", "paddleocr"]
    ))

    assert calls["result"] == "md text"
    assert calls["paddle"] == ("tok", 3, "PaddleOCR-VL-1.6")


def test_user_prompt_mentions_collection_season():
    from tonywebb.transcribe import build_user_prompt
    prompt = build_user_prompt(page_num=3, season="1939")
    assert "1939" in prompt
    assert "1895" not in prompt


@pytest.mark.parametrize(
    "collection_arg, expected_dir",
    [
        # --collection omitted: from_arg(None) short-circuits to the
        # DEFAULT_COLLECTION singleton.
        (None, "data/1895/transcripts/gpt-5.4"),
        # --collection explicitly set to the default collection's slug/URL:
        # from_arg() constructs a NEW Collection instance here, == but not
        # `is` DEFAULT_COLLECTION -- regression test for that distinction.
        ("tw_newspaper_cuttings_1895", "data/1895/transcripts/gpt-5.4"),
        (
            "https://archive.acscricket.com/research/tw/tw_newspaper_cuttings_1895/index.html",
            "data/1895/transcripts/gpt-5.4",
        ),
        # A genuinely different collection still gets its own directory.
        ("tw_newspaper_cuttings_1939", "data/1939/transcripts/gpt-5.4"),
    ],
)
def test_run_default_output_dir(monkeypatch, collection_arg, expected_dir):
    from tonywebb.cli import build_parser
    import tonywebb.transcribe as transcribe

    captured = {}

    def fake_run_bulk(model, page_nums, local_dir, session, output_dir, collection):
        captured["output_dir"] = output_dir

    monkeypatch.setattr(transcribe, "_run_bulk", fake_run_bulk)
    monkeypatch.setattr(transcribe.llm, "get_model", lambda name: object())
    monkeypatch.setattr(transcribe, "new_session", lambda: object())

    argv = ["transcribe", "--pages", "1"]
    if collection_arg is not None:
        argv += ["--collection", collection_arg]
    args = build_parser().parse_args(argv)

    transcribe.run(args)

    assert captured["output_dir"] == expected_dir
