"""Shared paths, colours and matplotlib style for all figure scripts."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'src'))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from config import FIGS, MODEL, FEATS, TEST, CSV  # noqa: F401

INK, MUTED, GRID = '#23262A', '#6B7280', '#ecebe6'
GREEN, RED, ORANGE, BLUE = '#1baf7a', '#E21833', '#f59e0b', '#2a78d6'
ETCH = {1: '#2a78d6', 2: '#9b51e0', 3: '#e07b00'}
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 12, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.color': GRID, 'axes.edgecolor': '#c3c2b7', 'xtick.color': MUTED,
                     'ytick.color': MUTED, 'axes.titlecolor': INK})


def save(fig, name):
    path = os.path.join(FIGS, name)
    fig.savefig(path, dpi=170, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('saved', path)
