# SPDX-License-Identifier: GPL-2.0-only
"""Exercise the provisional callback with mocked services on the host."""
import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

HEADERS = {
    "build_bug.h": "#include <stddef.h>\n#define static_assert _Static_assert\n",
    "errno.h": "#define EINVAL 22\n",
    "types.h": "#include <stdint.h>\n#include <stdbool.h>\ntypedef uint8_t u8;\ntypedef uint32_t u32;\n",
    "power_supply.h": """
struct power_supply { void *data; };
enum power_supply_property { PROBE_PROPERTY = 0 };
union power_supply_propval { int intval; };
""",
}

HARNESS = r"""
#include <assert.h>
#include <string.h>
#include "drivers/qti_battery_charger_probe/zte_battery_set_prop.c"

static struct zte_battery_probe_view view;
static struct power_supply supply = { &view };
static struct zte_battery_probe_request captured;
static int writes, icls, last_id, last_value;

void *zte_power_supply_get_drvdata(struct power_supply *psy) { return psy->data; }
int battery_chg_write(struct zte_battery_probe_view *v, void *data, int len, u32 wait)
{
    assert(v == &view && len == 24 && wait == 1000);
    memcpy(&captured, data, sizeof(captured));
    writes++;
    return 123;
}
int usb_psy_set_icl(struct zte_battery_probe_view *v, u32 id, int value)
{
    assert(v == &view);
    last_id = id;
    last_value = value;
    icls++;
    return 456;
}
int main(void)
{
    union power_supply_propval value;
    view.opcode = 77;
    value.intval = 1;
    assert(zte_battery_psy_set_prop(&supply, 4, &value) == 123);
    assert(view.charge_control_enabled && writes == 1 && icls == 0);
    assert(captured.owner == 0x800a && captured.type == 1);
    assert(captured.opcode == 77 && captured.battery_id == 0);
    assert(captured.property == 31 && captured.value == UINT32_MAX);
    value.intval = 0;
    assert(zte_battery_psy_set_prop(&supply, 4, &value) == 123);
    assert(!view.charge_control_enabled && captured.value == 0 && writes == 2);
    value.intval = 1;
    assert(zte_battery_psy_set_prop(&supply, 3, &value) == 456);
    assert(view.charging_enabled && last_id == 5 && last_value == -1);
    value.intval = 2;
    assert(zte_battery_psy_set_prop(&supply, 3, &value) == 456);
    assert(!view.charging_enabled && last_id == 5 && last_value == 49000);
    assert(zte_battery_psy_set_prop(&supply, 99, &value) == -EINVAL);
    assert(writes == 2 && icls == 2);
    return 0;
}
"""


class BatterySetPropProbeTest(unittest.TestCase):
    @unittest.skipUnless(shutil.which("cc"), "host C compiler unavailable")
    def test_callback_with_mock_services(self):
        with tempfile.TemporaryDirectory() as temp:
            path = pathlib.Path(temp)
            linux = path / "linux"
            linux.mkdir()
            for name, text in HEADERS.items():
                (linux / name).write_text(text)
            harness = path / "test.c"
            harness.write_text(HARNESS)
            binary = path / "test"
            subprocess.run(["cc", "-std=c11", "-I", str(path), "-I", str(ROOT),
                            str(harness), "-o", str(binary)], check=True)
            subprocess.run([str(binary)], check=True)


if __name__ == "__main__":
    unittest.main()
