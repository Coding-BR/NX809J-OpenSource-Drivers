"""Exercise the reconstructed callback with host-side stubs, without a device."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("cc"), "host C compiler unavailable")
class SynxEnableCallbackTest(unittest.TestCase):
    def test_cleanup_paths(self):
        source = (ROOT / "drivers/synx-driver/msm/synx/synx.c").read_text()
        start = source.index("void synx_fence_enable_handler(")
        end = source.index("\nbool synx_fence_enable_signaling(", start)
        harness = r"""
#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>
#include <assert.h>
typedef uint32_t u32;
typedef uint64_t u64;
struct work_struct { int unused; };
struct dma_fence { int unused; };
struct synx_fence_enable_data { struct dma_fence *fence; struct work_struct cb_dispatch; };
struct synx_coredata { int obj_lock; };
struct synx_map_entry { struct synx_coredata *synx_obj; };
static struct dma_fence fence;
static struct synx_fence_enable_data cb;
static struct synx_coredata obj;
static struct synx_map_entry entry = { &obj };
static int scenario, freed, released, locked, unlocked, signaled;
#define container_of(p, type, member) ((type *)((char *)(p) - offsetof(type, member)))
#define dprintk(...) ((void)0)
#define IS_ERR_OR_NULL(p) (!(p))
#define SYNX_DBG 0
#define SYNX_ERR 1
#define SYNX_HANDLE_INDEX_MASK 0xffff
#define SYNX_CORE_APSS 0
#define SYNX_STATE_ACTIVE 1
static u32 synx_util_get_fence_entry(uint64_t f, int wait) { return scenario == 0 ? 0 : 1; }
static int synx_util_is_global_handle(u32 h) { return scenario != 1; }
static struct synx_map_entry *synx_util_get_map_entry(u32 h) { return scenario == 2 ? NULL : &entry; }
static int dma_fence_is_array(struct dma_fence *f) { return scenario == 3; }
static int synx_is_valid_idx(u32 idx) { return scenario != 4; }
static void synx_util_release_map_entry(struct synx_map_entry *e) { assert(e == &entry); released++; }
static void mutex_lock(int *m) { assert(m == &obj.obj_lock); locked++; }
static void mutex_unlock(int *m) { assert(m == &obj.obj_lock); unlocked++; }
static u32 synx_global_test_status_set_parent_child_wait(u32 i, int core) { return scenario == 5 ? 1 : 2; }
static void synx_native_signal_fence(struct synx_coredata *o, u32 status) { assert(o == &obj); signaled++; }
static void kfree(void *p) { assert(p == &cb); freed++; }
"""
        harness += source[start:end]
        harness += r"""
int main(void) {
    for (scenario = 0; scenario <= 6; scenario++) {
        freed = released = locked = unlocked = signaled = 0;
        cb.fence = &fence;
        synx_fence_enable_handler(&cb.cb_dispatch);
        assert(freed == 1);
        assert(released == (scenario >= 3));
        assert(locked == (scenario >= 5));
        assert(unlocked == locked);
        assert(signaled == (scenario == 6));
    }
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            executable = str(Path(tmp) / "callback-test")
            subprocess.run(["cc", "-std=c11", "-x", "c", "-", "-o", executable],
                           input=harness, text=True, check=True)
            subprocess.run([executable], check=True)
