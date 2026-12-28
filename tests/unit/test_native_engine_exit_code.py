# SPDX-License-Identifier: MIT
"""The documented ``exit_code: "0"`` check works on the native engine."""

import struct

import pytest

from eosim.core.platform import BootConfig, Platform, RuntimeConfig
from eosim.engine.backend import EoSimEngine
from eosim.tests.runner import run_checks

MOV_R0_1, UDF, BRANCH_TO_SELF, UNDECODED = 0xE3A00001, 0xE7FFDEFE, 0xEAFFFFFE, 0xE0800001


def run(tmp_path, *words):
    (tmp_path / "fw.bin").write_bytes(struct.pack(f"<{len(words)}I", *words))
    plat = Platform(
        name="board",
        arch="arm",
        engine="eosim",
        source_dir=str(tmp_path),
        runtime=RuntimeConfig(memory_mb=1),
        boot=BootConfig(firmware="fw.bin" if words else None),
    )
    return EoSimEngine.run(plat, timeout=10)


def test_clean_halt_passes_the_exit_code_check(tmp_path):
    res = run(tmp_path, MOV_R0_1, UDF)
    assert (res.success, res.exit_code) == (True, 0)
    (check,) = run_checks(res, [{"type": "exit_code", "value": "0"}])
    assert check.passed, check.message


@pytest.mark.parametrize("words", [(), (BRANCH_TO_SELF,), (UNDECODED,)])
def test_a_run_that_did_not_halt_itself_has_no_exit_code(tmp_path, words):
    res = run(tmp_path, *words)
    assert (res.success, res.exit_code) == (False, -1)
