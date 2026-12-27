// SPDX-License-Identifier: GPL-2.0-only
/* PID 1 in the private test initramfs. No hardware or Android paths. */
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/mount.h>
#include <sys/reboot.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <unistd.h>

#define CLASS "/sys/class/zte_power_supply"
#define BATT CLASS "/zte_battery"
#define USB CLASS "/zte_usb"
#define VERSION "/sys/module/zte_power_supply/version"

#define CHECK(cond) do {						\
	if (!(cond)) {							\
		printf("ZTE-PSY: FAIL line %d: %s\n", __LINE__, #cond);	\
		return -1;						\
	}								\
} while (0)

static int load_module(const char *path)
{
	int fd = open(path, O_RDONLY | O_CLOEXEC);
	int ret;

	if (fd < 0)
		return -1;
	ret = syscall(SYS_finit_module, fd, "", 0);
	if (ret)
		perror(path);
	close(fd);
	return ret;
}

static int has_mode(const char *path, mode_t mode)
{
	struct stat st;

	return !stat(path, &st) && (st.st_mode & 0777) == mode;
}

static int absent(const char *path)
{
	struct stat st;

	return lstat(path, &st) < 0 && errno == ENOENT;
}

static int contains_line(const char *path, const char *expected)
{
	char buf[256];
	FILE *file = fopen(path, "r");
	int result = 0;

	if (!file)
		return 0;
	while (fgets(buf, sizeof(buf), file))
		if (!strcmp(buf, expected)) {
			result = 1;
			break;
		}
	fclose(file);
	return result;
}

/* Return negative errno only for errors from the sysfs store callback. */
static int store(const char *path, const char *value)
{
	int fd = open(path, O_WRONLY | O_CLOEXEC);
	ssize_t ret;

	if (fd < 0)
		return -EIO;
	ret = write(fd, value, strlen(value));
	if (ret < 0)
		ret = -errno;
	close(fd);
	return ret;
}

static int cycle(void)
{
	CHECK(!load_module("/zte_power_supply.ko"));
	CHECK(contains_line(VERSION, "coding-br-power-supply-1\n"));
	CHECK(!load_module("/zte_power_supply_test.ko"));

	CHECK(has_mode(BATT "/charging_enabled", 0644));
	CHECK(has_mode(BATT "/battery_charging_enabled", 0644));
	CHECK(has_mode(USB "/usb_suspend", 0644));
	CHECK(has_mode(USB "/usb_present", 0444));
	CHECK(absent(BATT "/charge_enabled") && absent(BATT "/usb_present"));
	CHECK(absent(USB "/charging_enabled") && absent(USB "/usb_otg"));
	CHECK(contains_line(BATT "/charging_enabled", "1\n"));
	CHECK(contains_line(BATT "/battery_charging_enabled", "0\n"));
	CHECK(contains_line(USB "/usb_present", "1\n"));
	CHECK(contains_line(USB "/usb_suspend", "0\n"));
	CHECK(store(BATT "/charging_enabled", "invalid\n") == -EINVAL);
	CHECK(store(BATT "/charging_enabled", "2\n") == -EINVAL);
	CHECK(contains_line(BATT "/charging_enabled", "1\n"));
	CHECK(store(BATT "/charging_enabled", "0\n") == 2);
	CHECK(store(BATT "/battery_charging_enabled", "1\n") == 2);
	CHECK(contains_line(BATT "/charging_enabled", "0\n"));
	CHECK(contains_line(BATT "/battery_charging_enabled", "1\n"));
	CHECK(store(USB "/usb_suspend", "1\n") == -EINVAL);
	CHECK(contains_line(USB "/usb_suspend", "0\n"));
	CHECK(contains_line(BATT "/uevent", "POWER_SUPPLY_NAME=zte_battery\n"));
	CHECK(contains_line(BATT "/uevent", "POWER_SUPPLY_CHARGING_ENABLED=0\n"));
	CHECK(contains_line(BATT "/uevent", "POWER_SUPPLY_BATTERY_CHARGING_ENABLED=1\n"));
	CHECK(contains_line(USB "/uevent", "POWER_SUPPLY_NAME=zte_usb\n"));
	CHECK(contains_line(USB "/uevent", "POWER_SUPPLY_USB_SUSPEND=0\n"));
	CHECK(contains_line(USB "/uevent", "POWER_SUPPLY_USB_PRESENT=1\n"));

	CHECK(!syscall(SYS_delete_module, "zte_power_supply_test", O_NONBLOCK));
	CHECK(absent(BATT) && absent(USB));
	CHECK(!syscall(SYS_delete_module, "zte_power_supply", O_NONBLOCK));
	CHECK(absent(CLASS) && absent(VERSION));
	return 0;
}

int main(void)
{
	int i;

	if (getpid() != 1)
		return 1;
	setvbuf(stdout, NULL, _IONBF, 0);
	puts("ZTE-PSY: START");
	if (mount("sysfs", "/sys", "sysfs", 0, NULL)) {
		perror("ZTE-PSY: FAIL sysfs");
		goto done;
	}
	for (i = 1; i <= 10; i++) {
		if (cycle())
			goto done;
		printf("ZTE-PSY: cycle %d sysfs, uevent, removal OK\n", i);
	}
	puts("ZTE-PSY: PASS");
done:
	reboot(RB_POWER_OFF);
	for (;;)
		pause();
}
