// SPDX-License-Identifier: GPL-2.0-only
/*
 * Offline review of selected Qualcomm USB audio offload routines.
 * Based on upstream qc_audio_offload.c, Copyright (c) 2022-2025
 * Qualcomm Innovation Center, Inc., and NX809J stock analysis.
 * This diagnostic object does not register a driver.
 */
#include <linux/usb.h>
#include <linux/usb/xhci-sideband.h>
#include <linux/iommu.h>
#include <linux/platform_device.h>
#include <linux/pm_runtime.h>
#include <linux/qrtr.h>
#include <linux/kref.h>
#include <linux/wait.h>
#include <linux/soc/qcom/qmi.h>
#include <linux/module.h>
#include <linux/slab.h>
#include <linux/list.h>
#include <linux/scatterlist.h>
#include <sound/pcm.h>
#include <sound/pcm_params.h>
#include <sound/core.h>
#include <sound/initval.h>
#include "usbaudio.h"
#include "card.h"
#include "endpoint.h"
#include "pcm.h"
#include "power.h"
#include "usb_audio_qmi_v01.h"

#define MAX_BINTERVAL_ISOC_EP 16

struct iova_info {
	struct list_head list;
	unsigned long start_iova;
	size_t size;
	bool in_use;
};

/* Diagnostic layout inferred from the stock object. Integration is pending. */
struct uaudio_qmi_dev {
	struct device *dev;
	u32 sid;
	u32 intr_num;
	unsigned long reserved;
	struct iommu_domain *domain;
	struct list_head ring_list;
	size_t ring_remaining;
	unsigned long ring_next;
	struct list_head buffer_list;
	size_t buffer_remaining;
	unsigned long buffer_next;
	unsigned long card_slot;
	bool event_mapped;
};

struct intf_info {
	unsigned long data_ring;
	size_t data_size;
	unsigned long sync_ring;
	size_t sync_size;
	unsigned long buffer_iova;
	size_t buffer_size;
	dma_addr_t buffer_dma;
	unsigned int data_pipe;
	unsigned int sync_pipe;
	void *buffer_cpu;
	u8 intf_num;
	u8 card_num;
	u8 pcm_num;
	u8 direction;
	bool in_use;
};

static struct uaudio_qmi_dev *volatile uaudio_qdev __used;

/* Only the fields observed in the stock object are represented here. */
struct uaudio_dev {
	struct usb_device *udev;
	unsigned long reserved;
	unsigned int card_num;
	u8 padding[4];
	atomic_t in_use;
	struct kref kref;
	wait_queue_head_t disconnect_wq;
	struct xhci_sideband *sideband;
	int num_intf;
	int reserved2;
	struct intf_info *info;
	struct snd_usb_audio *chip;
};

static struct uaudio_dev uadev[SNDRV_CARDS] __used;

struct uaudio_qmi_svc {
	struct qmi_handle *handle;
	struct sockaddr_qrtr client;
	bool connected;
	void *log;
};

static struct uaudio_qmi_svc *volatile uaudio_svc __used;

/* Offsets let the offline harness populate the local kernel's structures. */
static const unsigned int review_layout[] __used = {
	offsetof(struct snd_usb_audio, card),
	offsetof(struct snd_usb_audio, intf),
	offsetof(struct snd_usb_audio, num_interfaces),
	offsetof(struct snd_usb_audio, shutdown),
	offsetof(struct usb_interface, dev),
	offsetof(struct snd_usb_substream, data_endpoint),
	offsetof(struct snd_usb_substream, sync_endpoint),
	offsetof(struct snd_usb_audio, pcm_list),
	offsetof(struct snd_usb_audio, pcm_devs),
	offsetof(struct snd_usb_stream, list),
	offsetof(struct snd_usb_stream, pcm_index),
	offsetof(struct snd_usb_stream, substream),
	sizeof(struct snd_usb_substream),
	offsetof(struct usb_device, ep_in),
	offsetof(struct usb_device, ep_out),
};

/* Values in QMI format order. Zero is also the fallback format. */
static noinline __used snd_pcm_format_t map_pcm_format(unsigned int format)
{
	static const snd_pcm_format_t formats[] = {
		SNDRV_PCM_FORMAT_U8, SNDRV_PCM_FORMAT_S16_LE,
		SNDRV_PCM_FORMAT_S16_BE, SNDRV_PCM_FORMAT_U16_LE,
		SNDRV_PCM_FORMAT_U16_BE, SNDRV_PCM_FORMAT_S24_LE,
		SNDRV_PCM_FORMAT_S24_BE, SNDRV_PCM_FORMAT_U24_LE,
		SNDRV_PCM_FORMAT_U24_BE, SNDRV_PCM_FORMAT_S24_3LE,
		SNDRV_PCM_FORMAT_S24_3BE, SNDRV_PCM_FORMAT_U24_3LE,
		SNDRV_PCM_FORMAT_U24_3BE, SNDRV_PCM_FORMAT_S32_LE,
		SNDRV_PCM_FORMAT_S32_BE, SNDRV_PCM_FORMAT_U32_LE,
		SNDRV_PCM_FORMAT_U32_BE,
	};

	if (format == 0 || format > ARRAY_SIZE(formats))
		return SNDRV_PCM_FORMAT_S8;
	return formats[format - 1];
}

static noinline __used int get_data_interval_from_si(struct snd_usb_substream *subs,
						    u32 service_interval)
{
	unsigned int unit, mult, interval;

	unit = subs->dev->speed >= USB_SPEED_HIGH ? 125 : 1000;
	if (service_interval % unit)
		return -EINVAL;
	mult = service_interval / unit;
	interval = ffs(mult);
	if (!interval || interval > MAX_BINTERVAL_ISOC_EP)
		return -EINVAL;
	if (mult >> interval)
		return -EINVAL;
	return interval - 1;
}

/* The list is owned and serialized by the caller. */
static noinline __used unsigned long
uaudio_get_iova(unsigned long *curr_iova, size_t *remaining,
		struct list_head *head, size_t size)
{
	struct iova_info *info, *first = NULL;
	struct list_head *pos;
	size_t needed = size;
	unsigned long iova;

	if (size % PAGE_SIZE || size > *remaining || !*remaining)
		return 0;

	list_for_each_entry(info, head, list) {
		if (!info->in_use && info->size == size) {
			info->in_use = true;
			*remaining -= size;
			return info->start_iova;
		}
		if (!info->in_use && needed >= info->size) {
			if (!first)
				first = info;
			needed -= info->size;
			if (needed)
				continue;
			iova = first->start_iova;
			for (pos = &first->list; pos != &info->list; pos = pos->next)
				list_entry(pos, struct iova_info, list)->in_use = true;
			info->in_use = true;
			*remaining -= size;
			return iova;
		}
		first = NULL;
		needed = size;
	}

	info = kzalloc(sizeof(*info), GFP_KERNEL);
	if (!info)
		return 0;
	iova = *curr_iova;
	info->start_iova = iova;
	info->size = size;
	info->in_use = true;
	*curr_iova += size;
	*remaining -= size;
	list_add_tail(&info->list, head);
	return iova;
}

static noinline __used void
uaudio_put_iova(unsigned long iova, size_t size, struct list_head *head,
		size_t *remaining)
{
	struct iova_info *info;
	size_t needed = size;
	bool found = false;

	list_for_each_entry(info, head, list) {
		if (info->start_iova == iova) {
			if (!info->in_use)
				return;
			found = true;
			info->in_use = false;
			if (info->size == size)
				goto done;
		}
		if (found && needed >= info->size) {
			info->in_use = false;
			needed -= info->size;
			if (!needed)
				goto done;
		}
	}
	if (!found)
		return;
done:
	*remaining += size;
}

static noinline __used void
uaudio_iommu_unmap(int type, unsigned long iova, size_t size, size_t mapped)
{
	struct uaudio_qmi_dev *qdev = uaudio_qdev;

	if (!iova || !size)
		return;
	if (type == 2)
		uaudio_put_iova(iova, size, &qdev->buffer_list,
				&qdev->buffer_remaining);
	else if (type == 1)
		uaudio_put_iova(iova, size, &qdev->ring_list,
				&qdev->ring_remaining);
	else {
		if (qdev->event_mapped != 1)
			return;
		qdev->event_mapped = false;
	}
	if (mapped)
		iommu_unmap(qdev->domain, iova, mapped);
}

static noinline __used unsigned long
uaudio_iommu_map(int type, bool coherent, phys_addr_t pa, size_t size,
		 struct sg_table *sgt)
{
	struct uaudio_qmi_dev *qdev = uaudio_qdev;
	unsigned long iova = 0, cursor;
	size_t total = 0, length;
	struct scatterlist *sg;
	int prot = IOMMU_READ | IOMMU_WRITE;
	int i;

	if (coherent)
		prot |= IOMMU_CACHE;
	if (type == 2)
		iova = uaudio_get_iova(&qdev->buffer_next, &qdev->buffer_remaining,
				       &qdev->buffer_list, size);
	else if (type == 1)
		iova = uaudio_get_iova(&qdev->ring_next, &qdev->ring_remaining,
				       &qdev->ring_list, size);
	else {
		iova = PAGE_SIZE;
		if (qdev->event_mapped)
			return iova;
	}
	if (!iova)
		return 0;
	if (!sgt) {
		iommu_map(qdev->domain, iova, pa, size, prot, GFP_KERNEL);
		return iova;
	}
	cursor = iova;
	for_each_sg(sgt->sgl, sg, sgt->nents, i) {
		length = PAGE_ALIGN(sg->offset + sg->length);
		if (iommu_map(qdev->domain, cursor, page_to_phys(sg_page(sg)),
			      length, prot, GFP_KERNEL))
			goto undo;
		cursor += length;
		total += length;
	}
	if (total == size)
		return iova;
undo:
	uaudio_iommu_unmap(2, iova, size, total);
	return 0;
}

static noinline __used void
uaudio_dev_intf_cleanup(struct usb_device *udev, struct intf_info *info)
{
	if (!info)
		return;
	uaudio_iommu_unmap(1, info->data_ring, info->data_size, info->data_size);
	info->data_ring = 0;
	info->data_size = 0;
	uaudio_iommu_unmap(1, info->sync_ring, info->sync_size, info->sync_size);
	info->sync_ring = 0;
	info->sync_size = 0;
	uaudio_iommu_unmap(2, info->buffer_iova, info->buffer_size,
			   info->buffer_size);
	info->buffer_iova = 0;
	usb_free_coherent(udev, info->buffer_size, info->buffer_cpu,
			  info->buffer_dma);
	info->buffer_cpu = NULL;
	info->in_use = false;
	info->buffer_size = 0;
	info->buffer_dma = 0;
}

static noinline __used void disable_audio_stream(struct snd_usb_substream *subs)
{
	struct snd_usb_audio *chip = subs->stream->chip;

	snd_usb_hw_free(subs);
	snd_usb_autosuspend(chip);
}

static __always_inline void review_hw_params_any(struct snd_pcm_hw_params *params)
{
	unsigned int k;

	memset(params, 0, sizeof(*params));
	for (k = SNDRV_PCM_HW_PARAM_FIRST_MASK; k <= SNDRV_PCM_HW_PARAM_LAST_MASK; k++) {
		snd_mask_any(hw_param_mask(params, k));
		params->cmask |= 1U << k;
		params->rmask |= 1U << k;
	}
	for (k = SNDRV_PCM_HW_PARAM_FIRST_INTERVAL; k <= SNDRV_PCM_HW_PARAM_LAST_INTERVAL; k++) {
		snd_interval_any(hw_param_interval(params, k));
		params->cmask |= 1U << k;
		params->rmask |= 1U << k;
	}
	params->info = ~0U;
}

static noinline __used int
enable_audio_stream(struct snd_usb_substream *subs, snd_pcm_format_t format,
		    unsigned int channels, unsigned int rate)
{
	struct snd_pcm_hw_params params;
	struct snd_usb_audio *chip = subs->stream->chip;
	struct snd_interval *i;
	struct snd_mask *mask;
	int ret;

	/* Stock traps on invalid mask indices. Reject them before indexing. */
	if ((unsigned int)format >= SNDRV_MASK_BITS)
		return -EINVAL;
	review_hw_params_any(&params);
	mask = hw_param_mask(&params, SNDRV_PCM_HW_PARAM_FORMAT);
	snd_mask_leave(mask, format);
	i = hw_param_interval(&params, SNDRV_PCM_HW_PARAM_CHANNELS);
	snd_interval_setinteger(i);
	i->min = channels;
	i->max = channels;
	i = hw_param_interval(&params, SNDRV_PCM_HW_PARAM_RATE);
	snd_interval_setinteger(i);
	i->min = rate;
	i->max = rate;

	if (!chip->intf[0])
		return -ENODEV;
	pm_runtime_barrier(&chip->intf[0]->dev);
	snd_usb_autoresume(chip);
	ret = snd_usb_hw_params(subs, &params);
	if (ret < 0)
		goto suspend;
	if (atomic_read(&chip->shutdown))
		return 0;
	ret = snd_usb_lock_shutdown(chip);
	if (ret < 0)
		goto free;
	if (subs->sync_endpoint) {
		ret = snd_usb_endpoint_prepare(chip, subs->sync_endpoint);
		if (ret < 0)
			goto unlock;
	}
	ret = snd_usb_endpoint_prepare(chip, subs->data_endpoint);
	if (ret < 0)
		goto unlock;
	snd_usb_unlock_shutdown(chip);
	return 0;
unlock:
	snd_usb_unlock_shutdown(chip);
free:
	snd_usb_hw_free(subs);
suspend:
	snd_usb_autosuspend(chip);
	return ret;
}

static noinline __used void uaudio_event_ring_cleanup_free(struct uaudio_dev *dev)
{
	struct uaudio_qmi_dev *qdev = uaudio_qdev;
	unsigned int card;

	if (dev->card_num >= BITS_PER_LONG)
		return;
	clear_bit(dev->card_num, &qdev->card_slot);
	if (qdev->card_slot)
		return;
	uaudio_iommu_unmap(0, PAGE_SIZE, PAGE_SIZE, PAGE_SIZE);
	card = dev->chip->card->number;
	if (card < ARRAY_SIZE(uadev))
		xhci_sideband_remove_interrupter(uadev[card].sideband);
}

static noinline __used void uaudio_dev_cleanup(struct uaudio_dev *dev)
{
	int i;

	if (!dev->udev)
		return;
	for (i = 0; i < dev->num_intf; i++)
		if (dev->info[i].in_use)
			uaudio_dev_intf_cleanup(dev->udev, &dev->info[i]);
	dev->num_intf = 0;
	kfree(dev->info);
	dev->info = NULL;
	uaudio_event_ring_cleanup_free(dev);
	dev->udev = NULL;
}

static noinline __used void uaudio_qmi_disconnect(void)
{
	int card, i;

	for (card = 0; card < ARRAY_SIZE(uadev); card++) {
		struct uaudio_dev *dev = &uadev[card];
		struct snd_usb_audio *chip;

		if (!atomic_read(&dev->in_use))
			continue;
		for (i = 0; dev->info && i < dev->num_intf; i++) {
			struct intf_info *info = &dev->info[i];
			struct uaudio_dev *target;
			struct snd_usb_stream *stream;
			struct snd_usb_substream *subs = NULL;

			if (!info->in_use || info->card_num >= ARRAY_SIZE(uadev) ||
			    info->direction > SNDRV_PCM_STREAM_CAPTURE)
				continue;
			target = &uadev[info->card_num];
			chip = target->chip;
			if (!chip || atomic_read(&chip->shutdown) ||
			    info->pcm_num >= chip->pcm_devs)
				continue;
			list_for_each_entry(stream, &chip->pcm_list, list) {
				if (stream->pcm_index == info->pcm_num) {
					subs = &stream->substream[info->direction];
					break;
				}
			}
			if (!subs || !dev->chip || atomic_read(&dev->chip->shutdown) ||
			    !target->udev)
				continue;
			if (info->data_pipe)
				xhci_sideband_remove_endpoint(target->sideband,
					usb_pipe_endpoint(target->udev, info->data_pipe));
			if (info->sync_pipe)
				xhci_sideband_remove_endpoint(target->sideband,
					usb_pipe_endpoint(target->udev, info->sync_pipe));
			disable_audio_stream(subs);
		}
		atomic_set(&dev->in_use, 0);
		uaudio_dev_cleanup(dev);
	}
}

static noinline __used void uaudio_qmi_bye_cb(struct qmi_handle *handle,
					      unsigned int node)
{
	struct uaudio_qmi_svc *svc = uaudio_svc;

	if (!svc || svc->handle != handle || !svc->connected || svc->client.sq_node != node)
		return;
	uaudio_qmi_disconnect();
	memset(&svc->client, 0, sizeof(svc->client));
	svc->connected = false;
}

static noinline __used void
uaudio_qmi_svc_disconnect_cb(struct qmi_handle *handle, unsigned int node,
			    unsigned int port)
{
	struct uaudio_qmi_svc *svc = uaudio_svc;

	if (!svc || svc->handle != handle || !svc->connected ||
	    svc->client.sq_node != node || svc->client.sq_port != port)
		return;
	uaudio_qmi_disconnect();
	memset(&svc->client, 0, sizeof(svc->client));
	svc->connected = false;
}

static noinline __used void uaudio_connect(struct snd_usb_audio *chip)
{
	struct xhci_sideband *sideband;
	int card = chip->card->number;
	int index = chip->num_interfaces - 1;

	/* Reject invalid indices before calling into xHCI. */
	if (card < 0 || card >= ARRAY_SIZE(uadev) ||
	    index < 0 || index >= MAX_CARD_INTERFACES)
		return;
	sideband = xhci_sideband_register(chip->intf[index], XHCI_SIDEBAND_VENDOR, NULL);
	if (!sideband)
		return;
	uadev[card].chip = chip;
	uadev[card].sideband = sideband;
}

static noinline __used void uaudio_disconnect(struct snd_usb_audio *chip)
{
	struct uaudio_dev *dev;
	struct uaudio_qmi_svc *svc = uaudio_svc;
	struct qmi_uaudio_stream_ind_msg_v01 indication = { 0 };
	long waited;
	int card;

	if (!chip || !chip->card)
		return;
	card = chip->card->number;
	if (card < 0 || card >= ARRAY_SIZE(uadev))
		return;
	dev = &uadev[card];
	mutex_lock(&chip->mutex);
	if (dev->udev) {
		if (atomic_read(&dev->in_use)) {
			mutex_unlock(&chip->mutex);
			if (svc) {
				indication.dev_event = USB_QMI_DEV_DISCONNECT_V01;
				indication.slot_id = dev->udev->slot_id;
				indication.controller_num_valid = 1;
				indication.controller_num = dev->card_num;
				qmi_send_indication(svc->handle, &svc->client,
					QMI_UAUDIO_STREAM_IND_V01,
					QMI_UAUDIO_STREAM_IND_MSG_V01_MAX_MSG_LEN,
					qmi_uaudio_stream_ind_msg_v01_ei, &indication);
			}
			waited = wait_event_interruptible_timeout(dev->disconnect_wq,
					!atomic_read(&dev->in_use), msecs_to_jiffies(10000));
			if (waited <= 0)
				atomic_set(&dev->in_use, 0);
			mutex_lock(&chip->mutex);
		}
		uaudio_dev_cleanup(dev);
	}
	if (dev->sideband)
		xhci_sideband_unregister(dev->sideband);
	dev->chip = NULL;
	dev->sideband = NULL;
	mutex_unlock(&chip->mutex);
}

static noinline __used void uaudio_qmi_plat_remove(struct platform_device *pdev)
{
	struct uaudio_qmi_dev *qdev = uaudio_qdev;

	snd_usb_unregister_platform_ops();
	iommu_detach_device(qdev->domain, &pdev->dev);
	iommu_domain_free(qdev->domain);
	qdev->domain = NULL;
}

static struct snd_usb_platform_ops offload_ops __used = {
	.connect_cb = uaudio_connect,
	.disconnect_cb = uaudio_disconnect,
};

/*
 * Device portion of the stock probe. The QMI service must already exist.
 * Service creation and the platform driver registration remain unimplemented.
 */
static noinline __used int uaudio_qmi_plat_probe_device(struct platform_device *pdev)
{
	struct device *dev = &pdev->dev;
	struct device_node *node = dev->of_node;
	struct uaudio_qmi_dev *qdev;
	int ret;

	qdev = devm_kzalloc(dev, sizeof(*qdev), GFP_KERNEL);
	uaudio_qdev = qdev;
	if (!qdev)
		return -ENOMEM;
	qdev->dev = dev;
	ret = of_property_read_variable_u32_array(node, "qcom,usb-audio-stream-id",
						  &qdev->sid, 1, 0);
	if (ret < 0) {
		dev_err(dev, "failed to read sid.\n");
		return -ENODEV;
	}
	ret = of_property_read_variable_u32_array(node, "qcom,usb-audio-intr-num",
						  &qdev->intr_num, 1, 0);
	if (ret < 0) {
		dev_err(dev, "failed to read intr num.\n");
		return -ENODEV;
	}
	qdev->domain = iommu_domain_alloc(dev->bus);
	if (!qdev->domain) {
		dev_err(dev, "failed to allocate iommu domain\n");
		return -ENODEV;
	}
	ret = iommu_attach_device(qdev->domain, dev);
	if (ret) {
		dev_err(dev, "failed to attach device ret = %d\n", ret);
		goto free_domain;
	}
	INIT_LIST_HEAD(&qdev->ring_list);
	qdev->ring_remaining = 0x3ff000;
	qdev->ring_next = 0x22000;
	INIT_LIST_HEAD(&qdev->buffer_list);
	qdev->buffer_remaining = 0xffbdc000;
	qdev->buffer_next = 0x422000;
	ret = snd_usb_register_platform_ops(&offload_ops);
	if (ret >= 0)
		return 0;
	iommu_detach_device(qdev->domain, dev);
free_domain:
	iommu_domain_free(qdev->domain);
	return ret;
}

/* Offsets used by the offline comparison to initialize platform devices. */
static const unsigned int probe_layout[] __used = {
	offsetof(struct platform_device, dev),
	offsetof(struct device, of_node),
	offsetof(struct device, bus),
	sizeof(struct uaudio_qmi_dev),
};

/* Signatures from the reviewed Qualcomm ipc_logging.h. */
extern void *ipc_log_context_create(int max_num_pages, const char *modname,
				    u16 user_version);
extern int ipc_log_context_destroy(void *context);

/*
 * The caller supplies the QMI callback tables until the request handler is
 * reconstructed. There is no platform driver registration in this object.
 */
static noinline __used int
uaudio_qmi_plat_probe_review(struct platform_device *pdev,
			    const struct qmi_ops *ops,
			    const struct qmi_msg_handler *handlers)
{
	struct uaudio_qmi_svc *svc;
	int ret;

	if (uaudio_svc)
		return uaudio_qmi_plat_probe_device(pdev);

	svc = kzalloc(sizeof(*svc), GFP_KERNEL);
	if (!svc)
		return -ENOMEM;
	svc->handle = kzalloc(sizeof(*svc->handle), GFP_KERNEL);
	if (!svc->handle) {
		ret = -ENOMEM;
		goto free_svc;
	}
	ret = qmi_handle_init(svc->handle, 0x2e, ops, handlers);
	if (ret < 0)
		goto free_handle;
	uaudio_svc = svc;
	ret = qmi_add_server(svc->handle, 0x41d, 1, 0);
	if (ret < 0) {
		qmi_handle_release(svc->handle);
		uaudio_svc = NULL;
		goto free_handle;
	}
	svc->log = ipc_log_context_create(10, "usb_audio", 0);
	return uaudio_qmi_plat_probe_device(pdev);

free_handle:
	kfree(svc->handle);
free_svc:
	kfree(svc);
	return ret;
}

/* Registration helpers only. The diagnostic object has no module entry points. */
static noinline __used int
uaudio_platform_register_review(struct platform_driver *driver, struct module *owner)
{
	return __platform_driver_register(driver, owner);
}

static noinline __used void
uaudio_platform_unregister_review(struct platform_driver *driver)
{
	struct uaudio_qmi_svc *svc = uaudio_svc;

	if (svc) {
		qmi_handle_release(svc->handle);
		kfree(svc->handle);
		ipc_log_context_destroy(svc->log);
		kfree(svc);
		uaudio_svc = NULL;
	}
	platform_driver_unregister(driver);
}

MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("NX809J offline USB audio QMI core review");
