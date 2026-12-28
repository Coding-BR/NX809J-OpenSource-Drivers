#!/usr/bin/env python3
"""Exercise the extracted TZ ring-log delimiter search on the host."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/tz_log_dlkm/tz_log.c").read_text()
start = source.index("static int _find_end_label(")
opening = source.index("{", start)
depth = 0
for end in range(opening, len(source)):
    depth += (source[end] == "{") - (source[end] == "}")
    if not depth:
        break
else:
    raise ValueError("Unterminated function")
function = source[start:end+1]
tests = r"""
#include <stdint.h>
#include <errno.h>
#include <string.h>
#include <assert.h>
#include <stdio.h>
static void check_cases(void) {
 const uint8_t a[] = "abc\r\ndef";
 const uint8_t b[] = {'\n','x','x','\r'};
 const uint8_t c[] = "no delimiter";
 assert(_find_end_label(a, 0, 8, 8, 8) == 5);
 assert(_find_end_label(a, 3, 8, 5, 8) == 2);
 assert(_find_end_label(a, 0, 8, 4, 8) == -EINVAL);
 assert(_find_end_label(a, 0, 3, 8, 8) == -EINVAL);
 assert(_find_end_label(a, 1, 1, 8, 8) == -EINVAL);
 assert(_find_end_label(b, 3, 2, 4, 4) == 2);
 assert(_find_end_label(b, 3, 0, 4, 4) == -EINVAL);
 assert(_find_end_label(c, 0, 12, 12, 13) == -EINVAL);
}
int main(void) {
 check_cases();
 puts("PASS: 8 simulated TZ log delimiter checks");
 return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    (path / "test.c").write_text("#include <stdint.h>\n#include <errno.h>\n#include <string.h>\n" + function + "\n" + tests)
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(path / "test.c"), "-o", str(path / "test")], check=True)
    subprocess.run([str(path / "test")], check=True)
