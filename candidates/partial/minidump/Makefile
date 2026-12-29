obj-m += minidump.o
minidump-y := drivers/soc/qcom/msm_minidump.o drivers/soc/qcom/minidump_log.o drivers/soc/qcom/minidump_memory.o drivers/soc/qcom/minidump_smem.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/drivers/soc/qcom -I$(srctree) -I$(srctree)/drivers/soc/qcom -Wno-error=visibility
ccflags-y += -DCONFIG_QCOM_MINIDUMP=1 -DCONFIG_QCOM_MINIDUMP_SMEM=1 -DCONFIG_QCOM_MINIDUMP_PANIC_MEMORY_INFO=1 -DCONFIG_QCOM_MINIDUMP_PANIC_DUMP=1 -DCONFIG_MINIDUMP_MAX_ENTRIES=200
ccflags-y += -DCONFIG_QCOM_MINIDUMP_FTRACE=1 -DCONFIG_QCOM_MINIDUMP_PANIC_CPU_CONTEXT=1 -DCONFIG_QCOM_MINIDUMP_PANIC_CPUFREQ_INFO=1 -DCONFIG_QCOM_MINIDUMP_PANIC_KTASK_STACK=1 -DCONFIG_QCOM_MINIDUMP_PSTORE=1 -DCONFIG_MINIDUMP_ALL_TASK_INFO=1 -DCONFIG_SCHED_WALT=1 -DCONFIG_QCOM_DEBUG_SYMBOL=1
