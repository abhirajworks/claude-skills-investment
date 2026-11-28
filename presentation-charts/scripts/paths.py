"""Where decks and renders go. Set PRESENTATION_CHARTS_OUT to choose a folder; default: a folder in the temp dir."""
import os, tempfile
PROTO = os.environ.get('PRESENTATION_CHARTS_OUT') or os.path.join(tempfile.gettempdir(), 'presentation-charts')
os.makedirs(PROTO, exist_ok=True)
