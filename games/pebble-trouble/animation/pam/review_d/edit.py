"""Shared drawing holds, indexed by one-based Blender frame."""

import json
from pathlib import Path


def drawing_holds():
    result = {}
    for first, last, source in json.loads(
        Path(__file__).with_name("holds.json").read_text()
    ):
        if not 1 <= first <= last <= 1402:
            raise ValueError(f"Bad hold range {first}–{last}")
        for f in range(first, last + 1):
            if f in result or (source is None) != (469 <= f <= 518):
                raise ValueError(f"Bad hold on frame {f}")
            result[str(f)] = source
    for source in result.values():
        if source is not None and (
            str(source) in result or not 1 <= source <= 1402 or 995 <= source <= 1019
        ):
            raise ValueError(f"Invalid held drawing {source}")
    return result
