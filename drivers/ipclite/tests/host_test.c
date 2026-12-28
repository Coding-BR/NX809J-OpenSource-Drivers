#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
typedef uint32_t u32;
typedef uint32_t __le32;
#define le32_to_cpu(x) (x)
#define memcpy_fromio memcpy
#define min_t(t,a,b) ((t)(a)<(t)(b)?(t)(a):(t)(b))
#define WARN_ON_ONCE(x) (x)
#define IPCLITE_LOG(...) ((void)0)
#define FIFO_FULL_RESERVE 8
struct ipclite_fifo { uint32_t length; __le32 *tail, *head; void *fifo; };
#include "functions.inc"
static unsigned int checks;
#define CHECK(x) do { assert(x); checks++; } while (0)
int main(void) {
 uint32_t head=0, tail=0;
 unsigned char storage[16], output[16], input[16];
 struct ipclite_fifo f={16,&tail,&head,storage};
 for (head=0;head<16;head++) for (tail=0;tail<16;tail++) {
  size_t used=(head+16-tail)%16, free_space=16-used;
  CHECK(ipcmem_rx_avail(&f)==used);
  CHECK(ipcmem_tx_avail(&f)==(free_space>8?free_space-8:0));
 }
 for (unsigned int i=0;i<16;i++) input[i]=(unsigned char)(i+1);
 for (unsigned int start=0;start<16;start++) for (unsigned int n=0;n<=16;n++) {
  memset(storage,0,sizeof(storage)); memset(output,0,sizeof(output));
  CHECK(ipcmem_tx_write_one(&f,start,input,n)==(start+n)%16);
  tail=start; ipcmem_rx_peak(&f,output,n);
  CHECK(!memcmp(input,output,n));
 }
 tail=17; memset(output,0,sizeof(output)); ipcmem_rx_peak(&f,output,1);
 CHECK(output[0]==0);
 CHECK(ipcmem_tx_write_one(&f,17,input,1)==17);
 printf("PASS: %u simulated IPCLITE FIFO checks\n",checks);
 return 0;
}
