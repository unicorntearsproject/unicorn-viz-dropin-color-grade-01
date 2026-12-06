"""Error-path regressions for color-grade-01 (audit 2026-11-27 P3-12/13/15).

Pure Python with fake GL objects: no context is created.
"""
from __future__ import annotations

import importlib.util
import logging
import sys
from pathlib import Path

import numpy as np

_MOD = Path(__file__).resolve().parents[1] / 'color_grade_controller.py'
_spec = importlib.util.spec_from_file_location('color_grade_controller_p3crfx', _MOD)
ctrl_mod = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = ctrl_mod
_spec.loader.exec_module(ctrl_mod)


class _Fake:
    def __init__(self, fail: bool = False) -> None:
        self.fail = fail
        self.released = False

    def release(self) -> None:
        if self.fail:
            raise RuntimeError('release failed')
        self.released = True


class _NoTextureCtx:
    def texture3d(self, *_args, **_kwargs):
        raise RuntimeError('texture3d failed')


def _bare(cfg: dict) -> object:
    c = object.__new__(ctrl_mod.ColorGradeController)
    c._cfg = cfg
    c._vj_api = None
    c._grades = list(ctrl_mod.BUILTIN_GRADES)
    c._lut_textures = {}
    c._rng = np.random.default_rng(1)
    return c


def _identity_cube(size: int = 2) -> str:
    lines = [f'LUT_3D_SIZE {size}']
    for b in range(size):
        for g in range(size):
            for r in range(size):
                lines.append(f'{r / (size - 1)} {g / (size - 1)} {b / (size - 1)}')
    return '\n'.join(lines)


def test_misspelled_default_grade_logs_a_warning(caplog) -> None:
    c = _bare({'default_grade': 'Teal and Orang'})
    with caplog.at_level(logging.WARNING):
        idx = c._resolve_initial_index()
    assert c._grades[idx].name != 'Neutral'
    assert any('Teal and Orang' in r.getMessage() for r in caplog.records)


def test_random_default_grade_does_not_warn(caplog) -> None:
    c = _bare({'default_grade': 'random'})
    with caplog.at_level(logging.WARNING):
        c._resolve_initial_index()
    assert not caplog.records


def test_lut_without_a_texture_is_left_out_of_the_cycle(tmp_path) -> None:
    (tmp_path / 'broken.cube').write_text(_identity_cube(), encoding='utf-8')
    c = _bare({'lut_dir': str(tmp_path)})
    c._ctx = _NoTextureCtx()
    c._load_luts()
    assert [g.name for g in c._grades] == [g.name for g in ctrl_mod.BUILTIN_GRADES]
    assert c._lut_textures == {}
    assert c.select_grade('broken') is False


def test_destroy_releases_every_object_when_one_release_raises() -> None:
    c = _bare({})
    c._vao = _Fake(fail=True)
    c._vbo = _Fake()
    c._prog = _Fake()
    c._dummy_lut = _Fake()
    luts = [_Fake(), _Fake(fail=True), _Fake()]
    c._lut_textures = dict(enumerate(luts))
    c.destroy()
    assert c._vbo.released and c._prog.released and c._dummy_lut.released
    assert luts[0].released and luts[2].released
    assert c._lut_textures == {}
