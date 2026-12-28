#include <linux/module.h>
#include <linux/export-internal.h>
#include <linux/compiler.h>

MODULE_INFO(name, KBUILD_MODNAME);

__visible struct module __this_module
__section(".gnu.linkonce.this_module") = {
	.name = KBUILD_MODNAME,
	.init = init_module,
#ifdef CONFIG_MODULE_UNLOAD
	.exit = cleanup_module,
#endif
	.arch = MODULE_ARCH_INIT,
};

KSYMTAB_FUNC(btfm_get_btfmcodec, "", "");
KSYMTAB_FUNC(btfmcodec_register_hw_ep, "", "");
KSYMTAB_FUNC(btfmcodec_unregister_hw_ep, "", "");

SYMBOL_CRC(btfm_get_btfmcodec, 0x4b8bc018, "");
SYMBOL_CRC(btfmcodec_register_hw_ep, 0x29b2706c, "");
SYMBOL_CRC(btfmcodec_unregister_hw_ep, 0xdc8ab455, "");

static const struct modversion_info ____versions[]
__used __section("__versions") = {
	{ 0xaa615763, "_raw_spin_lock_irqsave" },
	{ 0xf9414958, "__alloc_skb" },
	{ 0x7624f2c2, "skb_put" },
	{ 0x8a7493b2, "memcpy" },
	{ 0x9e3cda57, "skb_queue_tail" },
	{ 0xf7c60e8b, "__wake_up" },
	{ 0x582af1c8, "_raw_spin_unlock_irqrestore" },
	{ 0x16b5b21d, "_printk" },
	{ 0x995658e3, "mutex_lock" },
	{ 0x995658e3, "mutex_unlock" },
	{ 0xf88e9e04, "skb_dequeue" },
	{ 0x7624f2c2, "skb_pull" },
	{ 0x3334991b, "sk_skb_reason_drop" },
	{ 0x8ee1928d, "mem_alloc_profiling_key" },
	{ 0xd6ce5659, "kmalloc_caches" },
	{ 0x6cc46e45, "__kmalloc_cache_noprof" },
	{ 0x81d49dc6, "__mutex_init" },
	{ 0xa5dac1ce, "alloc_chrdev_region" },
	{ 0x934914c3, "class_create" },
	{ 0x031ca02e, "idr_alloc" },
	{ 0x2aa807c4, "device_initialize" },
	{ 0xc6764f2d, "cdev_init" },
	{ 0xd18d4c79, "dev_set_name" },
	{ 0x67805d93, "cdev_add" },
	{ 0x11d13a8c, "device_add" },
	{ 0x4aef3c59, "device_create_file" },
	{ 0xde463212, "__init_waitqueue_head" },
	{ 0xc531e61f, "alloc_workqueue" },
	{ 0x2aa807c4, "put_device" },
	{ 0xd5070956, "idr_remove" },
	{ 0x0eaa09a8, "class_destroy" },
	{ 0x0bc5fb0d, "unregister_chrdev_region" },
	{ 0x31359e90, "kfree" },
	{ 0x7d5c30f5, "device_remove_file" },
	{ 0x8af871ed, "skb_queue_purge_reason" },
	{ 0x8f4cd990, "queue_work_on" },
	{ 0x35480a5b, "cancel_work_sync" },
	{ 0x5c76e3f3, "__check_object_size" },
	{ 0x1f42c609, "__arch_copy_to_user" },
	{ 0x6668f05d, "init_wait_entry" },
	{ 0xa29be00c, "prepare_to_wait_event" },
	{ 0xd272d446, "schedule" },
	{ 0x3d03c2e0, "finish_wait" },
	{ 0xd272d446, "__stack_chk_fail" },
	{ 0x565f590b, "mutex_lock_interruptible" },
	{ 0xf81b4a87, "memdup_user" },
	{ 0x571c73d5, "system_wq" },
	{ 0xf5df0401, "strcmp" },
	{ 0xb8c8345a, "alt_cb_patch_nops" },
	{ 0x2373037a, "refcount_warn_saturate" },
	{ 0x43dff603, "kstrtoll" },
	{ 0xd6761c95, "strncmp" },
	{ 0x0bac81a1, "schedule_timeout" },
	{ 0xeb954a17, "qcom_register_ssr_notifier" },
	{ 0x27865ec7, "__kmalloc_noprof" },
	{ 0x61a945c4, "snd_soc_register_component" },
	{ 0x4ee10116, "snd_soc_unregister_component" },
	{ 0x802f8919, "__list_del_entry_valid_or_report" },
	{ 0x45d7a1b7, "snd_pcm_format_width" },
	{ 0x6fabd45b, "__list_add_valid_or_report" },
	{ 0x511ddc2d, "snd_soc_add_component_controls" },
	{ 0x31b67631, "__fortify_panic" },
	{ 0x35480a5b, "flush_work" },
	{ 0xe976b219, "module_layout" },
};

static const u32 ____version_ext_crcs[]
__used __section("__version_ext_crcs") = {
	0xaa615763,
	0xf9414958,
	0x7624f2c2,
	0x8a7493b2,
	0x9e3cda57,
	0xf7c60e8b,
	0x582af1c8,
	0x16b5b21d,
	0x995658e3,
	0x995658e3,
	0xf88e9e04,
	0x7624f2c2,
	0x3334991b,
	0x8ee1928d,
	0xd6ce5659,
	0x6cc46e45,
	0x81d49dc6,
	0xa5dac1ce,
	0x934914c3,
	0x031ca02e,
	0x2aa807c4,
	0xc6764f2d,
	0xd18d4c79,
	0x67805d93,
	0x11d13a8c,
	0x4aef3c59,
	0xde463212,
	0xc531e61f,
	0x2aa807c4,
	0xd5070956,
	0x0eaa09a8,
	0x0bc5fb0d,
	0x31359e90,
	0x7d5c30f5,
	0x8af871ed,
	0x8f4cd990,
	0x35480a5b,
	0x5c76e3f3,
	0x1f42c609,
	0x6668f05d,
	0xa29be00c,
	0xd272d446,
	0x3d03c2e0,
	0xd272d446,
	0x565f590b,
	0xf81b4a87,
	0x571c73d5,
	0xf5df0401,
	0xb8c8345a,
	0x2373037a,
	0x43dff603,
	0xd6761c95,
	0x0bac81a1,
	0xeb954a17,
	0x27865ec7,
	0x61a945c4,
	0x4ee10116,
	0x802f8919,
	0x45d7a1b7,
	0x6fabd45b,
	0x511ddc2d,
	0x31b67631,
	0x35480a5b,
	0xe976b219,
};
static const char ____version_ext_names[]
__used __section("__version_ext_names") =
	"_raw_spin_lock_irqsave\0"
	"__alloc_skb\0"
	"skb_put\0"
	"memcpy\0"
	"skb_queue_tail\0"
	"__wake_up\0"
	"_raw_spin_unlock_irqrestore\0"
	"_printk\0"
	"mutex_lock\0"
	"mutex_unlock\0"
	"skb_dequeue\0"
	"skb_pull\0"
	"sk_skb_reason_drop\0"
	"mem_alloc_profiling_key\0"
	"kmalloc_caches\0"
	"__kmalloc_cache_noprof\0"
	"__mutex_init\0"
	"alloc_chrdev_region\0"
	"class_create\0"
	"idr_alloc\0"
	"device_initialize\0"
	"cdev_init\0"
	"dev_set_name\0"
	"cdev_add\0"
	"device_add\0"
	"device_create_file\0"
	"__init_waitqueue_head\0"
	"alloc_workqueue\0"
	"put_device\0"
	"idr_remove\0"
	"class_destroy\0"
	"unregister_chrdev_region\0"
	"kfree\0"
	"device_remove_file\0"
	"skb_queue_purge_reason\0"
	"queue_work_on\0"
	"cancel_work_sync\0"
	"__check_object_size\0"
	"__arch_copy_to_user\0"
	"init_wait_entry\0"
	"prepare_to_wait_event\0"
	"schedule\0"
	"finish_wait\0"
	"__stack_chk_fail\0"
	"mutex_lock_interruptible\0"
	"memdup_user\0"
	"system_wq\0"
	"strcmp\0"
	"alt_cb_patch_nops\0"
	"refcount_warn_saturate\0"
	"kstrtoll\0"
	"strncmp\0"
	"schedule_timeout\0"
	"qcom_register_ssr_notifier\0"
	"__kmalloc_noprof\0"
	"snd_soc_register_component\0"
	"snd_soc_unregister_component\0"
	"__list_del_entry_valid_or_report\0"
	"snd_pcm_format_width\0"
	"__list_add_valid_or_report\0"
	"snd_soc_add_component_controls\0"
	"__fortify_panic\0"
	"flush_work\0"
	"module_layout\0"
;

MODULE_INFO(depends, "rproc_qcom_common");

