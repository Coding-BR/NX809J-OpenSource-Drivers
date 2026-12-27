#include <stddef.h>
#include <errno.h>
#include <assert.h>
#include <stdio.h>
#define MAX_UIO_MAPS 5
struct uio_mem { size_t size; };
struct uio_info { struct uio_mem mem[MAX_UIO_MAPS]; };
struct vm_area_struct { unsigned long vm_pgoff; };
#include "functions.inc"
int main(void) {
    struct uio_info i = {0}; struct vm_area_struct v = {0};
    assert(uio_get_mem_index(&i,&v) == -EINVAL);
    i.mem[0].size = 4096; assert(uio_get_mem_index(&i,&v) == 0);
    v.vm_pgoff = 4; i.mem[4].size = 1; assert(uio_get_mem_index(&i,&v) == 4);
    v.vm_pgoff = 5; assert(uio_get_mem_index(&i,&v) == -EINVAL);
    puts("PASS: 4 simulated UIO mapping index checks");
}
