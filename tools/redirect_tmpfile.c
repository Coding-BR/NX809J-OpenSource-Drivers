// SPDX-License-Identifier: GPL-2.0-only
/* Redirect libc temporary files for mkfs.erofs on quota-limited /tmp. */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static FILE *make_temp_file(void)
{
    const char *dir = getenv("NX809J_TMPDIR");
    char *name;
    size_t size;
    int fd;
    FILE *file;

    if (!dir || dir[0] != '/') {
        errno = EINVAL;
        return NULL;
    }
    size = strlen(dir) + sizeof("/nx809j-XXXXXX");
    name = malloc(size);
    if (!name)
        return NULL;
    snprintf(name, size, "%s/nx809j-XXXXXX", dir);
    fd = mkostemp(name, O_CLOEXEC);
    if (fd < 0) {
        free(name);
        return NULL;
    }
    unlink(name);
    free(name);
    file = fdopen(fd, "w+b");
    if (!file)
        close(fd);
    return file;
}

FILE *tmpfile(void) { return make_temp_file(); }
FILE *tmpfile64(void) { return make_temp_file(); }
