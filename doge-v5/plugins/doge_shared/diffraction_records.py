"""Session-local inputs and direct parent references for double-slit plots."""
from __future__ import annotations

import hashlib
import re
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from .visual_lab_more import diffraction


@dataclass(frozen=True)
class Plot:
    separation: float = 4.0
    width: float = 1.0
    wavelength: float = 0.5
    geometry_from: int | None = None
    wavelength_from: int | None = None

    def describe(self, number: int) -> str:
        line = f"D{number} · 缝距 {self.separation} · 缝宽 {self.width} · 波长 {self.wavelength}"
        if self.geometry_from is not None:
            line += f"（缝距和缝宽来自 D{self.geometry_from}，波长来自 D{self.wavelength_from}）"
        return line

    def command(self) -> str:
        return f"/lab diffraction {self.separation} {self.width} {self.wavelength}"


def _number(ref: str) -> int:
    if not re.fullmatch(r'[Dd][1-9][0-9]{0,17}', ref):
        raise ValueError('请使用图号，例如 /lab diffraction mix D1 D2')
    return int(ref[1:])


class DiffractionRecords:
    """Store parameters only. Each worker opens its own short-lived connection."""

    LIMIT = 20

    def __init__(self, root: Path):
        self.root = root

    def _connect(self):
        self.root.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(self.root / 'diffraction.sqlite3')
        db.execute('''CREATE TABLE IF NOT EXISTS plots (
            session TEXT NOT NULL, number INTEGER NOT NULL,
            separation REAL NOT NULL, width REAL NOT NULL, wavelength REAL NOT NULL,
            geometry_from INTEGER, wavelength_from INTEGER,
            PRIMARY KEY (session, number))''')
        return db

    def _recent(self, key: str) -> dict[int, Plot]:
        with closing(self._connect()) as db:
            rows = db.execute('''SELECT number, separation, width, wavelength,
                                 geometry_from, wavelength_from FROM plots
                                 WHERE session = ? ORDER BY number DESC LIMIT ?''',
                              (key, self.LIMIT))
            return {number: Plot(*values) for number, *values in rows}

    def _save(self, key: str, plot: Plot) -> int:
        # Allocate after rendering so failed plots never consume a number.
        with closing(self._connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            number = db.execute('SELECT COALESCE(MAX(number), 0) + 1 FROM plots WHERE session = ?',
                                (key,)).fetchone()[0]
            db.execute('INSERT INTO plots VALUES (?, ?, ?, ?, ?, ?, ?)', (
                key, number, plot.separation, plot.width, plot.wavelength,
                plot.geometry_from, plot.wavelength_from,
            ))
            db.execute('DELETE FROM plots WHERE session = ? AND number <= ?', (key, number - self.LIMIT))
            return number

    def run(self, session: str, args: list[str]) -> tuple[Path | None, str]:
        if not session:
            raise ValueError('衍射图需要有效的会话标识。')
        key = hashlib.sha256(session.encode()).hexdigest()
        action = args[0].lower() if args else ''
        if action == 'list':
            if len(args) != 1:
                raise ValueError('用法：/lab diffraction list')
            recent = self._recent(key)
            if not recent:
                return None, '本会话还没有衍射图，试试 /lab diffraction 4 1 0.5'
            return None, '\n'.join(plot.describe(n) for n, plot in recent.items())
        if action == 'mix':
            if len(args) != 3:
                raise ValueError('用法：/lab diffraction mix <几何图号> <波长图号>')
            g, w = map(_number, args[1:])
            recent = self._recent(key)
            for ref in (g, w):
                if ref not in recent:
                    raise ValueError(f'本会话找不到 D{ref}，用 /lab diffraction list 查看可用图号。')
            plot = Plot(recent[g].separation, recent[g].width, recent[w].wavelength, g, w)
        else:
            if len(args) > 3:
                raise ValueError('用法：/lab diffraction [slit_sep] [slit_width] [wavelength]')
            try:
                plot = Plot(*map(float, args))
            except ValueError as exc:
                raise ValueError('请给出数值参数，或用 /lab diffraction mix D1 D2 组合已有图。') from exc
        params = plot.separation, plot.width, plot.wavelength
        path, caption = diffraction(self.root, *params)
        try:
            number = self._save(key, plot)
        except Exception:
            path.unlink(missing_ok=True)
            raise
        return path, f'{plot.describe(number)}\n{caption}\n复现：{plot.command()}'
