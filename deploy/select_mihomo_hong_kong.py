from __future__ import annotations

import os
import shutil
import stat
import tempfile
from pathlib import Path

import yaml


CONFIG_PATH = Path("/etc/petronews/mihomo/config.yaml")
PROVIDER_NAME = "petro-subscription"
HONG_KONG_FILTER = r"(?i)(香港|Hong ?Kong|HK)"


def main() -> None:
    data = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8")) or {}
    groups = data.get("proxy-groups") or []
    selected = False
    for group in groups:
        if not isinstance(group, dict):
            continue
        if PROVIDER_NAME in (group.get("use") or []):
            group["filter"] = HONG_KONG_FILTER
            selected = True
    if not selected:
        raise SystemExit("no proxy group uses petro-subscription")

    backup = CONFIG_PATH.with_name(CONFIG_PATH.name + ".before-hong-kong")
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
    print(f"filter={HONG_KONG_FILTER}")
    print(f"backup_created={backup.exists()}")


if __name__ == "__main__":
    main()
