// SPDX-License-Identifier: GPL-2.0-only
/*
 * Offline reconstruction of Qualcomm USB audio offload routines.
 * Based on upstream qc_audio_offload.c, Copyright (c) 2022-2025
 * Qualcomm Innovation Center, Inc., and NX809J stock analysis.
 * Hardware integration remains untested. Do not install without review.
 */
#include <linux/usb.h>
#include <linux/usb/audio.h>
#include <linux/usb/audio-v3.h>
#include <linux/unaligned.h>
#include <linux/dma-mapping.h>
#include <linux/dma-map-ops.h>
#include <linux/of.h>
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
#define UAUDIO_PCM_FORMAT_MAX 17

struct iova_info {
	struct list_head list;
	unsigned long start_iova;
	size_t size;
	bool in_use;
};

/* Layout inferred from the stock object. Hardware validation is pending. */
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
	struct usb_host_interface *ctrl_intf;
	unsigned int card_num;
	unsigned int controller_num;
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
				indication.controller_num = dev->controller_num;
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
 * The caller supplies the QMI callback tables used by the platform driver.
 * Keeping them explicit allows the service setup to be tested separately.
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

/* Platform registration and cleanup follow the stock module lifecycle. */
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

typedef int (*uaudio_prepare_fn)(struct snd_usb_substream *,
				struct qmi_uaudio_stream_req_msg_v01 *,
				struct qmi_uaudio_stream_resp_msg_v01 *, int);

static __always_inline struct snd_usb_substream *
uaudio_find_substream(unsigned int card, unsigned int pcm, unsigned int direction)
{
	struct snd_usb_audio *chip = uadev[card].chip;
	struct snd_usb_stream *stream;

	if (!chip || atomic_read(&chip->shutdown) || pcm >= chip->pcm_devs ||
	    direction > SNDRV_PCM_STREAM_CAPTURE)
		return NULL;
	list_for_each_entry(stream, &chip->pcm_list, list)
		if (stream->pcm_index == pcm)
			return &stream->substream[direction];
	return NULL;
}

static __always_inline int uaudio_info_index(struct uaudio_dev *dev, int iface,
					     bool enable)
{
	int i;

	if (enable && !dev->info)
		return 0;
	if (!dev->info)
		return -EINVAL;
	for (i = 0; i < dev->num_intf; i++) {
		if (enable && !dev->info[i].in_use)
			return i;
		if (!enable && dev->info[i].intf_num == iface)
			return i;
	}
	return -EINVAL;
}

/*
 * Request dispatch with a separate response preparation function so the
 * dispatch and resource paths can also be tested independently.
 */
static noinline __used void
uaudio_stream_request_review(struct qmi_handle *handle, struct sockaddr_qrtr *sq,
			    struct qmi_txn *txn, const void *decoded,
			    uaudio_prepare_fn prepare)
{
	struct qmi_uaudio_stream_req_msg_v01 *req = (void *)decoded;
	struct qmi_uaudio_stream_resp_msg_v01 resp = { 0 };
	struct uaudio_qmi_svc *svc = uaudio_svc;
	struct snd_usb_substream *subs;
	struct snd_usb_audio *chip;
	struct uaudio_dev *dev;
	struct intf_info *info;
	struct usb_host_endpoint *ep;
	unsigned int card, pcm, direction;
	int idx, ret = 0;

	if (!svc || !req)
		return;
	if (!svc->connected) {
		svc->client = *sq;
		svc->connected = true;
	}
	if (!req->audio_format_valid || !req->bit_rate_valid ||
	    !req->number_of_ch_valid || !req->xfer_buff_size_valid || !uaudio_qdev) {
		ret = -EINVAL;
		goto response;
	}
	card = (req->usb_token >> 16) & 0xff;
	pcm = (req->usb_token >> 8) & 0xff;
	direction = req->usb_token & 0xff;
	if (card >= ARRAY_SIZE(uadev) || req->audio_format > UAUDIO_PCM_FORMAT_MAX) {
		ret = -EINVAL;
		goto response;
	}
	dev = &uadev[card];
	subs = uaudio_find_substream(card, pcm, direction);
	chip = dev->chip;
	if (!subs) {
		ret = -EFAULT;
		goto response;
	}
	if (!chip || atomic_read(&chip->shutdown) ||
	    !subs->stream || !subs->stream->pcm || !subs->stream->chip) {
		ret = -ENODEV;
		goto response;
	}
	idx = uaudio_info_index(dev, subs->cur_audiofmt ? subs->cur_audiofmt->iface : -1,
				req->enable);
	if (req->enable && idx < 0) {
		ret = -EBUSY;
		goto response;
	}
	if (!req->enable && (idx < 0 || !dev->udev)) {
		/* Avoid indexing an absent interface during a malformed disable. */
		ret = -EINVAL;
		goto response;
	}
	if (req->service_interval_valid) {
		ret = get_data_interval_from_si(subs, req->service_interval);
		if (ret == -EINVAL)
			goto response;
	}
	dev->ctrl_intf = chip->ctrl_intf;
	if (req->enable) {
		mutex_lock(&chip->mutex);
		atomic_inc(&dev->in_use);
		mutex_unlock(&chip->mutex);
		ret = enable_audio_stream(subs, map_pcm_format(req->audio_format),
					  req->number_of_ch, req->bit_rate);
		if (!ret)
			ret = prepare(subs, req, &resp, idx);
		if (ret) {
			mutex_lock(&chip->mutex);
			atomic_dec(&dev->in_use);
			mutex_unlock(&chip->mutex);
		}
	} else {
		info = &dev->info[idx];
		if (info->data_pipe) {
			ep = usb_pipe_endpoint(dev->udev, info->data_pipe);
			if (ep) {
				xhci_sideband_stop_endpoint(dev->sideband, ep);
				xhci_sideband_remove_endpoint(dev->sideband, ep);
			}
			info->data_pipe = 0;
		}
		if (info->sync_pipe) {
			ep = usb_pipe_endpoint(dev->udev, info->sync_pipe);
			if (ep) {
				xhci_sideband_stop_endpoint(dev->sideband, ep);
				xhci_sideband_remove_endpoint(dev->sideband, ep);
			}
			info->sync_pipe = 0;
		}
		disable_audio_stream(subs);
		mutex_lock(&chip->mutex);
		uaudio_dev_intf_cleanup(dev->udev, info);
		if (atomic_dec_and_test(&dev->in_use)) {
			uaudio_event_ring_cleanup_free(dev);
			atomic_set(&dev->in_use, 0);
			wake_up(&dev->disconnect_wq);
		}
		mutex_unlock(&chip->mutex);
	}
response:
	resp.usb_token = req->usb_token;
	resp.usb_token_valid = 1;
	resp.internal_status = ret;
	resp.internal_status_valid = 1;
	resp.status = ret ? USB_QMI_STREAM_REQ_FAILURE_V01 : USB_QMI_STREAM_REQ_SUCCESS_V01;
	resp.status_valid = 1;
	qmi_send_response(svc->handle, sq, txn, QMI_UAUDIO_STREAM_RESP_V01,
			  QMI_UAUDIO_STREAM_RESP_MSG_V01_MAX_MSG_LEN,
			  qmi_uaudio_stream_resp_msg_v01_ei, &resp);
}

/* Additional offsets for the request-dispatch emulator. */
static const unsigned int request_layout[] __used = {
	sizeof(struct uaudio_dev),
	offsetof(struct snd_usb_audio, mutex),
	offsetof(struct snd_usb_audio, ctrl_intf),
	offsetof(struct snd_usb_substream, cur_audiofmt),
	offsetof(struct audioformat, iface),
	offsetof(struct snd_usb_stream, pcm),
	offsetof(struct usb_device, ep_in),
	offsetof(struct usb_device, ep_out),
	sizeof(struct qmi_uaudio_stream_resp_msg_v01),
};

/* Walk class-specific descriptors within the supplied USB extra data. */
static __always_inline const u8 *
uaudio_find_cs_desc(const u8 *data, int len, u8 subtype, unsigned int min_len)
{
	while (data && len >= 3) {
		unsigned int size = data[0];

		if (size < 3 || size > len)
			return NULL;
		if (data[1] == USB_DT_CS_INTERFACE && data[2] == subtype &&
		    size >= min_len)
			return data;
		data += size;
		len -= size;
	}
	return NULL;
}

/*
 * Descriptor phase of prepare_qmi_response. A zero result means the data
 * endpoint descriptor is ready for sideband registration. No resources are
 * allocated or mapped by this phase.
 */
static noinline __used int
uaudio_descriptor_stage_review(struct snd_usb_substream *subs, unsigned int card,
			      struct qmi_uaudio_stream_resp_msg_v01 *resp)
{
	const struct audioformat *fmt = subs->cur_audiofmt;
	struct usb_interface *iface;
	struct usb_host_interface *alt, *ctrl;
	struct usb_host_endpoint *ep;
	const u8 *format = NULL, *header, *general;
	u16 packet;
	u8 protocol;

	if (!fmt || card >= ARRAY_SIZE(uadev))
		return -ENODEV;
	iface = usb_ifnum_to_if(subs->dev, fmt->iface);
	if (!iface || fmt->altset_idx >= iface->num_altsetting)
		return -ENODEV;
	alt = &iface->altsetting[fmt->altset_idx];
	protocol = alt->desc.bInterfaceProtocol;
	if (protocol != UAC_VERSION_3) {
		format = uaudio_find_cs_desc(alt->extra, alt->extralen, 2,
					     protocol == UAC_VERSION_1 ? 6 : 5);
		if (!format)
			return -ENODEV;
	}
	ctrl = uadev[card].ctrl_intf;
	if (!ctrl)
		return -ENODEV;
	if (protocol == UAC_VERSION_3) {
		if (!alt->endpoint || !alt->desc.bNumEndpoints)
			return -EINVAL;
		packet = le16_to_cpu(alt->endpoint[0].desc.wMaxPacketSize);
		switch (packet) {
		case UAC3_BADD_EP_MAXPSIZE_SYNC_MONO_16:
		case UAC3_BADD_EP_MAXPSIZE_ASYNC_MONO_16:
		case UAC3_BADD_EP_MAXPSIZE_SYNC_STEREO_16:
		case UAC3_BADD_EP_MAXPSIZE_ASYNC_STEREO_16:
			resp->usb_audio_subslot_size = 2;
			break;
		case UAC3_BADD_EP_MAXPSIZE_SYNC_MONO_24:
		case UAC3_BADD_EP_MAXPSIZE_ASYNC_MONO_24:
		case UAC3_BADD_EP_MAXPSIZE_SYNC_STEREO_24:
		case UAC3_BADD_EP_MAXPSIZE_ASYNC_STEREO_24:
			resp->usb_audio_subslot_size = 3;
			break;
		default:
			return -EINVAL;
		}
		resp->usb_audio_subslot_size_valid = 1;
	} else {
		header = uaudio_find_cs_desc(ctrl->extra, ctrl->extralen, 1, 5);
		if (!header)
			return -ENODEV;
		if (protocol == UAC_VERSION_1) {
			general = uaudio_find_cs_desc(alt->extra, alt->extralen, 1, 5);
			if (!general)
				return -ENODEV;
			resp->data_path_delay = general[4];
			resp->data_path_delay_valid = 1;
			resp->usb_audio_subslot_size = format[5];
		} else if (protocol == UAC_VERSION_2) {
			resp->usb_audio_subslot_size = format[4];
		} else {
			return -ENODEV;
		}
		resp->usb_audio_subslot_size_valid = 1;
		resp->usb_audio_spec_revision = get_unaligned_le16(header + 3);
		resp->usb_audio_spec_revision_valid = 1;
	}
	memcpy(&resp->std_as_opr_intf_desc, &alt->desc, sizeof(alt->desc));
	resp->std_as_opr_intf_desc_valid = 1;
	resp->slot_id = subs->dev->slot_id;
	resp->slot_id_valid = 1;
	if (!subs->data_endpoint)
		return -ENODEV;
	ep = usb_pipe_endpoint(subs->dev, subs->data_endpoint->pipe);
	if (!ep)
		return -ENODEV;
	memcpy(&resp->std_as_data_ep_desc, &ep->desc, sizeof(ep->desc));
	resp->std_as_data_ep_desc_valid = 1;
	return 0;
}

static int
uaudio_ring_acquire_review(struct uaudio_dev *dev, struct usb_host_endpoint *ep,
			   phys_addr_t *phys, dma_addr_t *dma)
{
	struct sg_table *table;
	int ret;

	ret = xhci_sideband_add_endpoint(dev->sideband, ep);
	if (ret < 0)
		return -ENODEV;
	table = xhci_sideband_get_endpoint_buffer(dev->sideband, ep);
	if (!table || !table->sgl) {
		if (table)
			sg_free_table(table);
		xhci_sideband_remove_endpoint(dev->sideband, ep);
		return -ENODEV;
	}
	*phys = page_to_phys(sg_page(table->sgl));
	*dma = sg_dma_address(table->sgl);
	sg_free_table(table);
	return 0;
}

static enum usb_qmi_audio_device_speed_enum_v01
uaudio_speed_review(enum usb_device_speed speed)
{
	switch (speed) {
	case USB_SPEED_LOW: return USB_QMI_DEVICE_SPEED_LOW_V01;
	case USB_SPEED_FULL: return USB_QMI_DEVICE_SPEED_FULL_V01;
	case USB_SPEED_HIGH: return USB_QMI_DEVICE_SPEED_HIGH_V01;
	case USB_SPEED_SUPER: return USB_QMI_DEVICE_SPEED_SUPER_V01;
	case USB_SPEED_SUPER_PLUS: return USB_QMI_DEVICE_SPEED_SUPER_PLUS_V01;
	default: return USB_QMI_DEVICE_SPEED_INVALID_V01;
	}
}

/*
 * Resource preparation reconstructed from the stock control flow. This is
 * still subject to integration and hardware validation.
 */
static noinline __used int
prepare_qmi_response(struct snd_usb_substream *subs,
				struct qmi_uaudio_stream_req_msg_v01 *req,
				struct qmi_uaudio_stream_resp_msg_v01 *resp,
				int idx)
{
	unsigned int card = req->usb_token >> 16;
	struct uaudio_qmi_dev *qdev = uaudio_qdev;
	struct uaudio_dev *dev;
	struct usb_device *udev = subs->dev;
	struct usb_host_endpoint *data_ep, *sync_ep = NULL;
	struct sg_table *table, buf_table;
	struct intf_info *info;
	struct device *sysdev;
	phys_addr_t data_phys, sync_phys = 0, event_phys;
	dma_addr_t data_dma, sync_dma = 0, buf_dma;
	unsigned long data_iova = 0, sync_iova = 0, event_iova = 0, buf_iova;
	void *buf;
	u32 len;
	bool coherent, event_created = false, data_added = false, sync_added = false;
	int ret, controller;

	if (!qdev || card >= ARRAY_SIZE(uadev) || idx < 0)
		return -ENODEV;
	dev = &uadev[card];
	ret = uaudio_descriptor_stage_review(subs, card, resp);
	if (ret)
		return ret;
	if (!udev->bus || !udev->bus->sysdev || !dev->sideband || !subs->data_endpoint)
		return -ENODEV;
	sysdev = udev->bus->sysdev;
	coherent = dev_is_dma_coherent(sysdev);
	data_ep = usb_pipe_endpoint(udev, subs->data_endpoint->pipe);
	if (!data_ep)
		return -ENODEV;
	ret = uaudio_ring_acquire_review(dev, data_ep, &data_phys, &data_dma);
	if (ret)
		return ret;
	data_added = true;
	resp->xhci_mem_info.tr_data.dma = data_dma;

	if (subs->sync_endpoint) {
		sync_ep = usb_pipe_endpoint(udev, subs->sync_endpoint->pipe);
		if (sync_ep) {
			memcpy(&resp->std_as_sync_ep_desc, &sync_ep->desc, sizeof(sync_ep->desc));
			resp->std_as_sync_ep_desc_valid = 1;
			ret = uaudio_ring_acquire_review(dev, sync_ep, &sync_phys, &sync_dma);
			if (ret)
				goto remove_data;
			sync_added = true;
			resp->xhci_mem_info.tr_sync.dma = sync_dma;
		}
	}
	resp->interrupter_num_valid = 1;
	resp->interrupter_num = qdev->intr_num;
	controller = -ENODEV;
	if (udev->bus->controller && udev->bus->controller->parent &&
	    udev->bus->controller->parent->of_node)
		controller = of_alias_get_id(udev->bus->controller->parent->of_node, "xhci");
	if (controller >= 0) {
		resp->controller_num = controller;
		resp->controller_num_valid = 1;
	}
	ret = xhci_sideband_create_interrupter(dev->sideband, 1, false, 0, qdev->intr_num);
	if (ret == -ENOMEM) {
		ret = -ENODEV;
		goto remove_sync;
	}
	event_created = true;
	table = xhci_sideband_get_event_buffer(dev->sideband);
	if (!table || !table->sgl) {
		if (table)
			sg_free_table(table);
		ret = -ENODEV;
		goto remove_event;
	}
	event_phys = page_to_phys(sg_page(table->sgl));
	resp->xhci_mem_info.evt_ring.dma = sg_dma_address(table->sgl);
	sg_free_table(table);
	event_iova = uaudio_iommu_map(0, coherent, event_phys, PAGE_SIZE, NULL);
	if (!event_iova) {
		ret = -ENOMEM;
		goto remove_event;
	}
	qdev->event_mapped = true;
	resp->xhci_mem_info.evt_ring.iova = ((u64)qdev->sid << 32) | event_iova;
	resp->xhci_mem_info.evt_ring.size = PAGE_SIZE;
	resp->speed_info = uaudio_speed_review(udev->speed);
	if (resp->speed_info == USB_QMI_DEVICE_SPEED_INVALID_V01) {
		ret = -ENODEV;
		goto unmap_event;
	}
	resp->speed_info_valid = 1;
	data_iova = uaudio_iommu_map(1, coherent, data_phys, PAGE_SIZE, NULL);
	if (!data_iova) {
		ret = -ENOMEM;
		goto unmap_event;
	}
	resp->xhci_mem_info.tr_data.iova = ((u64)qdev->sid << 32) | data_iova;
	resp->xhci_mem_info.tr_data.size = PAGE_SIZE;
	if (sync_added) {
		sync_iova = uaudio_iommu_map(1, coherent, sync_phys, PAGE_SIZE, NULL);
		if (!sync_iova) {
			ret = -ENOMEM;
			goto unmap_data;
		}
		resp->xhci_mem_info.tr_sync.iova = ((u64)qdev->sid << 32) | sync_iova;
		resp->xhci_mem_info.tr_sync.size = PAGE_SIZE;
	}
	len = req->xfer_buff_size ? req->xfer_buff_size : PAGE_SIZE;
	len = (len & PAGE_MASK) + ((len & (PAGE_SIZE - 1)) ? PAGE_SIZE : 0);
	if (len > 0x18000)
		len = 0x18000;
	buf = usb_alloc_coherent(udev, len, GFP_KERNEL, &buf_dma);
	if (!buf) {
		ret = -ENOMEM;
		goto unmap_sync;
	}
	ret = dma_get_sgtable(sysdev, &buf_table, buf, buf_dma, len);
	if (ret) {
		ret = -ENOMEM;
		goto free_buf;
	}
	buf_iova = uaudio_iommu_map(2, coherent, buf_dma, len, &buf_table);
	sg_free_table(&buf_table);
	if (!buf_iova) {
		ret = -ENOMEM;
		goto free_buf;
	}
	resp->xhci_mem_info.xfer_buff.iova = ((u64)qdev->sid << 32) | buf_iova;
	resp->xhci_mem_info.xfer_buff.dma = buf_dma;
	resp->xhci_mem_info.xfer_buff.size = len;
	resp->xhci_mem_info_valid = 1;

	if (atomic_read(&dev->in_use) == 1) {
		if (!udev->config) {
			ret = -ENODEV;
			goto unmap_buf;
		}
		init_waitqueue_head(&dev->disconnect_wq);
		dev->num_intf = udev->config->desc.bNumInterfaces;
		dev->info = kcalloc(dev->num_intf, sizeof(*dev->info), GFP_KERNEL);
		if (!dev->info) {
			ret = -ENOMEM;
			goto unmap_buf;
		}
		mutex_lock(&subs->stream->chip->mutex);
		dev->udev = udev;
		mutex_unlock(&subs->stream->chip->mutex);
	}
	if (!dev->info || idx >= dev->num_intf) {
		ret = -EINVAL;
		goto unmap_buf;
	}
	dev->card_num = card;
	dev->controller_num = resp->controller_num;
	info = &dev->info[idx];
	info->data_ring = data_iova;
	info->data_size = PAGE_SIZE;
	info->sync_ring = sync_iova;
	info->sync_size = PAGE_SIZE;
	info->buffer_iova = buf_iova;
	info->buffer_size = len;
	info->buffer_dma = buf_dma;
	info->buffer_cpu = buf;
	info->data_pipe = subs->data_endpoint->pipe;
	info->sync_pipe = sync_added ? subs->sync_endpoint->pipe : 0;
	info->intf_num = subs->cur_audiofmt->iface;
	info->card_num = card;
	info->pcm_num = (req->usb_token >> 8) & 0xff;
	info->direction = subs->direction;
	info->in_use = true;
	set_bit(card, &qdev->card_slot);
	return 0;

unmap_buf:
	uaudio_iommu_unmap(2, buf_iova, len, len);
free_buf:
	usb_free_coherent(udev, len, buf, buf_dma);
unmap_sync:
	if (sync_iova)
		uaudio_iommu_unmap(1, sync_iova, PAGE_SIZE, PAGE_SIZE);
unmap_data:
	if (data_iova)
		uaudio_iommu_unmap(1, data_iova, PAGE_SIZE, PAGE_SIZE);
unmap_event:
	uaudio_iommu_unmap(0, PAGE_SIZE, PAGE_SIZE, PAGE_SIZE);
remove_event:
	if (event_created)
		xhci_sideband_remove_interrupter(dev->sideband);
remove_sync:
	if (sync_added)
		xhci_sideband_remove_endpoint(dev->sideband, sync_ep);
remove_data:
	if (data_added)
		xhci_sideband_remove_endpoint(dev->sideband, data_ep);
	return ret;
}

static void
handle_uaudio_stream_req(struct qmi_handle *handle, struct sockaddr_qrtr *sq,
			struct qmi_txn *txn, const void *decoded)
{
	uaudio_stream_request_review(handle, sq, txn, decoded, prepare_qmi_response);
}

static const struct qmi_ops uaudio_svc_ops_options = {
	.bye = uaudio_qmi_bye_cb,
	.del_client = uaudio_qmi_svc_disconnect_cb,
};

static const struct qmi_msg_handler uaudio_stream_req_handlers[] = {
	{
		.type = QMI_REQUEST,
		.msg_id = QMI_UAUDIO_STREAM_REQ_V01,
		.ei = qmi_uaudio_stream_req_msg_v01_ei,
		.decoded_size = sizeof(struct qmi_uaudio_stream_req_msg_v01),
		.fn = handle_uaudio_stream_req,
	},
	{ }
};

static int uaudio_qmi_plat_probe(struct platform_device *pdev)
{
	return uaudio_qmi_plat_probe_review(pdev, &uaudio_svc_ops_options,
					    uaudio_stream_req_handlers);
}

static const struct of_device_id uaudio_qmi_match[] = {
	{ .compatible = "qcom,usb-audio-qmi-dev" },
	{ }
};
MODULE_DEVICE_TABLE(of, uaudio_qmi_match);

static struct platform_driver uaudio_qmi_driver = {
	.probe = uaudio_qmi_plat_probe,
	.remove = uaudio_qmi_plat_remove,
	.driver = {
		.name = "uaudio-qmi",
		.of_match_table = uaudio_qmi_match,
	},
};

static int __init uaudio_qmi_init(void)
{
	return uaudio_platform_register_review(&uaudio_qmi_driver, THIS_MODULE);
}

static void __exit uaudio_qmi_exit(void)
{
	uaudio_platform_unregister_review(&uaudio_qmi_driver);
}

module_init(uaudio_qmi_init);
module_exit(uaudio_qmi_exit);

MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("NX809J USB audio QMI reconstruction");
