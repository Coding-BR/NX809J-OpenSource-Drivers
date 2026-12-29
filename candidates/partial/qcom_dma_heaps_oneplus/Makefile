obj-m += qcom_dma_heaps.o
qcom_dma_heaps-y := drivers/dma-buf/heaps/qcom_dma_heap.o drivers/dma-buf/heaps/qcom_dt_parser.o drivers/dma-buf/heaps/qcom_sg_ops.o drivers/dma-buf/heaps/qcom_system_heap.o drivers/dma-buf/heaps/qcom_dynamic_page_pool.o drivers/dma-buf/heaps/qcom_secure_system_heap.o drivers/dma-buf/heaps/qcom_dma_heap_secure_utils.o drivers/dma-buf/heaps/qcom_cma_heap.o drivers/dma-buf/heaps/qcom_carveout_heap.o
ccflags-y += -I$(src)/include -I$(srctree) -I$(src)/drivers/dma-buf/heaps -I$(srctree)/drivers/dma-buf/heaps -Wno-error=visibility -Wno-error=shift-count-overflow -DCONFIG_QCOM_DMABUF_HEAPS=1 -DCONFIG_QCOM_DMABUF_HEAPS_SYSTEM=1 -DCONFIG_QCOM_DMABUF_HEAPS_SYSTEM_SECURE=1 -DCONFIG_QCOM_DMABUF_HEAPS_CMA=1 -DCONFIG_QCOM_DMABUF_HEAPS_CARVEOUT=1
ccflags-y += -DCONFIG_QCOM_LAZY_MAPPING=1
ccflags-y += -DCONFIG_QCOM_SECURE_BUFFER=1 -DCONFIG_QCOM_DMABUF_HEAPS_PAGE_POOL_REFILL=1
