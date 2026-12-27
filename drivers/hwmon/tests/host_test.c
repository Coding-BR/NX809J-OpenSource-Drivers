#include <assert.h>
#include <stdio.h>
enum hwmon_sensor_types { hwmon_in, hwmon_temp, hwmon_fan, hwmon_intrusion };
#include "functions.inc"
int main(void)
{
    assert(hwmon_attr_base(hwmon_in) == 0);
    assert(hwmon_attr_base(hwmon_intrusion) == 0);
    assert(hwmon_attr_base(hwmon_temp) == 1);
    assert(hwmon_attr_base(hwmon_fan) == 1);
    puts("PASS: 4 simulated hwmon attribute base checks");
}
