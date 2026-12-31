"""Locate the Android Emulator netsim gRPC port on a Windows host."""

from __future__ import annotations

import os
import pathlib
import tempfile
from collections.abc import Mapping, Sequence

DEFAULT_TRANSPORT = "android-netsim"


def _candidate_dirs(environ: Mapping[str, str]) -> list[pathlib.Path]:
    dirs: list[pathlib.Path] = []
    for key in ("TMP", "TEMP"):
        value = environ.get(key)
        if value:
            dirs.append(pathlib.Path(value))
    dirs.append(pathlib.Path(tempfile.gettempdir()))
    local_app_data = environ.get("LOCALAPPDATA")
    if local_app_data:
        dirs.append(pathlib.Path(local_app_data) / "Temp")
    return dirs


def resolve_netsim_transport(
    transport: str | None = None,
    *,
    search_dirs: Sequence[os.PathLike[str] | str] | None = None,
    environ: Mapping[str, str] | None = None,
) -> str:
    """Return the Bumble transport spec for the running Android Emulator netsim.

    The emulator writes ``netsim.ini`` (with ``grpc.port=<port>``) into its temp
    directory. When that file is found, pass an explicit ``host:port`` so discovery
    does not depend on matching TMP/TEMP between the terminal and the emulator.
    Falls back to Bumble's ``android-netsim`` default discovery when no ini exists.
    """
    if transport:
        return transport

    env = os.environ if environ is None else environ
    dirs = (
        [pathlib.Path(path) for path in search_dirs]
        if search_dirs is not None
        else _candidate_dirs(env)
    )

    for directory in dirs:
        ini = directory / "netsim.ini"
        try:
            if not ini.is_file():
                continue
            for line in ini.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.startswith("grpc.port="):
                    port = line.split("=", 1)[1].strip()
                    if port.isdigit():
                        return f"{DEFAULT_TRANSPORT}:127.0.0.1:{port}"
        except OSError:
            continue

    return DEFAULT_TRANSPORT
