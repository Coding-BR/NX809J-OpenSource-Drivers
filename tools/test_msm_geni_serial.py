#!/usr/bin/env python3
"""Check the original GENI UART transmit-empty callback with host stubs."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/msm-geni-serial/msm_geni_serial.c").read_text()
match = re.search(r"^static unsigned int msm_geni_serial_tx_empty\(struct uart_port \*uport\)\s*\{",
                  source, re.M)
if not match:
    raise ValueError("Missing callback")
depth = 0
for pos in range(match.end() - 1, len(source)):
    depth += (source[pos] == "{") - (source[pos] == "}")
    if depth == 0:
        function = source[match.start():pos + 1]
        break
else:
    raise ValueError("Unterminated callback")
preamble = r"""
#include <assert.h>
#include <stdio.h>
#include <stdbool.h>
struct uart_port { void *dev, *membase; };
struct msm_geni_serial_port { int xfer_mode, tx_dma; };
static struct msm_geni_serial_port fake_port;
static int console, active, fifo;
#define GET_DEV_PORT(p) (&fake_port)
#define GENI_SE_DMA 1
#define SE_GENI_TX_FIFO_STATUS 0
static bool uart_console(struct uart_port *p) { (void)p; return console; }
static bool pm_runtime_active(void *p) { (void)p; return active; }
static unsigned int geni_read_reg(void *p, int reg) { (void)p; (void)reg; return fifo; }
"""
tests = r"""
int main(void) {
    struct uart_port uart = {0};
    int checks = 0;
#define CHECK(x) do { assert(x); checks++; } while (0)
    active = 0; fifo = 1; CHECK(msm_geni_serial_tx_empty(&uart) == 1);
    active = 1; fake_port.xfer_mode = 0; fifo = 0; CHECK(msm_geni_serial_tx_empty(&uart) == 1);
    fifo = 3; CHECK(msm_geni_serial_tx_empty(&uart) == 0);
    fake_port.xfer_mode = GENI_SE_DMA; fake_port.tx_dma = 1; CHECK(msm_geni_serial_tx_empty(&uart) == 0);
    fake_port.tx_dma = 0; CHECK(msm_geni_serial_tx_empty(&uart) == 1);
    active = 0; console = 1; fake_port.tx_dma = 1; CHECK(msm_geni_serial_tx_empty(&uart) == 0);
    printf("PASS: %d simulated GENI UART transmit checks\n", checks);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + function + tests)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
