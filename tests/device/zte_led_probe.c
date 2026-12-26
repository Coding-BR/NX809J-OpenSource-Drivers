/* SPDX-License-Identifier: GPL-2.0-only */
/* Read-only by default. --apply temporarily changes the LED brightness. */
#include <errno.h>
#include <fcntl.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

#ifndef EXPECTED_BUILD_ID
#define EXPECTED_BUILD_ID ""
#endif
#ifdef PROBE_TEST_ROOT
static const char *root(void) { return getenv("PROBE_TEST_ROOT"); }
#else
static const char *root(void) { return ""; }
#endif

static volatile sig_atomic_t interrupted;
static void on_signal(int sig) { interrupted = sig; }

static int path_for(char *out, size_t size, const char *path)
{
	const char *base = root();
	int n;
	if (!base) return -1;
	n = snprintf(out, size, "%s%s", base, path);
	return n < 0 || (size_t)n >= size ? -1 : 0;
}

static int read_attr(const char *path, void *buf, size_t size)
{
	char full[4096];
	int fd;
	ssize_t n;
	if (path_for(full, sizeof(full), path)) return -1;
	fd = open(full, O_RDONLY | O_CLOEXEC);
	if (fd < 0) return -1;
	n = read(fd, buf, size);
	close(fd);
	return n < 0 ? -1 : (int)n;
}

static int number(const char *text, unsigned long *value)
{
	char *end;
	errno = 0;
	*value = strtoul(text, &end, 10);
	if (errno || end == text || *text == '-') return -1;
	while (*end == ' ' || *end == '\n' || *end == '\r' || *end == '\t') end++;
	return *end ? -1 : 0;
}

static int read_number(const char *path, unsigned long *value)
{
	char buf[64];
	int n = read_attr(path, buf, sizeof(buf) - 1);
	if (n <= 0) return -1;
	buf[n] = 0;
	return number(buf, value);
}

static int write_brightness(unsigned long value)
{
	char path[4096], buf[32];
	int fd, n;
	ssize_t written;
	if (path_for(path, sizeof(path), "/sys/class/leds/aw22xxx_led/brightness")) return -1;
	n = snprintf(buf, sizeof(buf), "%lu\n", value);
	fd = open(path, O_WRONLY | O_CLOEXEC | O_TRUNC);
	if (fd < 0) return -1;
	written = write(fd, buf, n);
	if (close(fd) || written != n) return -1;
	return 0;
}

static int candidate_identity(char *hex, size_t capacity)
{
	unsigned char note[128];
	uint32_t namesz, descsz, type;
	size_t start, i;
	char path[4096], link[4096];
	ssize_t length;
	int n = read_attr("/sys/module/zte_led/notes/.note.gnu.build-id", note, sizeof(note));
	if (n < 16) return -1;
	memcpy(&namesz, note, 4); memcpy(&descsz, note + 4, 4); memcpy(&type, note + 8, 4);
	if (namesz != 4 || type != 3 || memcmp(note + 12, "GNU", 4) ||
	    !descsz || descsz > (unsigned)(n - 16) || capacity < 2 * descsz + 1) return -1;
	start = 16;
	for (i = 0; i < descsz; i++) snprintf(hex + 2 * i, capacity - 2 * i, "%02x", note[start+i]);
	if (path_for(path, sizeof(path), "/sys/bus/i2c/devices/5-006a/driver")) return -1;
	length = readlink(path, link, sizeof(link) - 1);
	if (length < 0) return -1;
	link[length] = 0;
	if (length < 12 || strcmp(link + length - 12, "/aw22xxx_led")) return -1;
	return 0;
}

int main(int argc, char **argv)
{
	char trigger[512], build_id[129];
	unsigned long original, maximum, requested = 0, observed;
	struct sigaction action = {0};
	struct timespec delay = { .tv_sec = 0, .tv_nsec = 500000000 };
	int n, result = 0, apply;
	if (argc == 2 && !strcmp(argv[1], "--check")) apply = 0;
	else if (argc == 3 && !strcmp(argv[1], "--apply") &&
		 !number(argv[2], &requested) && requested >= 1 && requested <= 16) apply = 1;
	else {
		fprintf(stderr, "Usage: %s --check | --apply brightness(1..16)\n", argv[0]);
		return 2;
	}
	if (candidate_identity(build_id, sizeof(build_id)) ||
	    read_number("/sys/class/leds/aw22xxx_led/brightness", &original) ||
	    read_number("/sys/class/leds/aw22xxx_led/max_brightness", &maximum)) {
		fprintf(stderr, "Cannot read LED identity or brightness\n"); return 1;
	}
	n = read_attr("/sys/class/leds/aw22xxx_led/trigger", trigger, sizeof(trigger) - 1);
	if (n <= 0) { fprintf(stderr, "Cannot read LED trigger\n"); return 1; }
	trigger[n] = 0;
	printf("build_id=%s brightness=%lu max=%lu trigger_none=%s\n",
	       build_id, original, maximum, strstr(trigger, "[none]") ? "yes" : "no");
	if (!apply) { puts("Read-only check; no LED write"); return 0; }
	if (!*EXPECTED_BUILD_ID || strcmp(build_id, EXPECTED_BUILD_ID) ||
	    !strstr(trigger, "[none]") || original > maximum ||
	    requested > maximum || requested == original) {
		fprintf(stderr, "Refusing write: identity, trigger or brightness check failed\n");
		return 1;
	}
	action.sa_handler = on_signal;
	sigemptyset(&action.sa_mask);
	if (sigaction(SIGINT, &action, NULL) || sigaction(SIGTERM, &action, NULL)) return 1;
	/* Always attempt restoration after opening the write path, even on error. */
	if (write_brightness(requested)) {
		perror("set brightness"); result = 1;
	} else {
		if (read_number("/sys/class/leds/aw22xxx_led/brightness", &observed) ||
		    observed != requested) { fprintf(stderr, "Brightness readback failed\n"); result = 1; }
		while (!interrupted && nanosleep(&delay, &delay) && errno == EINTR) {}
	}
	if (write_brightness(original) ||
	    read_number("/sys/class/leds/aw22xxx_led/brightness", &observed) || observed != original) {
		fprintf(stderr, "RESTORE FAILED; inspect LED state\n"); return 1;
	}
	puts("Original brightness restored; physical light requires observation");
	return interrupted ? 1 : result;
}
