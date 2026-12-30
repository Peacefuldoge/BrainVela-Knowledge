"""Single-session, loopback-only workbench knowledge base."""

from __future__ import annotations

import secrets
import socket
import tempfile
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from threading import Thread

from brainvela_knowledge.ingestion.workbench import workbench_files, workbench_metadata


def _guides() -> list[Path]:
    package = Path(__file__).resolve().parent
    folder = package / "guides"
    if not folder.is_dir() and package.parent.name == "src":
        folder = package.parents[1] / "data" / "corpus" / "workbench"
    return workbench_files(folder)


def _build_local(directory: Path, key: str):
    from brainvela_knowledge.api.app import create_app
    from brainvela_knowledge.core.config import Settings
    from brainvela_knowledge.core.container import build_services

    config = Settings(
        _env_file=None,
        api_key=key,
        vector_backend="local",
        embedding_provider="hashing",
        embedding_dimension=1024,
        rerank_provider="none",
        milvus_collection="workbench",
        sqlite_path=directory / "workbench.sqlite3",
        chunk_size=1000,
        chunk_overlap=150,
        llm_base_url="http://127.0.0.1:1/v1",
        llm_api_key="unused",
    )
    services = build_services(config)
    for path in _guides():
        doc = services.indexing.index_bytes(
            filename=path.name,
            content=path.read_bytes(),
            **workbench_metadata(path),
        )
        if doc.status != "completed" or not doc.chunk_count:
            raise RuntimeError(f"Indexing failed for {path.name}")
    return create_app(config, services)


@contextmanager
def local_workbench_service() -> Iterator[tuple[str, str]]:
    """Run an ephemeral index with the existing retrieval API; no uploads are indexed on startup."""
    import uvicorn

    key = secrets.token_urlsafe(32)
    with tempfile.TemporaryDirectory(prefix="brainvela-guides-") as tmp, socket.socket() as sock:
        app = _build_local(Path(tmp), key)
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        server = uvicorn.Server(
            uvicorn.Config(
                app,
                log_level="warning",
                access_log=False,
                ws="none",
                timeout_graceful_shutdown=5,
            )
        )
        thread = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            deadline = time.monotonic() + 15
            while not server.started:
                if not thread.is_alive() or time.monotonic() > deadline:
                    raise RuntimeError("Local workbench retrieval service did not start")
                time.sleep(0.02)
            yield f"http://127.0.0.1:{port}", key
        finally:
            server.should_exit = True
            thread.join(timeout=10)
            if thread.is_alive():
                raise RuntimeError("Local workbench retrieval service failed to stop")
