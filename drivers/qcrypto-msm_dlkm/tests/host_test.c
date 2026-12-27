#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "functions.inc"
int main(void) {
    unsigned char input[16], output[16];
    uint32_t words[4];
    for (unsigned i=0;i<sizeof(input);i++) input[i]=(unsigned char)(i*7);
    for (unsigned n=0;n<=sizeof(input);n++) {
        memset(words,0,sizeof(words)); memset(output,0xa5,sizeof(output));
        _byte_stream_to_words(words,input,n);
        _words_to_byte_stream(words,output,n);
        assert(!memcmp(input,output,n));
        if (n<sizeof(output)) assert(output[n]==0xa5);
    }
    puts("PASS: 17 simulated QCrypto byte conversion checks");
    return 0;
}
