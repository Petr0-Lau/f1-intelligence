from __future__ import annotations

import os
import stat
import tempfile
import urllib.request
from pathlib import Path

import yaml


CONFIG_PATH = Path("/etc/petronews/mihomo/config.yaml")


def main() -> None:
    config = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8")) or {}
    provider = (config.get("proxy-providers") or {}).get("petro-subscription") or {}
    url = str(provider.get("url") or "")
    target = Path(str(provider.get("path") or ""))
    if not url.startswith(("https://", "http://")) or not target.is_absolute():
        raise SystemExit("provider URL/path is not configured")

    request = urllib.request.Request(url, headers={"User-Agent": "mihomo"})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = response.read(8 * 1024 * 1024)
    data = yaml.safe_load(payload) or {}
    proxies = data.get("proxies") if isinstance(data, dict) else None
    if not isinstance(proxies, list) or not proxies:
        raise SystemExit("subscription returned no proxy list")

    target.parent.mkdir(parents=True, exist_ok=True)
    original = target.stat() if target.exists() else CONFIG_PATH.stat()
    fd, temp_name = tempfile.mkstemp(dir=str(target.parent), prefix=".provider.", text=True)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload.decode("utf-8", errors="replace"))
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temp_path, stat.S_IMODE(original.st_mode) | stat.S_IWGRP)
        os.chown(temp_path, original.st_uid, original.st_gid)
        os.replace(temp_path, target)
    finally:
        temp_path.unlink(missing_ok=True)
    print(f"proxy_count={len(proxies)}")
    print(f"provider_file={target.name}")


if __name__ == "__main__":
    main()
