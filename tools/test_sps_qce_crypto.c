// SPDX-License-Identifier: GPL-2.0-only
// Nonpersistent QCE crypto test. Run on the phone only during an authorized trial.
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <unistd.h>

struct file;
#include "linux/qcedev.h"

/* FIPS 197, Appendix C, AES-128 and AES-256 example blocks. */
static const unsigned char plain[16] = {
    0x00,0x11,0x22,0x33,0x44,0x55,0x66,0x77,0x88,0x99,0xaa,0xbb,0xcc,0xdd,0xee,0xff
};
static const unsigned char keys[32] = {
    0x00,0x01,0x02,0x03,0x04,0x05,0x06,0x07,0x08,0x09,0x0a,0x0b,0x0c,0x0d,0x0e,0x0f,
    0x10,0x11,0x12,0x13,0x14,0x15,0x16,0x17,0x18,0x19,0x1a,0x1b,0x1c,0x1d,0x1e,0x1f
};
static const unsigned char cipher128[16] = {
    0x69,0xc4,0xe0,0xd8,0x6a,0x7b,0x04,0x30,0xd8,0xcd,0xb7,0x80,0x70,0xb4,0xc5,0x5a
};
static const unsigned char cipher256[16] = {
    0x8e,0xa2,0xb7,0xca,0x51,0x67,0x45,0xbf,0xea,0xfc,0x49,0x90,0x4b,0x49,0x60,0x89
};

#ifdef QCE_TEST_MOCK
/* Validate request construction and error handling without opening a device. */
static int cipher_ioctl(int fd, unsigned long command, struct qcedev_cipher_op_req *req)
{
    const unsigned char *expected, *input;
    size_t i;
    (void)fd;
    if (getenv("QCE_MOCK_FAIL")) { errno = EIO; return -1; }
    if (req->use_pmem || req->entries != 1 || req->alg != QCEDEV_ALG_AES ||
        req->mode != QCEDEV_AES_MODE_ECB || req->ivlen || req->byteoffset ||
        (req->encklen != 16 && req->encklen != 32) ||
        memcmp(req->enckey, keys, req->encklen) ||
        req->vbuf.src[0].len != req->data_len || req->vbuf.dst[0].len != req->data_len ||
        req->data_len % 16) { errno = EINVAL; return -1; }
    if (command == QCEDEV_IOCTL_ENC_REQ && req->op == QCEDEV_OPER_ENC) {
        input = plain;
        expected = req->encklen == 16 ? cipher128 : cipher256;
    } else if (command == QCEDEV_IOCTL_DEC_REQ && req->op == QCEDEV_OPER_DEC) {
        input = req->encklen == 16 ? cipher128 : cipher256;
        expected = plain;
    } else { errno = EINVAL; return -1; }
    for (i = 0; i < req->data_len; i += 16) {
        if (memcmp(req->vbuf.src[0].vaddr + i, input, 16)) {
            errno = EINVAL; return -1;
        }
        memcpy(req->vbuf.dst[0].vaddr + i, expected, 16);
    }
    if (getenv("QCE_MOCK_CORRUPT")) req->vbuf.dst[0].vaddr[0] ^= 1;
    return 0;
}
#else
static int cipher_ioctl(int fd, unsigned long command, struct qcedev_cipher_op_req *req)
{
    return ioctl(fd, command, req);
}
#endif

static int operation(int fd, unsigned char *src, unsigned char *dst,
                     unsigned int size, unsigned int keylen, int encrypt)
{
    struct qcedev_cipher_op_req req;
    memset(&req, 0, sizeof(req));
    req.use_pmem = QCEDEV_NO_PMEM;
    req.entries = 1;
    req.data_len = size;
    req.vbuf.src[0].vaddr = src;
    req.vbuf.src[0].len = size;
    req.vbuf.dst[0].vaddr = dst;
    req.vbuf.dst[0].len = size;
    req.encklen = keylen;
    memcpy(req.enckey, keys, keylen);
    req.alg = QCEDEV_ALG_AES;
    req.mode = QCEDEV_AES_MODE_ECB;
    req.op = encrypt ? QCEDEV_OPER_ENC : QCEDEV_OPER_DEC;
    return cipher_ioctl(fd, encrypt ? QCEDEV_IOCTL_ENC_REQ : QCEDEV_IOCTL_DEC_REQ, &req);
}

int main(int argc, char **argv)
{
    unsigned char input[4096], encrypted[4096], decrypted[4096];
    const unsigned int sizes[] = {16, sizeof(input)}, keylens[] = {16, 32};
    unsigned int i, j, k, n, keylen;
    int fd = -1, rc = 1;
    if (argc != 2 || strcmp(argv[1], "--run-device")) {
        fprintf(stderr, "Usage: %s --run-device\n", argv[0]);
        return 2;
    }
#ifndef QCE_TEST_MOCK
    fd = open("/dev/qce", O_RDWR | O_CLOEXEC);
    if (fd < 0) { perror("open /dev/qce"); return 1; }
#endif
    for (i = 0; i < sizeof(sizes)/sizeof(sizes[0]); i++) {
        n = sizes[i];
        for (j = 0; j < sizeof(keylens)/sizeof(keylens[0]); j++) {
            const unsigned char *expected = j ? cipher256 : cipher128;
            keylen = keylens[j];
            for (k = 0; k < n; k += 16) memcpy(input + k, plain, 16);
            memset(encrypted, 0, n);
            memset(decrypted, 0, n);
            if (operation(fd, input, encrypted, n, keylen, 1)) { perror("QCE encrypt"); goto out; }
            for (k = 0; k < n; k += 16)
                if (memcmp(encrypted + k, expected, 16)) {
                    fprintf(stderr, "FAIL AES-%u encrypt size %u block %u\n", keylen*8, n, k/16);
                    goto out;
                }
            if (operation(fd, encrypted, decrypted, n, keylen, 0)) { perror("QCE decrypt"); goto out; }
            if (memcmp(input, decrypted, n)) {
                fprintf(stderr, "FAIL AES-%u decrypt size %u\n", keylen*8, n);
                goto out;
            }
            printf("PASS AES-%u ECB encrypt/decrypt %u bytes\n", keylen*8, n);
        }
    }
    rc = 0;
out:
#ifndef QCE_TEST_MOCK
    close(fd);
#endif
    return rc;
}
