obj-m += redriver.o
redriver-y := drivers/usb/redriver/redriver.o
ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -I$(srctree)/drivers/usb/redriver -I$(src)/drivers/usb/redriver -Wno-error=visibility -DCONFIG_USB_REDRIVER=1
