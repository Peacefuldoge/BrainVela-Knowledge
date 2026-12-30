"""BrainVela public interfaces and migration guarantees."""
from importlib import import_module
from pathlib import Path
import subprocess
import sys
import tomllib

import pytest

from brainvela_knowledge import __version__
from brainvela_knowledge.api.app import app
from brainvela_knowledge.core.config import Settings
from brainvela_knowledge.workbench import _guides

ROOT = Path(__file__).resolve().parents[1]


def test_public_identity():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project["name"] == "brainvela-knowledge"
    assert app.title == "BrainVela Knowledge"
    assert app.version == __version__ == project["version"] == "0.5.0"
    assert len(_guides()) == 9
    for cmd in ("brainvela-knowledge", "brainvela-rag", "eeg-rag"):
        assert project["scripts"][cmd] == "brainvela_knowledge.cli:main"


@pytest.mark.parametrize("name", ["api.app", "cli", "workbench", "core.config", "schemas.models"])
def test_legacy_module_is_alias(name):
    assert import_module(f"eeg_agent_rag.{name}") is import_module(f"brainvela_knowledge.{name}")


@pytest.mark.parametrize("pkg", ["brainvela_knowledge", "eeg_agent_rag", "eeg_agent_rag.cli"])
def test_module_entrypoint(pkg):
    result = subprocess.run(
        [sys.executable, "-m", pkg, "--help"], cwd=ROOT / "src", capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "brainvela-knowledge" in result.stdout


def test_config_alias_precedence(monkeypatch, tmp_path):
    dotenv = tmp_path / ".env"
    dotenv.write_text("RAG_API_KEY=old\nBRAINVELA_RAG_API_KEY=new\n", encoding="utf-8")
    for key in ("RAG_API_KEY", "BRAINVELA_RAG_API_KEY"):
        monkeypatch.delenv(key, raising=False)
    assert Settings(_env_file=dotenv).api_key == "new"
    monkeypatch.setenv("RAG_API_KEY", "legacy")
    assert Settings(_env_file=dotenv).api_key == "legacy"
    monkeypatch.setenv("BRAINVELA_RAG_API_KEY", "current")
    assert Settings(_env_file=dotenv).api_key == "current"
    assert Settings(_env_file=dotenv, api_key="local").api_key == "local"
