#!/usr/bin/env python3
"""Check the candidate's virtual terminal ID conversion on the host."""
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/hvc-gunyah/hvc_gunyah.c").read_text()
header = (root / "drivers/hvc-gunyah/include/linux/gunyah/gh_common.h").read_text()
enum = header[header.index("enum gh_vm_names {"):].split("};", 1)[0] + "};\n"
helpers = source[source.index("static inline int gh_vm_name_to_vtermno("):
                 source.index("ssize_t gh_hvc_get_chars(")]
cookie = next(line for line in source.splitlines() if line.startswith("#define HVC_GH_VTERM_COOKIE"))
test = r"""
#include <stdio.h>
int main(void)
{
    int checks = 0;
    for (int vm = 0; vm < GH_VM_MAX; ++vm) {
        int id = gh_vm_name_to_vtermno((enum gh_vm_names)vm);
        if (id != HVC_GH_VTERM_COOKIE + vm) return 1;
        if (vtermno_to_gh_vm_name(id) != vm) return 1;
        checks += 2;
    }
    if (vtermno_to_gh_vm_name(HVC_GH_VTERM_COOKIE - 1) != -1) return 1;
    if (vtermno_to_gh_vm_name(HVC_GH_VTERM_COOKIE + GH_VM_MAX) != GH_VM_MAX) return 1;
    printf("PASS: %d simulated Gunyah console ID checks\n", checks + 2);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp)
    (p / "test.c").write_text(enum + cookie + "\n" + helpers + test)
    subprocess.run([os.environ.get("CC", "cc"), "-Wall", "-Werror",
                    str(p / "test.c"), "-o", str(p / "test")], check=True)
    subprocess.run([str(p / "test")], check=True)
