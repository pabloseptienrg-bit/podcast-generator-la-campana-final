"""Pruebas mínimas del scaffolding: sin red, sin credenciales y sin APIs externas."""

import importlib
import re
import subprocess
from importlib import metadata
from pathlib import Path

import pytest
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent.parent
ENV_EXAMPLE = ROOT / ".env.example"

EXPECTED_VARS = {
    "GEMINI_API_KEY",
    "GEMINI_SCRIPT_MODEL",
    "GEMINI_IMAGE_MODEL",
    "GEMINI_TTS_MODEL",
    "R2_ACCOUNT_ID",
    "R2_ACCESS_KEY_ID",
    "R2_SECRET_ACCESS_KEY",
    "R2_BUCKET_NAME",
    "R2_PUBLIC_BASE_URL",
    "GMAIL_USER",
    "GMAIL_APP_PASSWORD",
    "GMAIL_TO",
    "PODCAST_BASE_URL",
    "ALLOW_EDGE_FALLBACK",
}

SENSITIVE_VARS = {
    "GEMINI_API_KEY",
    "R2_ACCOUNT_ID",
    "R2_ACCESS_KEY_ID",
    "R2_SECRET_ACCESS_KEY",
    "GMAIL_USER",
    "GMAIL_APP_PASSWORD",
    "GMAIL_TO",
}


def test_env_example_documents_expected_variables():
    assert set(dotenv_values(ENV_EXAMPLE, encoding="utf-8")) == EXPECTED_VARS


@pytest.mark.parametrize("name", sorted(SENSITIVE_VARS))
def test_env_example_sensitive_variables_are_empty(name):
    # Sin mostrar el valor en el fallo: podría ser un secreto real.
    is_empty = dotenv_values(ENV_EXAMPLE, encoding="utf-8")[name] == ""
    assert is_empty, f"{name} debe quedar vacía en .env.example"


@pytest.mark.parametrize(
    ("kind", "pattern"),
    [
        ("clave de Google", r"AIza[\w-]{20,}"),
        ("token de Notion", r"\b(?:ntn|secret)_[A-Za-z0-9]{20,}"),
        ("correo electrónico", r"[\w.+-]+@[\w-]+\.\w+"),
    ],
)
def test_env_example_has_no_secret_patterns(kind, pattern):
    found = re.search(pattern, ENV_EXAMPLE.read_text(encoding="utf-8")) is not None
    assert not found, f"Posible {kind} en .env.example"


def is_git_ignored(path: str) -> bool:
    result = subprocess.run(
        ["git", "check-ignore", "--quiet", "--no-index", path],
        cwd=ROOT,
        capture_output=True,
        timeout=10,
    )
    assert result.returncode in (0, 1), result.stderr.decode("utf-8", errors="replace")
    return result.returncode == 0


@pytest.mark.parametrize(
    "path",
    [
        ".env",
        ".env.local",
        ".venv/pyvenv.cfg",
        "outputs/2026-01-01/episode.mp3",
        "outputs/2026-01-01/script.json",
        "logs/pipeline.log",
        "logs/run.txt",
        "episode.wav",
        "captura.png",
        "notion_token.txt",
        "spotify_cookies.json",
        "chrome_profile/Default/Preferences",
        "temp_user_data/Default/Preferences",
    ],
)
def test_sensitive_and_generated_paths_are_ignored(path):
    assert is_git_ignored(path)


@pytest.mark.parametrize("path", [".env.example", "assets/show_cover_default.png", "config.py"])
def test_versioned_paths_are_not_ignored(path):
    assert not is_git_ignored(path)


def test_project_is_installed():
    assert metadata.version("podcast-generator-la-campana-final")


@pytest.mark.parametrize("module", ["google.genai", "pydantic", "dotenv", "boto3", "edge_tts"])
def test_core_dependencies_are_importable(module):
    assert importlib.import_module(module)
