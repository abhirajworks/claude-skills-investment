"""src/gen/mosaic_palette.py - series colours for NEW data (Stacks group: mosaic, bar_mosaic, stacked_column,
stacked_column_100 import it). Gallery records carry their own colours and never use this.

The gallery default series order is common.DEFAULT_SERIES (7 hues, the middle stop of each the reference tool ramp). Charts with more
than 7 series use the darker stop of each hue next, then the lighter stop, then the darkest and the second-dark stop,
so no two series of one chart share a colour (35 distinct colours; after that the list repeats)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C            # noqa: E402

_HUES = ('lime', 'cyan', 'slate', 'orange', 'coral', 'mint', 'grey')


def _build():
    out = list(C.DEFAULT_SERIES)
    for stop in (3, 0, 4, 2):
        for h in _HUES:
            c = C.RAMPS[h][stop]
            if c not in out:
                out.append(c)
    return out


PALETTE = _build()


def color(k):
    """colour of the k-th series (0-based) of a new-data chart."""
    return PALETTE[k % len(PALETTE)]
