"""What a player may know: the wizard's side of the table.

An automatic player is handed a ``PlayerView`` and not the engine. The view
offers the moves and whatever the screen shows: which slips are where, what
the inspector has said about them, the coins, and the board with its rules.
It offers no number on a slip (unless the display is not blind), no seed and
no die.

The view keeps the players honest at the level of the interface. It is not a
sandbox: Python code that goes looking for the engine will find it.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, Tuple

from .boards import Board
from .engine import DISPLAY_MODES, GameEngine, Slip, SlipId


@dataclass(frozen=True)
class SlipView:
    """The back of a slip: its vertex and the attempt that made it."""

    node: str
    version: int

    @property
    def id(self) -> SlipId:
        return (self.node, self.version)

    @property
    def label(self) -> str:
        return self.node if self.version == 0 else f"{self.node}.{self.version}"


def _back(slip: Slip) -> SlipView:
    return SlipView(slip.node, slip.version)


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
    def memory(self) -> Dict[str, SlipView]:
        return {node: _back(slip) for node, slip in self.__engine.memory.items()}

    @property
    def library(self) -> Dict[str, Tuple[SlipView, ...]]:
        return {node: tuple(_back(s) for s in slips) for node, slips in self.__engine.library.items()}

    def status(self, slip: SlipView) -> str:
        return self.__engine.status(slip.id)

    def is_certified(self, slip: SlipView) -> bool:
        return self.__engine.is_certified(slip.id)

    def certified_record(self, node: str) -> Optional[SlipView]:
        slip = self.__engine.certified_record(node)
        return _back(slip) if slip else None

    def premises(self, slip: SlipView) -> Tuple[SlipView, ...]:
        """The slips that `slip` was computed from. The wizard watched the compute."""
        return tuple(SlipView(*p) for p in self.__engine.slips[slip.id].premises)

    def face(self, slip: SlipView) -> str:
        """What the display shows of the slip: nothing when blind, a sigil, or the number."""
        return self.__engine.format_value(self.__engine.slips[slip.id], self.show)

    def next_compute_error_rate(self) -> float:
        return self.__engine.next_compute_error_rate()

    # --------------------------------------------------------------- the moves
    def load(self, node: str, version: Optional[int] = None) -> SlipView:
        return _back(self.__engine.load(node, version))

    def compute(self, node: str) -> SlipView:
        return _back(self.__engine.compute(node))

    def inspect(self, node: str) -> bool:
        return self.__engine.inspect(node)

    def store(self, node: str) -> SlipView:
        return _back(self.__engine.store(node))

    def forget(self, node: str) -> SlipView:
        return _back(self.__engine.forget(node))

    def open_chest(self, version: Optional[int] = None) -> bool:
        return self.__engine.open_chest(version)

    def give_up(self, reason: str = "") -> None:
        self.__engine.give_up(reason)
