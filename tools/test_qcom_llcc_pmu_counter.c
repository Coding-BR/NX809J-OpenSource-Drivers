// SPDX-License-Identifier: GPL-2.0-only
/* Short, CPU-local LLCC read-event check using the standard perf interface. */
#define _GNU_SOURCE
#include <errno.h>
#include <inttypes.h>
#include <linux/perf_event.h>
#include <sched.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/syscall.h>
#include <unistd.h>

int main(int argc, char **argv)
{
    struct perf_event_attr attr = {0};
    cpu_set_t cpus;
    struct { uint64_t count, enabled, running; } sample = {0};
    unsigned long type;
    volatile uint64_t *memory;
    uint64_t sum = 0;
    int cpu, fd;
    size_t i, pass;
    const size_t words = 4 * 1024 * 1024 / sizeof(uint64_t);

    if (argc != 3) {
        fprintf(stderr, "usage: %s pmu-type cpu\n", argv[0]);
        return 2;
    }
    type = strtoul(argv[1], NULL, 10);
    cpu = atoi(argv[2]);
    if (!type || cpu < 0 || cpu >= CPU_SETSIZE)
        return 2;
    CPU_ZERO(&cpus);
    CPU_SET(cpu, &cpus);
    if (sched_setaffinity(0, sizeof(cpus), &cpus)) {
        perror("sched_setaffinity");
        return 1;
    }
    memory = malloc(words * sizeof(*memory));
    if (!memory) {
        perror("malloc");
        return 1;
    }
    for (i = 0; i < words; i++)
        memory[i] = i;
    attr.size = sizeof(attr);
    attr.type = type;
    attr.config = 0x1000; /* QCOM_LLCC_PMU_RD_EV in the pinned header */
    attr.disabled = 1;
    attr.read_format = PERF_FORMAT_TOTAL_TIME_ENABLED | PERF_FORMAT_TOTAL_TIME_RUNNING;
    fd = syscall(__NR_perf_event_open, &attr, -1, cpu, -1, 0);
    if (fd < 0) {
        perror("perf_event_open");
        free((void *)memory);
        return 1;
    }
    if (ioctl(fd, PERF_EVENT_IOC_RESET, 0) ||
        ioctl(fd, PERF_EVENT_IOC_ENABLE, 0)) {
        perror("enable");
        close(fd);
        free((void *)memory);
        return 1;
    }
    for (pass = 0; pass < 8; pass++)
        for (i = 0; i < words; i += 8)
            sum += memory[i];
    if (read(fd, &sample, sizeof(sample)) != sizeof(sample) ||
        ioctl(fd, PERF_EVENT_IOC_DISABLE, 0)) {
        perror("disable/read");
        close(fd);
        free((void *)memory);
        return 1;
    }
    close(fd);
    free((void *)memory);
    printf("{\"pmu_type\":%lu,\"cpu\":%d,\"config\":4096,\"count\":%" PRIu64
           ",\"time_enabled\":%" PRIu64 ",\"time_running\":%" PRIu64
           ",\"workload_checksum\":%" PRIu64 "}\n", type, cpu, sample.count, sample.enabled, sample.running, sum);
    return 0;
}
