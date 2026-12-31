from pathlib import Path


def safe_join(base_dir: str, relative_name: str) -> Path:
    base = Path(base_dir).resolve()
    target = (base / relative_name).resolve()
    if base not in target.parents and target != base:
        raise ValueError("Path traversal detected.")
    return target
