from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from clash_proc_sup.core import Scheme, Target, TargetKind


def _scheme_to_dict(scheme: Scheme) -> dict:
    return {
        "name": scheme.name,
        "bindings": {
            process_name: {"kind": target.kind.value, "name": target.name}
            for process_name, target in scheme.bindings.items()
        },
    }


def scheme_from_dict(data: dict) -> Scheme:
    bindings: dict[str, Target] = {}
    for process_name, raw in data.get("bindings", {}).items():
        bindings[process_name] = Target(
            kind=TargetKind(raw["kind"]),
            name=raw.get("name"),
        )
    return Scheme(name=data["name"], bindings=bindings)


@dataclass
class SchemeStore:
    """Named schemes plus last-applied name, on disk. Never talks to Clash."""

    root: Path

    def __post_init__(self) -> None:
        self.root = Path(self.root)
        self._schemes_dir.mkdir(parents=True, exist_ok=True)

    @property
    def _schemes_dir(self) -> Path:
        return self.root / "schemes"

    @property
    def _applied_path(self) -> Path:
        return self.root / "applied.json"

    def save(self, scheme: Scheme) -> None:
        path = self._schemes_dir / f"{scheme.name}.json"
        path.write_text(
            json.dumps(_scheme_to_dict(scheme), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load(self, name: str) -> Scheme | None:
        path = self._schemes_dir / f"{name}.json"
        if not path.is_file():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return scheme_from_dict(data)

    def list_names(self) -> list[str]:
        return sorted(path.stem for path in self._schemes_dir.glob("*.json"))

    def applied_name(self) -> str | None:
        if not self._applied_path.is_file():
            return None
        data = json.loads(self._applied_path.read_text(encoding="utf-8"))
        name = data.get("name")
        return name if name else None

    def mark_applied(self, name: str) -> None:
        self._applied_path.write_text(
            json.dumps({"name": name}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
