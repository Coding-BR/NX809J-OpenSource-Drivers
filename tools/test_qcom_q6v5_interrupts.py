#!/usr/bin/env python3
"""Run selected reconstructed IRQ paths with mocked kernel services."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = Path(os.environ.get("Q6V5_SOURCE", root / "drivers/qcom-q6v5-oneplus-trial/qcom_q6v5.c")).read_text()
start = source.index("static int ss_atomic_panic_intval")
end = source.index("#define Q6V5_LOAD_STATE_MSG_LEN", start)
helpers = source[start:end]
irqs = []
for name in ("q6v5_wdog_interrupt", "q6v5_fatal_interrupt"):
    start = source.index("static irqreturn_t " + name)
    end = source.index("\nstatic ", start + 1)
    irqs.append(source[start:end])
with tempfile.TemporaryDirectory() as temp:
    d = Path(temp)
    (d / "extracted.h").write_text(helpers + "\n".join(irqs))
    test = root / "drivers/qcom-q6v5-oneplus-trial/tests/irq_test.c"
    subprocess.run([os.environ.get("CC", "cc"), "-Wall", "-Wextra", "-Werror",
                    "-Wno-unused-parameter", "-I" + str(d), str(test),
                    "-o", str(d / "test")], check=True)
    subprocess.run([str(d / "test")], check=True)
