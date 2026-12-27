#include <assert.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stddef.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
struct swr_master {
    u8 gr_sid;
    int (*read)(struct swr_master *, u8, u16, void *, u32);
    int (*write)(struct swr_master *, u8, u16, const void *);
    int (*bulk_write)(struct swr_master *, u8, void *, const void *, size_t);
};
struct swr_device { struct swr_master *master; u8 group_id; };
static int calls;
static int read_stub(struct swr_master *m, u8 n, u16 r, void *b, u32 len) {
    (void)m; (void)r; (void)b; (void)len; calls++; return n;
}
static int write_stub(struct swr_master *m, u8 n, u16 r, const void *b) {
    (void)m; (void)r; (void)b; calls++; return n;
}
static int bulk_stub(struct swr_master *m, u8 n, void *r, const void *b, size_t len) {
    (void)m; (void)r; (void)b; (void)len; calls++; return n;
}
#include "functions.inc"
int main(void) {
    struct swr_master master = { .read=read_stub, .write=write_stub, .bulk_write=bulk_stub };
    struct swr_device dev = {0};
    assert(swr_read(&dev, 2, 0, NULL, 1) == -EINVAL);
    assert(swr_write(&dev, 2, 0, NULL) == -EINVAL);
    assert(swr_bulk_write(NULL, 2, NULL, NULL, 0) == -EINVAL);
    dev.master = &master;
    assert(swr_read(&dev, 2, 0, NULL, 1) == 2 && calls == 1);
    dev.group_id = 4;
    assert(swr_write(&dev, 2, 0, NULL) == 4 && master.gr_sid == 2 && calls == 2);
    assert(swr_write(&dev, 3, 0, NULL) == 0 && calls == 2);
    master.bulk_write = NULL;
    assert(swr_bulk_write(&dev, 2, NULL, NULL, 0) == -EOPNOTSUPP);
    master.bulk_write = bulk_stub;
    assert(swr_bulk_write(&dev, 2, NULL, NULL, 0) == 4 && calls == 3);
    puts("PASS: 8 simulated SoundWire dispatch checks");
    return 0;
}
