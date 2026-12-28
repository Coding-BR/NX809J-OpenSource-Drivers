obj-m += smmu_proxy_dlkm.o
smmu_proxy_dlkm-y := smmu-proxy/qti-smmu-proxy-common.o smmu-proxy/qti-smmu-proxy-pvm.o
ccflags-y += -I$(src) -I$(src)/include -I$(src)/include/linux -I$(src)/smmu-proxy
ccflags-y += -I$(src)/include/uapi/linux
