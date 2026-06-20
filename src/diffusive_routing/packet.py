"""Packet data structure carrying CREP routing metadata."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Packet:
    src: Any
    dst: Any
    payload: bytes = b""
    path: list[Any] = field(default_factory=list)
    total_resistance: float = 0.0
    delivered: bool = False
