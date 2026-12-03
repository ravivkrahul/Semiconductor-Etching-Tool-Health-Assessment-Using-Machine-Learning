"""Run the whole pipeline in order: conversion -> screening -> features -> training -> testing
-> HI examples -> all figures.   Usage:  python run_all.py   (from any folder)"""
import os, subprocess, sys, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
steps = sorted(glob.glob(os.path.join(ROOT, 'scripts', '0*.py'))) + sorted(glob.glob(os.path.join(ROOT, 'figures', 'fig*.py')))
for s in steps:
    print(f'\n=== {os.path.relpath(s, ROOT)}', flush=True)
    subprocess.run([sys.executable, s], check=True)
print('\nDone. See results/ and figures/png/.')
