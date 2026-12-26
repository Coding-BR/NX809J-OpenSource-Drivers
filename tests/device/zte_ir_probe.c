/* SPDX-License-Identifier: GPL-2.0-only */
/* Explicit, single-shot IR test. No device is opened in --check mode. */
#include <errno.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <unistd.h>

#define ZTE_IR_SET_CARRIER _IOW('i', 0x31, int)
#define MAX_PULSES 40000U
#define MAX_WORDS 40000U

int main(int argc, char **argv)
{
	uint32_t *pulses;
	uint64_t words = 0;
	unsigned long value;
	char *end;
	FILE *input;
	size_t count, i;
	int carrier, fd, send;
	ssize_t written;

	if (argc == 2 && !strcmp(argv[1], "--inspect")) {
		int result, saved_errno;
		fd = open("/dev/zte_ir", O_RDONLY | O_CLOEXEC);
		if (fd < 0) {
			perror("open /dev/zte_ir");
			return 1;
		}
		errno = 0;
		result = ioctl(fd, 0, 0);
		saved_errno = errno;
		close(fd);
		if (result != -1 || saved_errno != ENOTTY) {
			fprintf(stderr, "Unexpected unsupported ioctl result %d errno %d\n",
			        result, saved_errno);
			return 1;
		}
		puts("PASS open, unsupported ioctl (ENOTTY), close; no transmission");
		return 0;
	}
	if (argc != 4 || (strcmp(argv[1], "--check") && strcmp(argv[1], "--send"))) {
		fprintf(stderr, "Usage: %s --inspect | --check|--send pulses-u32le.bin carrier-hz\n", argv[0]);
		return 2;
	}
	send = !strcmp(argv[1], "--send");
	errno = 0;
	value = strtoul(argv[3], &end, 10);
	if (errno || *end || !*argv[3] || value < 1 || value > 312500) {
		fprintf(stderr, "Carrier must be between 1 and 312500 Hz\n");
		return 2;
	}
	carrier = (int)value;
	input = fopen(argv[2], "rb");
	if (!input) {
		perror("open pulse file");
		return 1;
	}
	pulses = malloc((MAX_PULSES + 1) * sizeof(*pulses));
	if (!pulses) {
		perror("allocate pulses");
		fclose(input);
		return 1;
	}
	count = fread(pulses, 1, (MAX_PULSES + 1) * sizeof(*pulses), input);
	if (ferror(input) || !count || count % sizeof(*pulses) ||
	    count > MAX_PULSES * sizeof(*pulses)) {
		fprintf(stderr, "Invalid pulse file size or read error\n");
		fclose(input);
		free(pulses);
		return 2;
	}
	fclose(input);
	/* Decode little endian explicitly, then send native u32 on ARM64. */
	for (i = 0; i < count / sizeof(*pulses); i++) {
		unsigned char *p = (unsigned char *)&pulses[i];
		uint32_t pulse = (uint32_t)p[0] | (uint32_t)p[1] << 8 |
				 (uint32_t)p[2] << 16 | (uint32_t)p[3] << 24;
		pulses[i] = pulse;
		words += ((uint64_t)pulse * carrier + 500000) / 1000000;
		if (words >= MAX_WORDS) {
			fprintf(stderr, "Pulse sequence exceeds driver buffer\n");
			free(pulses);
			return 2;
		}
	}
	printf("Pulses=%zu carrier=%d Hz encoded_words=%llu\n",
	       count / sizeof(*pulses), carrier, (unsigned long long)words);
	if (!send) {
		puts("Check only; no device accessed");
		free(pulses);
		return 0;
	}
	/* The driver has no carrier getter. Setting it changes shared state. */
	fd = open("/dev/zte_ir", O_WRONLY | O_CLOEXEC);
	if (fd < 0) {
		perror("open /dev/zte_ir");
		free(pulses);
		return 1;
	}
	if (ioctl(fd, ZTE_IR_SET_CARRIER, &carrier) < 0) {
		perror("set carrier");
		close(fd);
		free(pulses);
		return 1;
	}
	written = write(fd, pulses, count);
	if (written < 0)
		perror("write pulses");
	else if ((size_t)written != count)
		fprintf(stderr, "Short write; transmission not retried\n");
	close(fd);
	free(pulses);
	if (written < 0 || (size_t)written != count)
		return 1;
	puts("Single write completed; waveform requires independent measurement");
	return 0;
}
