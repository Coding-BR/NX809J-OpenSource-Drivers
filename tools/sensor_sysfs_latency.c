/* Read-only sysfs latency sampler. Build with the Android NDK for AArch64. */
#include <errno.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <unistd.h>

#define COUNT 60
static const char *paths[] = {
    "/sys/class/sensors_sensitivity/gyro/gyro_x",
    "/sys/class/nx809j_sensor_probe/nx809j_probe_gyro/gyro_x"
};

static int64_t now_ns(void)
{
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t) != 0) return -1;
    return (int64_t)t.tv_sec * 1000000000 + t.tv_nsec;
}

static int sample(const char *path, int64_t *elapsed)
{
    char buf[32];
    int64_t start = now_ns();
    int fd = open(path, O_RDONLY | O_CLOEXEC);
    if (fd < 0) return -1;
    ssize_t n = read(fd, buf, sizeof(buf));
    int closed = close(fd);
    int64_t end = now_ns();
    if (n <= 0 || closed || start < 0 || end < start) return -1;
    *elapsed = end - start;
    return 0;
}

static int compare(const void *a, const void *b)
{
    int64_t x = *(const int64_t *)a, y = *(const int64_t *)b;
    return (x > y) - (x < y);
}

int main(void)
{
    int64_t values[2][COUNT];
    int errors[2] = {0, 0};
    for (int i = 0; i < COUNT; i++) {
        /* Alternate order to reduce systematic scheduling bias. */
        for (int j = 0; j < 2; j++) {
            int k = (i + j) % 2;
            if (sample(paths[k], &values[k][i])) errors[k]++;
        }
    }
    printf("{\"samples_per_path\":%d,\"unit\":\"ns\",\"operation\":\"open_read_close\",\"paths\":[", COUNT);
    for (int k = 0; k < 2; k++) {
        if (errors[k]) {
            printf("%s{\"path\":\"%s\",\"errors\":%d}", k ? "," : "", paths[k], errors[k]);
            continue;
        }
        qsort(values[k], COUNT, sizeof(values[k][0]), compare);
        printf("%s{\"path\":\"%s\",\"errors\":0,\"median\":%lld,\"p95\":%lld,\"max\":%lld}",
               k ? "," : "", paths[k], (long long)values[k][COUNT/2],
               (long long)values[k][(COUNT*95+99)/100-1], (long long)values[k][COUNT-1]);
    }
    puts("]}");
    return errors[0] || errors[1];
}
