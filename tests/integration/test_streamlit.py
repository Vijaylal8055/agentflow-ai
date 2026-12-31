from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_streamlit_demo_workflow(monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "streamlit.sqlite3"))
    monkeypatch.setenv("GROQ_API_KEY", "")
    entrypoint = Path(__file__).resolve().parents[2] / "streamlit_app.py"
    app = AppTest.from_file(entrypoint, default_timeout=10).run()
    assert not app.exception
    next(button for button in app.button if button.label == "Generate plan").click().run()
    assert not app.exception
    next(button for button in app.button if button.label == "Approve and run").click().run()
    assert not app.exception
    assert any(heading.value == "Structured brief" for heading in app.subheader)
    assert any(caption.value == "Inference provider: Demo" for caption in app.caption)
