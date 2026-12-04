from pathlib import Path

root = Path(__file__).resolve().parent


def read(name):
    return (root / name).read_text(encoding="utf-8")


page = read("base.html").replace("__CSS__", read("style.css"))
script = read("app.js").replace(
    "__DATA__", read("fixtures.json").replace("<", r"\u003c")
)
(root.parent / "Python-ID.html").write_text(
    page.replace("__JS__", script), encoding="utf-8"
)
