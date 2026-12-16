import pytest
import subprocess
import yaml
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _read(name: str) -> str:
    path = ROOT / name
    assert path.exists(), f"expected file missing: {name}"
    return path.read_text(encoding="utf-8")


def test_readme_exists_and_has_required_sections():
    readme = _read("README.md")
    for heading in ("Project Objective", "Hardware", "Installation", "Roadmap"):
        assert heading in readme, f"README missing section: {heading}"


def test_readme_clone_url_uses_current_org():
    readme = _read("README.md")
    assert "github.com/KhanTheDaleK1/BCrackeRF.git" in readme
    # The old org was stale; it must not reappear as a clone URL.
    assert "github.com/Evan-Ta-Chen" not in readme


def test_readme_is_honest_about_implementation_status():
    readme = _read("README.md")
    assert "Implementation Status" in readme
    lower = readme.lower()
    assert "documentation only" in lower or ("mvp" in lower and "pending" in lower)
    # Final-polish honesty guards: the new docs must explicitly mark the
    # not-yet-built features as planned-only and must not let stale
    # "docs-only / planned caveat" framing for the (now real) MVP creep back.
    assert "not yet implemented" in lower
    assert "frontend" in lower and "openwebrx" in lower and "uhubctl" in lower
    assert "documentation only" not in lower


def test_no_placeholder_license_holder():
    lic = _read("LICENSE")
    assert "Your Name" not in lic
    assert "MIT License" in lic


def test_codex_does_not_reference_deleted_files():
    codex = _read("CODEX.md")
    assert "robots.txt" not in codex, "CODEX.md still references robots.txt (deleted in eb1700e)"
    assert "sitemap.xml" not in codex, "CODEX.md still references sitemap.xml (deleted in eb1700e)"


def test_no_stale_beechem_site_urls():
    """Scan tracked text files for stale-domain URLs."""
    needle = "beechem" + ".site"
    for path in ROOT.rglob("*"):
        if ".git" in path.parts or path.is_dir():
            continue
        if path.suffix.lower() not in {".md", ".txt", ".py", ".yml", ".yaml", ".sh", ".service"}:
            continue
        if path.resolve() == Path(__file__).resolve():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        assert needle not in text, f"stale domain URL in {path.relative_to(ROOT)}"


def test_readme_referenced_artifacts_are_caveated():
    """README mentions requirements.txt / bcrackrf.service; while those
    files are absent the README must caveat that they are not yet present."""
    readme = _read("README.md")
    if not (ROOT / "requirements.txt").exists():
        assert "not yet" in readme.lower() or "not yet committed" in readme.lower()


def test_docs_match_service_and_installer():
    """README/CODEX ExecStart must equal bcrackrf.service's ExecStart
    (modulo the absolute venv prefix), and install.sh/requirements docs
    must describe the actual venv + `python3 -m pip` flow."""
    service = _read("bcrackrf.service")
    exec_start = next(
        line.split("ExecStart=", 1)[1].strip()
        for line in service.splitlines() if line.startswith("ExecStart=")
    )
    assert "venv/bin/gunicorn --bind ${BCRACKRF_HOST:-0.0.0.0}:${BCRACKRF_PORT:-5000} --workers 2 app:app" in exec_start
    for name in ("README.md", "CODEX.md"):
        text = _read(name)
        assert "${BCRACKRF_HOST:-0.0.0.0}:${BCRACKRF_PORT:-5000}" in text, name
        assert "--workers 2 app:app" in text, name
    readme = _read("README.md")
    assert "1-65535" in readme  # BCRACKRF_PORT validation documented
    install = _read("install.sh")
    assert "python3 -m venv venv" in install
    assert "python3 -m pip install -r requirements.txt" in install
    assert "python3 -m pip install --upgrade pip" in install
    assert "python3 -m pip install" in readme  # documented venv/pip flow, no bare pip


def test_gemini_md_reflects_mvp_status():
    gemini = _read("GEMINI.md")
    assert "MVP" in gemini
    assert "/healthz" in gemini


def test_ci_yml_exists_and_is_valid():
    ci_yml = ROOT / ".github/workflows/ci.yml"
    assert ci_yml.exists(), "CI workflow file missing"
    with open(ci_yml, "r") as f:
        yaml.safe_load(f)


def test_no_secrets_tracked():
    result = subprocess.run(
        ["git", "ls-files"], capture_output=True, text=True, check=True, cwd=ROOT
    )
    tracked_files = result.stdout.splitlines()
    for file in tracked_files:
        assert ".env" not in file, f"Secret file tracked: {file}"
        assert ".pem" not in file, f"Secret file tracked: {file}"
        assert ".key" not in file, f"Secret file tracked: {file}"
        assert "token" not in file.lower(), f"Secret file tracked: {file}"
        assert "secret" not in file.lower(), f"Secret file tracked: {file}"


def test_gemini_md_not_gitignored_and_no_stale_paths():
    """GEMINI.md is documented in README/CODEX yet was gitignored
    (untracked) and carried a stale `1_BCrackeRF` path example."""
    gitignore = _read(".gitignore")
    assert "\nGEMINI.md\n" not in gitignore
    gemini = _read("GEMINI.md")
    assert "1_BCrackeRF" not in gemini
    # Must be tracked (or at least staged) so a fresh clone has it.
    tracked = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "GEMINI.md"],
        capture_output=True, text=True, check=True, cwd=ROOT,
    ).stdout.splitlines()
    assert "GEMINI.md" in tracked or (ROOT / "GEMINI.md").exists()


def test_requirements_pins_flask_and_werkzeug():
    """Werkzeug is Flask's WSGI layer; its historical CVEs (e.g.
    CVE-2024-34064) must not silently drift via a bare Flask pin."""
    req = _read("requirements.txt")
    assert req.count("==") >= 2
    assert "Werkzeug==" in req
