#!/usr/bin/env python3
"""Exercise only the reconstructed marker helpers with host-side structures."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = Path(os.environ.get("Q6V5_SOURCE", root / "drivers/qcom-q6v5-oneplus-trial/qcom_q6v5.c")).read_text()
start = source.index("static int ss_atomic_panic_intval")
end = source.index("#define Q6V5_LOAD_STATE_MSG_LEN", start)
prefix = """
#include <assert.h>
#include <string.h>
typedef unsigned char u8;
#define noinline __attribute__((noinline))
#define EXPORT_SYMBOL(x)
struct rproc { const char *name; };
struct qcom_q6v5 { struct rproc *rproc; };
"""
tests = r"""
int main(void)
{
	struct rproc r = {0};
	struct qcom_q6v5 q = {&r};
	const char *names[] = {"remoteproc-mss", "remoteproc-adsp", "remoteproc-slpi",
		"remoteproc-cdsp", "remoteproc-spss", "remoteproc-soccp", "other"};
	const char expected[] = {'M', 'A', 'S', 'C', 'E', 'O', 'U'};
	unsigned int i;
	assert(get_ss_panic_buf_byte() == '9');
	assert(get_ss_symbol_from_rproc_name(0) == '9');
	assert(get_ss_symbol_from_rproc_name(&(struct qcom_q6v5){0}) == '9');
	assert(get_ss_symbol_from_rproc_name(&q) == '9');
	for (i = 0; i < sizeof(expected); i++) {
		r.name = names[i];
		assert(get_ss_symbol_from_rproc_name(&q) == expected[i]);
	}
	set_ss_panic_buf_byte((u8)0x14d);
	assert(get_ss_panic_buf_byte() == 'M');
	set_ss_panic_buf_byte((u8)-1);
	assert(get_ss_panic_buf_byte() == 255);
	return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    folder = Path(temp)
    (folder / "test.c").write_text(prefix + source[start:end] + tests)
    subprocess.run([os.environ.get("CC", "cc"), "-Wall", "-Wextra", "-Werror",
                    str(folder / "test.c"), "-o", str(folder / "test")], check=True)
    subprocess.run([str(folder / "test")], check=True)
print("PASS: 13 simulated Q6V5 marker checks")
