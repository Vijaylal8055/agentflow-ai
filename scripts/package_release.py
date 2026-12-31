"""Package the built local application from an explicit set of project files."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0"


def main() -> None:
    dist = ROOT / "frontend" / "dist"
    if not (dist / "index.html").is_file():
        raise SystemExit("Build the frontend first with npm --prefix frontend run build.")

    files = [ROOT / name for name in (
        "README.md", "AGENTS.md", ".env.example", ".gitignore", "pyproject.toml",
        "streamlit_app.py", "requirements.txt",
        "frontend/package.json", "frontend/package-lock.json", "frontend/index.html",
        "frontend/vite.config.js", "scripts/package_release.py", "scripts/generate_guide.py",
        "docs/run-release.md", "docs/agentflow-ai-working-guide.pdf",
    )]
    files.extend((ROOT / "backend").rglob("*.py"))
    files.extend((ROOT / "tests").rglob("*.py"))
    files.extend((ROOT / "docs").rglob("*.md"))
    files.extend((ROOT / "frontend" / "src").rglob("*"))
    files.extend(dist.rglob("*"))

    output = ROOT / "releases" / f"agentflow-ai-{VERSION}.zip"
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for path in sorted(set(files)):
            if path.is_file():
                archive.write(path, Path(f"agentflow-ai-{VERSION}") / path.relative_to(ROOT))
    print(output)


if __name__ == "__main__":
    main()
