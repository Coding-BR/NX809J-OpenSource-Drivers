/* SPDX-License-Identifier: GPL-2.0-only */
/* PID 1 in the isolated ARM64 test guest. */
#include <errno.h>
#include <fcntl.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <string.h>
#include <sys/mount.h>
#include <sys/reboot.h>
#include <sys/syscall.h>
#include <unistd.h>

static atomic_int stop_writer, writer_error;

static int load(const char *path)
{
	int fd = open(path, O_RDONLY | O_CLOEXEC), ret;
	if (fd < 0)
		return -1;
	ret = syscall(SYS_finit_module, fd, "", 0);
	if (ret)
		printf("ZLOG-QEMU: load %s: %s\n", path, strerror(errno));
	close(fd);
	return ret;
}

static int unload(const char *name)
{
	int ret = syscall(SYS_delete_module, name, O_NONBLOCK);
	if (ret)
		printf("ZLOG-QEMU: unload %s: %s\n", name, strerror(errno));
	return ret;
}

static int expect_load_error(const char *path, int expected)
{
	int fd = open(path, O_RDONLY | O_CLOEXEC), ret, error;

	if (fd < 0)
		return -1;
	ret = syscall(SYS_finit_module, fd, "", 0);
	error = errno;
	close(fd);
	if (!ret || error != expected) {
		printf("ZLOG-QEMU: expected %d, got %d/%d\n", expected, ret, error);
		return -1;
	}
	return 0;
}

static int fail_allocation(int index)
{
	FILE *file = fopen("/sys/module/zlog_test_support/parameters/fail_index", "w");
	int ret;

	if (!file) {
		perror("ZLOG-QEMU: open fail_index");
		return -1;
	}
	ret = fprintf(file, "%d", index) < 0 ? -1 : 0;
	if (fclose(file)) {
		perror("ZLOG-QEMU: close fail_index");
		ret = -1;
	}
	return ret;
}

static int enable(const char *value)
{
	int fd = open("/sys/module/zte_misc/parameters/zlog_enable_test", O_WRONLY);
	int ret;
	if (fd < 0)
		return -1;
	ret = write(fd, value, strlen(value)) == (ssize_t)strlen(value) ? 0 : -1;
	close(fd);
	return ret;
}

static int send_event(unsigned int module)
{
	unsigned int command[4] = { module, 0, 0, 0 };
	int fd = open("/dev/zlog_comm", O_WRONLY), ret;
	if (fd < 0)
		return -1;
	ret = write(fd, command, sizeof(command)) == sizeof(command) ? 0 : -1;
	close(fd);
	return ret;
}

static void *slow_writer(void *unused)
{
	if (send_event(0x7654))
		atomic_store(&writer_error, 1);
	return NULL;
}

static void *stress_writer(void *unused)
{
	while (!atomic_load(&stop_writer)) {
		if (send_event(1)) {
			atomic_store(&writer_error, 1);
			break;
		}
		usleep(10000);
	}
	return NULL;
}

static int wait_entered(void)
{
	int i;
	for (i = 0; i < 500; i++) {
		char c = 0;
		int fd = open("/sys/module/zlog_lifetime_test/parameters/entered", O_RDONLY);
		if (fd >= 0) {
			if (read(fd, &c, 1) != 1)
				c = 0;
			close(fd);
		}
		if (c == 'Y')
			return 0;
		usleep(1000);
	}
	return -1;
}

static int wait_report(void)
{
	int i;

	for (i = 0; i < 500; i++) {
		unsigned int count = 0;
		FILE *file = fopen("/sys/module/zlog_test_support/parameters/valid_writes", "r");
		if (file) {
			if (fscanf(file, "%u", &count) != 1)
				count = 0;
			fclose(file);
		}
		if (count)
			return 0;
		usleep(10000);
	}
	return -1;
}

static int check_version(const char *path)
{
	char value[80] = { 0 };
	FILE *file = fopen(path, "r");

	if (!file)
		return -1;
	if (!fgets(value, sizeof(value), file))
		value[0] = 0;
	fclose(file);
	return strncmp(value, "coding-br-zlog-protected-1", 26) ? -1 : 0;
}

int main(void)
{
	int i, failed = 0;
	pthread_t writer;
	setvbuf(stdout, NULL, _IONBF, 0);
	mount("proc", "/proc", "proc", 0, NULL);
	mount("sysfs", "/sys", "sysfs", 0, NULL);
	mount("devtmpfs", "/dev", "devtmpfs", 0, NULL);
	puts("ZLOG-QEMU: START");
	if (sysconf(_SC_NPROCESSORS_ONLN) < 4) {
		failed = 1;
		goto done;
	}
	puts("ZLOG-QEMU: SMP_4");
	if (load("/zlog_test_support.ko") || load("/zte_misc.ko") ||
	    load("/zlog_common.ko")) {
		failed = 1;
		goto done;
	}
	if (check_version("/sys/module/zlog_common/version")) {
		failed = 1;
		goto done;
	}
	for (i = 0; i < 5; i++) {
		if (fail_allocation(i) || expect_load_error("/zlog_test.ko", ENOMEM)) {
			failed = 1;
			goto done;
		}
	}
	if (fail_allocation(-1) || load("/zlog_node_collision.ko") ||
	    expect_load_error("/zlog_test.ko", EFAULT) ||
	    unload("zlog_node_collision") || load("/zlog_test.ko") ||
	    check_version("/sys/module/zlog_test/version") || load("/zlog_lifetime_test.ko")) {
		failed = 1;
		goto done;
	}
	puts("ZLOG-QEMU: FAULT_PATHS");
	/* The third client collides. The first two must be rolled back. */
	if (!enable("1")) {
		failed = 1;
		goto done;
	}
	if (pthread_create(&writer, NULL, slow_writer, NULL)) {
		failed = 1;
		goto done;
	}
	if (wait_entered() || unload("zlog_lifetime_test"))
		failed = 1;
	pthread_join(writer, NULL);
	if (atomic_load(&writer_error))
		failed = 1;
	if (enable("1") || wait_report() || enable("0")) {
		failed = 1;
		goto done;
	}
	puts("ZLOG-QEMU: REPORT_DELIVERED");
	if (pthread_create(&writer, NULL, stress_writer, NULL)) {
		failed = 1;
		goto done;
	}
	for (i = 0; i < 10 && !failed; i++) {
		if (enable("1") || enable("0") || enable("1") ||
		    unload("zlog_test") || load("/zlog_test.ko"))
			failed = 1;
	}
	atomic_store(&stop_writer, 1);
	pthread_join(writer, NULL);
	if (atomic_load(&writer_error) || unload("zlog_test") || unload("zte_misc"))
		failed = 1;
done:
	printf("ZLOG-QEMU: %s\n", failed ? "FAIL" : "PASS");
	sync();
	reboot(RB_POWER_OFF);
	for (;;)
		pause();
}
