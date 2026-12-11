"""What a player may know: the pebbler's side of the table.

An automatic player is handed a ``PlayerView`` and not the engine. The view
offers the moves and whatever the screen shows: which pebbles are where, what
the inspector has said about them, the coins, and the board with its rules.
It offers no number on a pebble (unless the display is not blind), no seed and
no die.

The view keeps the players honest at the level of the interface. It is not a
sandbox: Python code that goes looking for the engine will find it.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, Tuple

from .boards import Board
from .engine import DISPLAY_MODES, GameEngine, Pebble, PebbleId


@dataclass(frozen=True)
class PebbleView:
    """The back of a pebble: its vertex and the attempt that made it."""

    node: str
    version: int

    @property
    def id(self) -> PebbleId:
        return (self.node, self.version)

    @property
    def label(self) -> str:
        return self.node if self.version == 0 else f"{self.node}.{self.version}"


def _back(pebble: Pebble) -> PebbleView:
    return PebbleView(pebble.node, pebble.version)


class PlayerView:
    def __init__(self, engine: GameEngine, show: str = "blind") -> None:
        if show not in DISPLAY_MODES:
            raise ValueError(f"Unknown display mode {show!r}.")
        self.__engine = engine
        self.show = show

    # ------------------------------------------------------------ what is seen
    @property
    def board(self) -> Board:
        return self.__engine.board

    @property
    def coins(self) -> float:
        return self.__engine.stats.coins

    @property
    def finished(self) -> bool:
        return self.__engine.finished

    @property
    def memory(self) -> Dict[str, PebbleView]:
        return {node: _back(pebble) for node, pebble in self.__engine.memory.items()}

    @property
    def library(self) -> Dict[str, Tuple[PebbleView, ...]]:
        return {node: tuple(_back(s) for s in pebbles) for node, pebbles in self.__engine.library.items()}

    def status(self, pebble: PebbleView) -> str:
        return self.__engine.status(pebble.id)

    def is_certified(self, pebble: PebbleView) -> bool:
        return self.__engine.is_certified(pebble.id)

    def certified_record(self, node: str) -> Optional[PebbleView]:
        pebble = self.__engine.certified_record(node)
        return _back(pebble) if pebble else None

    def premises(self, pebble: PebbleView) -> Tuple[PebbleView, ...]:
        """The pebbles that `pebble` was computed from. The pebbler watched the compute."""
        return tuple(PebbleView(*p) for p in self.__engine.pebbles[pebble.id].premises)

    def face(self, pebble: PebbleView) -> str:
        """What the display shows of the pebble: nothing when blind, a sigil, or the number."""
        return self.__engine.format_value(self.__engine.pebbles[pebble.id], self.show)

    def next_compute_error_rate(self) -> float:
        return self.__engine.next_compute_error_rate()

    # --------------------------------------------------------------- the moves
    def load(self, node: str, version: Optional[int] = None) -> PebbleView:
        return _back(self.__engine.load(node, version))

    def compute(self, node: str) -> PebbleView:
        return _back(self.__engine.compute(node))

    def inspect(self, node: str) -> bool:
        return self.__engine.inspect(node)

    def store(self, node: str) -> PebbleView:
        return _back(self.__engine.store(node))

    def forget(self, node: str) -> PebbleView:
        return _back(self.__engine.forget(node))

    def submit(self, version: Optional[int] = None) -> bool:
        return self.__engine.submit(version)

    def give_up(self, reason: str = "") -> None:
        self.__engine.give_up(reason)
