# SPDX-License-Identifier: GPL-2.0-only
obj-m += qcom_ipc_logging.o
qcom_ipc_logging-y := kernel/trace/ipc_logging.o kernel/trace/ipc_logging_debug.o
ccflags-y += -I$(src)/include -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_MINIDUMP=1
ccflags-y += -DCONFIG_IPC_LOG_MINIDUMP_BUFFERS=16
