/* SPDX-License-Identifier: GPL-2.0-only */
/* Minimal PID 1 for the isolated QEMU initramfs. */
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/mount.h>
#include <sys/reboot.h>
#include <sys/syscall.h>
#include <unistd.h>

static int load_module(const char *path)
{
	int fd = open(path, O_RDONLY | O_CLOEXEC);
	int ret;
	if (fd < 0) {
		printf("ZTE-QEMU: open %s: %s\n", path, strerror(errno));
		return -1;
	}
	ret = syscall(SYS_finit_module, fd, "", 0);
	if (ret)
		printf("ZTE-QEMU: load %s: %s\n", path, strerror(errno));
	close(fd);
	return ret;
}

static int unload_module(const char *name)
{
	int ret = syscall(SYS_delete_module, name, O_NONBLOCK);
	if (ret)
		printf("ZTE-QEMU: unload %s: %s\n", name, strerror(errno));
	return ret;
}

static int check_provider_version(void)
{
	char version[80];
	FILE *file = fopen("/sys/module/zte_misc/version", "r");
	if (!file)
		return -1;
	if (!fgets(version, sizeof(version), file)) {
		fclose(file);
		return -1;
	}
	fclose(file);
	version[strcspn(version, "\r\n")] = '\0';
	printf("ZTE-QEMU: VERSION %s\n", version);
	return strcmp(version, "coding-br-protected-1");
}

int main(void)
{
	int failed = 0, iteration;
	setvbuf(stdout, NULL, _IONBF, 0);
	mount("proc", "/proc", "proc", 0, NULL);
	mount("sysfs", "/sys", "sysfs", 0, NULL);
	puts("ZTE-QEMU: START");
	if (load_module("/zte_misc.ko")) {
		failed = 1;
		goto done;
	}
	if (check_provider_version())
		failed = 1;
	for (iteration = 0; iteration < 10; iteration++) {
		if (load_module("/zte_misc_lifecycle_test.ko")) {
			failed = 1;
			break;
		}
		if (unload_module("zte_misc_lifecycle_test")) {
			failed = 1;
			break;
		}
	}
	if (unload_module("zte_misc"))
		failed = 1;
done:
	printf("ZTE-QEMU: %s\n", failed ? "FAIL" : "PASS");
	sync();
	reboot(RB_POWER_OFF);
	for (;;)
		pause();
}
