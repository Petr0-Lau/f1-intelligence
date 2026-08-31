from __future__ import annotations

import os
import shutil
import stat
import sys
import tempfile
from pathlib import Path

import yaml


CONFIG_PATH = Path("/etc/petronews/mihomo/config.yaml")
PROVIDER_NAME = "petro-subscription"


def main() -> None:
    url = sys.stdin.read().strip()
    if not url.startswith(("https://", "http://")):
        raise SystemExit("subscription must use http(s)")
    data = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8")) or {}
    providers = data.setdefault("proxy-providers", {})
    provider = providers.setdefault(PROVIDER_NAME, {})
    provider["type"] = "http"
    provider["url"] = url
    provider["interval"] = 3600
    provider["proxy"] = "DIRECT"
    provider["header"] = {"User-Agent": ["mihomo"]}

    backup = CONFIG_PATH.with_name(CONFIG_PATH.name + ".before-subscription")
    if not backup.exists():
        shutil.copy2(CONFIG_PATH, backup)

    fd, temp_name = tempfile.mkstemp(
        dir=str(CONFIG_PATH.parent), prefix=".config.yaml.", text=True
    )
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            yaml.safe_dump(data, handle, allow_unicode=True, sort_keys=False)
            handle.flush()
            os.fsync(handle.fileno())
        original = CONFIG_PATH.stat()
        os.chmod(temp_path, stat.S_IMODE(original.st_mode))
        os.chown(temp_path, original.st_uid, original.st_gid)
        os.replace(temp_path, CONFIG_PATH)
    finally:
        temp_path.unlink(missing_ok=True)

    print("subscription_configured=true")
    print(f"provider={PROVIDER_NAME}")
    print(f"backup_created={backup.exists()}")


if __name__ == "__main__":
    main()
