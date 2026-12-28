#!/usr/bin/env python3
"""Exercise selected Gunyah candidate logic with host data."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
name = sys.argv[1]
source = (root / "drivers" / name / (name + ".c")).read_text()


def extract(pattern):
    match = re.search(pattern, source, re.M | re.S)
    if not match:
        raise ValueError(pattern)
    return match.group()


if name == "dmesg_dumper":
    functions = [extract(r"^static (?:u64|void) " + n + r"\(.*?^\}")
                 for n in ("get_pvm_svm_offset", "get_time_prefix")]
    prefix = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint64_t u64;
#define REC_TIME_NUM 8
#define TIME_PREFIX_LEN 14
#define NSEC_PER_SEC 1000000000UL
#define NSEC_PER_USEC 1000UL
#define USEC_PER_SEC 1000000UL
#define do_div(n,b) ({ u64 rem_ = (n) % (b); (n) /= (b); rem_; })
struct record_time { u64 ns, pvm_svm_ofs; };
"""
    suffix = r"""
int main(void) {
 struct record_time t[8]; char buf[15];
 for (int i=0; i<8; ++i) { t[i].ns=(i+1)*1000000000ULL; t[i].pvm_svm_ofs=i*1000000000ULL; }
 assert(get_pvm_svm_offset(t, 1000000000ULL) == 0);
 assert(get_pvm_svm_offset(t, 3500000000ULL) == 2000000000ULL);
 assert(get_pvm_svm_offset(t, 9000000000ULL) == 7000000000ULL);
 get_time_prefix(t, 0, 0, buf); assert(!strcmp(buf, "[Invalid Time]"));
 get_time_prefix(t, 3, 123456, buf); assert(!strcmp(buf, "[    5.123456]"));
 puts("PASS: 5 simulated dmesg time checks"); return 0;
}
"""
elif name == "gh_panic_notifier":
    functions = [extract(r"^const static struct \{.*?^\};"),
                 extract(r"^static inline struct recovery_vm \*get_recovery_vm_from_name\(.*?^\}")]
    prefix = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
enum gh_vm_names { GH_TRUSTED_VM, GH_OEM_VM };
#define ARRAY_SIZE(a) (sizeof(a)/sizeof((a)[0]))
"""
    # Place the source's name table before the test's recovery storage.
    table = functions.pop(0)
    prefix += table + "\nstruct recovery_vm { int value; };\nstatic struct recovery_vm recovery_vms[2];\n"
    suffix = r"""
int main(void) {
 assert(get_recovery_vm_from_name("trustedvm_recovery") == &recovery_vms[0]);
 assert(get_recovery_vm_from_name("oemvm_recovery") == &recovery_vms[1]);
 assert(get_recovery_vm_from_name("unknown") == NULL);
 puts("PASS: 3 simulated Gunyah recovery name checks"); return 0;
}
"""
else:
    raise ValueError(name)

with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text("\n".join([prefix, *functions, suffix]))
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-Wno-sign-compare",
                    "-fsanitize=undefined", "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
