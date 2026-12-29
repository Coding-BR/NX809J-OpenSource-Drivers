obj-m += qti-regmap-debugfs.o
qti-regmap-debugfs-y := drivers/base/regmap/qti-regmap-debugfs.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/base/regmap -I$(src)/drivers/base/regmap -Wno-error=visibility -DCONFIG_REGMAP_QTI_DEBUGFS=1
ccflags-y += -DCONFIG_REGMAP_QTI_DEBUGFS_ALLOW_WRITE=1
