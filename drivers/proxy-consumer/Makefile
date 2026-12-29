obj-m += proxy-consumer.o
proxy-consumer-y := drivers/regulator/proxy-consumer.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/regulator -I$(src)/drivers/regulator -Wno-error=visibility -DCONFIG_REGULATOR_PROXY_CONSUMER=1
