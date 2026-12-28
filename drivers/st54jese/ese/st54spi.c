// SPDX-License-Identifier: GPL-2.0
/*
 * Simple synchronous userspace interface to SPI devices
 *
 * Copyright (C) 2006 SWAPP
 *	Andrea Paterniani <a.paterniani@swapp-eng.it>
 * Copyright (C) 2007 David Brownell (simplification, cleanup)
 *
 */
/*
 * Modified by ST Microelectronics.
 * <arach.mohammed.brahim@st.com>
 */

#include <linux/init.h>
#include <linux/module.h>
#include <linux/ioctl.h>
#include <linux/fs.h>
#include <linux/delay.h>
#include <linux/device.h>
#include <linux/err.h>
#include <linux/list.h>
#include <linux/errno.h>
#include <linux/mutex.h>
#include <linux/slab.h>
#include <linux/compat.h>
#include <linux/of.h>
#include <linux/of_device.h>
#include <linux/acpi.h>

#include <linux/spi/spi.h>
#include <linux/spi/spidev.h>

#include <linux/gpio.h>
#include <linux/of_gpio.h>
#include <linux/ktime.h>

#include <linux/uaccess.h>

#define ST54NFC_QCOM 1
#undef ST54NFC_QCOM

#ifdef ST54NFC_QCOM
#include <linux/spi/spi-geni-qcom.h>
#endif /* ST54NFC_QCOM */

/* NX809J uses module-level character device registration. */

#include "../st21nfc.h"

/*
 * This supports access to SPI devices using normal userspace I/O calls.
 * Note that while traditional UNIX/POSIX I/O semantics are half duplex,
 * and often mask message boundaries, full SPI support requires full duplex
 * transfers.  There are several kinds of internal message boundaries to
 * handle chipselect management and other protocol options.
 *
 * SPI has a character major number assigned.  We allocate minor numbers
 * dynamically using a bitmask.  You must use hotplug tools, such as udev
 * (or mdev with busybox) to create and destroy the /dev/st54spi device
 * nodes, since there is no fixed association of minor numbers with any
 * particular SPI bus or device.
 */
static int st54spi_major;
#define N_SPI_MINORS 1 /* The NX809J module exposes one fixed device. */

static DECLARE_BITMAP(minors, N_SPI_MINORS);

#define ST54SPI_IOC_RD_POWER _IOR(SPI_IOC_MAGIC, 99, __u32)
#define ST54SPI_IOC_WR_POWER _IOW(SPI_IOC_MAGIC, 99, __u32)
#define ST54SPI_GET_CHIP_EN_VALUE _IOR(SPI_IOC_MAGIC, 98, __u32)
#define ST54SPI_SET_CHIP_EN_VALUE _IOW(SPI_IOC_MAGIC, 98, __u32)
#define ST54SPI_CHIP_EN_PULSE_RESET _IO(SPI_IOC_MAGIC, 97)

/* Bit masks for spi_device.mode management.  Note that incorrect
 * settings for some settings can cause *lots* of trouble for other
 * devices on a shared bus:
 *
 *  - CS_HIGH ... this device will be active when it shouldn't be
 *  - 3WIRE ... when active, it won't behave as it should
 *  - NO_CS ... there will be no explicit message boundaries; this
 *	is completely incompatible with the shared bus model
 *  - READY ... transfers may proceed when they shouldn't.
 *
 * REVISIT should changing those flags be privileged?
 */
#define SPI_MODE_MASK 0x0fffU

struct st54spi_data {
	dev_t devt;
	spinlock_t spi_lock;
	struct spi_device *spi;
	struct spi_device *spi_reset;
	struct list_head device_entry;

	/* TX/RX buffers are NULL unless this device is open (users > 0) */
	struct mutex buf_lock;
	unsigned int users;
	u8 *tx_buffer;
	u8 *rx_buffer;
	u8 *scratch_buffer;
	u32 speed_hz;
	int power_gpio_mode;
	int power_gpio;
	int chip_en_gpio;
	int nfcc_needs_poweron;
	int sehal_needs_poweron;
	int se_is_poweron;
	int comm_poweron;
	unsigned long gpio_owned;
	u64 reserved[2];
	ktime_t power_off_time;
	ktime_t power_on_time;
	ktime_t chip_en_time;
};

static_assert(offsetof(struct st54spi_data, users) == 0x58);
static_assert(offsetof(struct st54spi_data, speed_hz) == 0x78);
static_assert(offsetof(struct st54spi_data, power_gpio_mode) == 0x7c);
static_assert(offsetof(struct st54spi_data, gpio_owned) == 0x98);
static_assert(offsetof(struct st54spi_data, power_off_time) == 0xb0);
static_assert(sizeof(struct st54spi_data) == 0xc8);

#define POWER_MODE_NONE -1
#define POWER_MODE_ST54H 0
#define POWER_MODE_ST54J 1
#define POWER_MODE_ST54J_COMBO 2
#define POWER_MODE_ST54L 3
#define GPIO_OWNED_CHIP BIT(0)
#define GPIO_OWNED_POWER BIT(1)

static LIST_HEAD(device_list);
static DEFINE_MUTEX(device_list_lock);

static unsigned int bufsiz = 4096;
module_param(bufsiz, uint, 0444);
MODULE_PARM_DESC(bufsiz, "data bytes in biggest supported SPI message");

#define VERBOSE 0

#define DRIVER_VERSION "2.3.0"

/*-------------------------------------------------------------------------*/

static ssize_t st54spi_sync(struct st54spi_data *st54spi,
			    struct spi_message *message)
{
	int status;
	struct spi_device *spi;

	spin_lock_irq(&st54spi->spi_lock);
	spi = st54spi->spi;
	spin_unlock_irq(&st54spi->spi_lock);

	if (spi == NULL)
		status = -ESHUTDOWN;
	else
		status = spi_sync(spi, message);

	if (status == 0)
		status = message->actual_length;

	return status;
}

static inline ssize_t st54spi_sync_write(struct st54spi_data *st54spi,
					 size_t len)
{
	struct spi_transfer t = {
		.tx_buf = st54spi->tx_buffer,
		.len = len,
		.speed_hz = st54spi->speed_hz,
	};
	struct spi_message m;

	spi_message_init(&m);
	spi_message_add_tail(&t, &m);
	return st54spi_sync(st54spi, &m);
}

static inline ssize_t st54spi_sync_read(struct st54spi_data *st54spi,
					size_t len)
{
	struct spi_transfer t = {
		.rx_buf = st54spi->rx_buffer,
		.len = len,
		.speed_hz = st54spi->speed_hz,
	};
	struct spi_message m;

	spi_message_init(&m);
	spi_message_add_tail(&t, &m);
	return st54spi_sync(st54spi, &m);
}

/*-------------------------------------------------------------------------*/

/* Read-only message with current device setup */
static noinline void st54spi_check_tready(struct st54spi_data *data);
static struct device *st54spi_log_dev(struct st54spi_data *data);

static ssize_t st54spi_read(struct file *filp, char __user *buf, size_t count,
			    loff_t *f_pos)
{
	struct st54spi_data *st54spi;
	ssize_t status = 0;

	/* chipselect only toggles at start or end of operation */
	if (count > bufsiz)
		return -EMSGSIZE;

	st54spi = filp->private_data;

	mutex_lock(&st54spi->buf_lock);
	if (!st54spi->spi) {
		status = -ESHUTDOWN;
		goto out_unlock;
	}
	dev_dbg(st54spi_log_dev(st54spi), "st54spi Read: %zu bytes\n", count);
	st54spi_check_tready(st54spi);
	status = st54spi_sync_read(st54spi, count);
	if (status > 0) {
		unsigned long missing;

		missing = copy_to_user(buf, st54spi->rx_buffer, status);
		if (missing == status)
			status = -EFAULT;
		else
			status = status - missing;
	}
	dev_dbg(st54spi_log_dev(st54spi), "st54spi Read: status: %zd\n", status);
out_unlock:
	mutex_unlock(&st54spi->buf_lock);
	return status;
}

/* Write-only message with current device setup */
static ssize_t st54spi_write(struct file *filp, const char __user *buf,
			     size_t count, loff_t *f_pos)
{
	struct st54spi_data *st54spi;
	ssize_t status = 0;
	unsigned long missing;

	/* chipselect only toggles at start or end of operation */
	if (count > bufsiz)
		return -EMSGSIZE;

	st54spi = filp->private_data;

	mutex_lock(&st54spi->buf_lock);
	if (!st54spi->spi) {
		status = -ESHUTDOWN;
		goto out_unlock;
	}
	dev_dbg(st54spi_log_dev(st54spi), "st54spi Write: %zu bytes\n", count);
	st54spi_check_tready(st54spi);
	missing = copy_from_user(st54spi->tx_buffer, buf, count);
	if (missing == 0)
		status = st54spi_sync_write(st54spi, count);
	else
		status = -EFAULT;
	dev_dbg(st54spi_log_dev(st54spi), "st54spi Write: status: %zd\n", status);
out_unlock:
	mutex_unlock(&st54spi->buf_lock);
	return status;
}

static int st54spi_message(struct st54spi_data *st54spi,
			   struct spi_ioc_transfer *u_xfers,
			   unsigned int n_xfers)
{
	struct spi_message msg;
	struct spi_transfer *k_xfers;
	struct spi_transfer *k_tmp;
	struct spi_ioc_transfer *u_tmp;
	unsigned int n, total, tx_total, rx_total;
	u8 *tx_buf, *rx_buf;
	int status = -EFAULT;

	spi_message_init(&msg);
	k_xfers = kcalloc(n_xfers, sizeof(*k_tmp), GFP_KERNEL);
	if (k_xfers == NULL)
		return -ENOMEM;

	/* Construct spi_message, copying any tx data to bounce buffer.
	 * We walk the array of user-provided transfers, using each one
	 * to initialize a kernel version of the same transfer.
	 */
	tx_buf = st54spi->tx_buffer;
	rx_buf = st54spi->rx_buffer;
	total = 0;
	tx_total = 0;
	rx_total = 0;
	for (n = n_xfers, k_tmp = k_xfers, u_tmp = u_xfers; n;
	     n--, k_tmp++, u_tmp++) {
		k_tmp->len = u_tmp->len;

		total += k_tmp->len;
		/* Since the function returns the total length of transfers
		 * on success, restrict the total to positive int values to
		 * avoid the return value looking like an error.  Also check
		 * each transfer length to avoid arithmetic overflow.
		 */
		if (total > INT_MAX || k_tmp->len > INT_MAX) {
			status = -EMSGSIZE;
			goto done;
		}

		if (u_tmp->rx_buf) {
			/* this transfer needs space in RX bounce buffer */
			rx_total += k_tmp->len;
			if (rx_total > bufsiz) {
				status = -EMSGSIZE;
				goto done;
			}
			k_tmp->rx_buf = rx_buf;
			if (!access_ok((u8 __user *)(uintptr_t)u_tmp->rx_buf,
				       u_tmp->len))
				goto done;
			rx_buf += k_tmp->len;
		}
		if (u_tmp->tx_buf) {
			/* this transfer needs space in TX bounce buffer */
			tx_total += k_tmp->len;
			if (tx_total > bufsiz) {
				status = -EMSGSIZE;
				goto done;
			}
			k_tmp->tx_buf = tx_buf;
			if (copy_from_user(
				    tx_buf,
				    (const u8 __user *)(uintptr_t)u_tmp->tx_buf,
				    u_tmp->len))
				goto done;
			tx_buf += k_tmp->len;
		}

		k_tmp->cs_change = !!u_tmp->cs_change;
		k_tmp->tx_nbits = u_tmp->tx_nbits;
		k_tmp->rx_nbits = u_tmp->rx_nbits;
		k_tmp->bits_per_word = u_tmp->bits_per_word;
		k_tmp->delay.value = u_tmp->delay_usecs;
		k_tmp->delay.unit = SPI_DELAY_UNIT_USECS;
		k_tmp->speed_hz = u_tmp->speed_hz;
		if (!k_tmp->speed_hz)
			k_tmp->speed_hz = st54spi->speed_hz;
#if VERBOSE
		dev_dbg(st54spi_log_dev(st54spi),
			"  xfer len %u %s%s%s%dbits %u usec %uHz\n", u_tmp->len,
			u_tmp->rx_buf ? "rx " : "", u_tmp->tx_buf ? "tx " : "",
			u_tmp->cs_change ? "cs " : "",
			u_tmp->bits_per_word ?: st54spi->spi->bits_per_word,
			u_tmp->delay.value,
			u_tmp->speed_hz ?: st54spi->spi->max_speed_hz);
#endif
		spi_message_add_tail(k_tmp, &msg);
	}

	status = st54spi_sync(st54spi, &msg);
	if (status < 0)
		goto done;

	/* copy any rx data out of bounce buffer */
	rx_buf = st54spi->rx_buffer;
	for (n = n_xfers, u_tmp = u_xfers; n; n--, u_tmp++) {
		if (u_tmp->rx_buf) {
			if (__copy_to_user((u8 __user *)(uintptr_t)u_tmp->rx_buf,
					   rx_buf, u_tmp->len)) {
				status = -EFAULT;
				goto done;
			}
			rx_buf += u_tmp->len;
		}
	}
	status = total;

done:
	kfree(k_xfers);
	return status;
}

static struct spi_ioc_transfer *
st54spi_get_ioc_message(unsigned int cmd, struct spi_ioc_transfer __user *u_ioc,
			unsigned int *n_ioc)
{
	struct spi_ioc_transfer *ioc;
	u32 tmp;

	/* Check type, command number and direction */
	if (_IOC_TYPE(cmd) != SPI_IOC_MAGIC ||
	    _IOC_NR(cmd) != _IOC_NR(SPI_IOC_MESSAGE(0)) ||
	    _IOC_DIR(cmd) != _IOC_WRITE)
		return ERR_PTR(-ENOTTY);

	tmp = _IOC_SIZE(cmd);
	if ((tmp % sizeof(struct spi_ioc_transfer)) != 0)
		return ERR_PTR(-EINVAL);
	*n_ioc = tmp / sizeof(struct spi_ioc_transfer);
	if (*n_ioc == 0)
		return NULL;

	/* copy into scratch area */
	ioc = kmalloc(tmp, GFP_KERNEL);
	if (!ioc)
		return ERR_PTR(-ENOMEM);
	if (__copy_from_user(ioc, u_ioc, tmp)) {
		kfree(ioc);
		return ERR_PTR(-EFAULT);
	}
	return ioc;
}

/* NX809J GPIO and power sequencing inferred from the stock module. */
static struct device *st54spi_log_dev(struct st54spi_data *data)
{
	return data->spi ? &data->spi->dev : data->spi_reset ? &data->spi_reset->dev : NULL;
}

static noinline void st54spi_check_tready(struct st54spi_data *data)
{
	s64 elapsed;
	if (!data || !(data->gpio_owned & GPIO_OWNED_POWER) || !data->power_on_time)
		return;
	elapsed = ktime_get() - data->power_on_time;
	if (elapsed < 10000000) {
		elapsed = div_s64(elapsed, 1000000);
		usleep_range((10 - elapsed) * 1000, (11 - elapsed) * 1000);
	}
	data->power_on_time = 0;
}

static noinline void st54spi_power_off(struct st54spi_data *data)
{
	if (!data->se_is_poweron)
		return;
	if (data->gpio_owned & GPIO_OWNED_POWER) {
		gpiod_set_raw_value(gpio_to_desc(data->power_gpio), 1);
		data->power_off_time = ktime_get();
	}
	if (data->power_gpio_mode == POWER_MODE_ST54H)
		dev_err(st54spi_log_dev(data), "%s : ST54H is not supported\n", __func__);
	data->se_is_poweron = 0;
}

static noinline void st54spi_power_on(struct st54spi_data *data)
{
	s64 elapsed;
	if ((data->gpio_owned & GPIO_OWNED_CHIP) && data->chip_en_time) {
		elapsed = ktime_get() - data->chip_en_time;
		if (elapsed < 10000000) {
			elapsed = div_s64(elapsed, 1000000);
			usleep_range((10 - elapsed) * 1000, (11 - elapsed) * 1000);
		}
		data->chip_en_time = 0;
	}
	if (data->gpio_owned & GPIO_OWNED_POWER) {
		elapsed = ktime_get() - data->power_off_time;
		if (elapsed < 3000000) {
			elapsed = div_s64(elapsed, 1000000);
			usleep_range((3 - elapsed) * 1000, (4 - elapsed) * 1000);
		}
		gpiod_set_raw_value(gpio_to_desc(data->power_gpio), 1);
		data->power_on_time = ktime_get();
	}
	if (data->power_gpio_mode == POWER_MODE_ST54H)
		dev_err(st54spi_log_dev(data), "%s : ST54H is not supported\n", __func__);
	data->se_is_poweron = 1;
}

static noinline void st54spi_power_on_for_comm(struct st54spi_data *data)
{
	if (!data->power_gpio_mode && data->spi_reset) {
		spin_lock_irq(&data->spi_lock);
		data->spi = data->spi_reset;
		data->spi_reset = NULL;
		spin_unlock_irq(&data->spi_lock);
	}
	data->comm_poweron = 1;
}

static noinline void st54spi_power_off_for_comm(struct st54spi_data *data)
{
	if (!data->comm_poweron)
		return;
	if (!data->power_gpio_mode) {
		if (data->spi) {
			spin_lock_irq(&data->spi_lock);
			data->spi_reset = data->spi;
			data->spi = NULL;
			spin_unlock_irq(&data->spi_lock);
		}
		usleep_range(2000, 4500);
	}
	data->comm_poweron = 0;
}

static noinline void st54spi_power_set(struct st54spi_data *data, int val)
{
	if (!data)
		return;
	dev_info(st54spi_log_dev(data), "st54spi sehal pwr_req: %d, se_is_poweron = %d, nfcc_needs_poweron = %d\n",
		 val, data->se_is_poweron, data->nfcc_needs_poweron);
	if (val) {
		data->sehal_needs_poweron = 1;
		if (!data->se_is_poweron)
			st54spi_power_on(data);
		if (!data->comm_poweron)
			st54spi_power_on_for_comm(data);
	} else {
		data->sehal_needs_poweron = 0;
		if (data->comm_poweron == 1)
			st54spi_power_off_for_comm(data);
		if (data->se_is_poweron == 1 && !data->nfcc_needs_poweron)
			st54spi_power_off(data);
	}
}

static noinline int st54spi_power_get(struct st54spi_data *data)
{
	if (data->gpio_owned & GPIO_OWNED_POWER)
		return gpiod_get_raw_value(gpio_to_desc(data->power_gpio));
	return 0;
}

static long st54spi_ioctl(struct file *filp, unsigned int cmd,
			  unsigned long arg)
{
	int err = 0;
	int retval = 0;
	struct st54spi_data *st54spi;
	struct spi_device *spi;
	u32 tmp;
	unsigned int n_ioc;
	struct spi_ioc_transfer *ioc;

	/* Check type and command number */
	if (_IOC_TYPE(cmd) != SPI_IOC_MAGIC)
		return -ENOTTY;

	/* Check access direction once here; don't repeat below.
	 * IOC_DIR is from the user perspective, while access_ok is
	 * from the kernel perspective; so they look reversed.
	 */
	if (_IOC_DIR(cmd) & _IOC_READ)
		err = !access_ok((void __user *)arg, _IOC_SIZE(cmd));
	if (err == 0 && _IOC_DIR(cmd) & _IOC_WRITE)
		err = !access_ok((void __user *)arg, _IOC_SIZE(cmd));
	if (err)
		return -EFAULT;

	/* guard against device removal before, or while,
	 * we issue this ioctl.
	 */
	st54spi = filp->private_data;
	mutex_lock(&st54spi->buf_lock);
	spin_lock_irq(&st54spi->spi_lock);
	spi = spi_dev_get(st54spi->spi);
	spin_unlock_irq(&st54spi->spi_lock);

	if (spi == NULL) {
		mutex_unlock(&st54spi->buf_lock);
		return -ESHUTDOWN;
	}

	dev_dbg(&spi->dev, "st54spi ioctl cmd %d\n", cmd);

	/* use the buffer lock here for triple duty:
	 *  - prevent I/O (from us) so calling spi_setup() is safe;
	 *  - prevent concurrent SPI_IOC_WR_* from morphing
	 *    data fields while SPI_IOC_RD_* reads them;
	 *  - SPI_IOC_MESSAGE needs the buffer locked "normally".
	 */
	switch (cmd) {
		/* read requests */
	case SPI_IOC_RD_MODE:
		retval = __put_user(spi->mode & SPI_MODE_MASK,
				    (__u8 __user *)arg);
		break;
	case SPI_IOC_RD_MODE32:
		retval = __put_user(spi->mode & SPI_MODE_MASK,
				    (__u32 __user *)arg);
		break;
	case SPI_IOC_RD_LSB_FIRST:
		retval = __put_user((spi->mode & SPI_LSB_FIRST) ? 1 : 0,
				    (__u8 __user *)arg);
		break;
	case SPI_IOC_RD_BITS_PER_WORD:
		retval = __put_user(spi->bits_per_word, (__u8 __user *)arg);
		break;
	case SPI_IOC_RD_MAX_SPEED_HZ:
		retval = __put_user(st54spi->speed_hz, (__u32 __user *)arg);
		break;
	case ST54SPI_IOC_RD_POWER:
		dev_dbg(st54spi_log_dev(st54spi), "st54spi ST54SPI_IOC_RD_POWER\n");
		retval = __put_user(st54spi_power_get(st54spi),
				    (__u32 __user *)arg);
		break;

		/* write requests */
	case SPI_IOC_WR_MODE:
	case SPI_IOC_WR_MODE32:
		if (cmd == SPI_IOC_WR_MODE)
			retval = __get_user(tmp, (u8 __user *)arg);
		else
			retval = __get_user(tmp, (u32 __user *)arg);
		if (retval == 0) {
			u32 save = spi->mode;

			if (tmp & ~SPI_MODE_MASK) {
				retval = -EINVAL;
				break;
			}

			tmp |= spi->mode & 0xf000U;
			spi->mode = tmp;
			retval = spi_setup(spi);
			if (retval < 0)
				spi->mode = save;
			else
				dev_dbg(&spi->dev, "spi mode %x\n", tmp);
		}
		break;
	case SPI_IOC_WR_LSB_FIRST:
		retval = __get_user(tmp, (__u8 __user *)arg);
		if (retval == 0) {
			u32 save = spi->mode;

			if (tmp)
				spi->mode |= SPI_LSB_FIRST;
			else
				spi->mode &= ~SPI_LSB_FIRST;
			retval = spi_setup(spi);
			if (retval < 0)
				spi->mode = save;
			else
				dev_dbg(&spi->dev, "%csb first\n",
					tmp ? 'l' : 'm');
		}
		break;
	case SPI_IOC_WR_BITS_PER_WORD:
		retval = __get_user(tmp, (__u8 __user *)arg);
		if (retval == 0) {
			u8 save = spi->bits_per_word;

			spi->bits_per_word = tmp;
			retval = spi_setup(spi);
			if (retval < 0)
				spi->bits_per_word = save;
			else
				dev_dbg(&spi->dev, "%d bits per word\n", tmp);
		}
		break;
	case SPI_IOC_WR_MAX_SPEED_HZ:
		retval = __get_user(tmp, (__u32 __user *)arg);
		if (retval == 0) {
			u32 save = spi->max_speed_hz;

			spi->max_speed_hz = tmp;
			retval = spi_setup(spi);
			if (retval >= 0)
				st54spi->speed_hz = tmp;
			else
				dev_dbg(&spi->dev, "%d Hz (max)\n", tmp);
			spi->max_speed_hz = save;
		}
		break;
	case ST54SPI_IOC_WR_POWER:
		retval = __get_user(tmp, (__u32 __user *)arg);
		dev_dbg(st54spi_log_dev(st54spi),
			 "st54spi ST54SPI_IOC_WR_POWER %d\n", retval);
		if (retval == 0) {
			st54spi_power_set(st54spi, tmp ? 1 : 0);
			dev_dbg(st54spi_log_dev(st54spi), "SE_POWER_REQ set: %d\n",
				 tmp);
		}
		break;
	case _IO(SPI_IOC_MAGIC, 98): {
		int old;
		if (!(st54spi->gpio_owned & GPIO_OWNED_CHIP))
			break;
		retval = gpiod_direction_output_raw(gpio_to_desc(st54spi->chip_en_gpio), 1);
		if (retval)
			break;
		gpiod_set_raw_value(gpio_to_desc(st54spi->chip_en_gpio), 0);
		old = st54spi_power_get(st54spi);
		if (old)
			st54spi_power_off(st54spi);
		usleep_range(1500, 2000);
		gpiod_set_raw_value(gpio_to_desc(st54spi->chip_en_gpio), 1);
		st54spi->chip_en_time = ktime_get();
		retval = gpiod_direction_input(gpio_to_desc(st54spi->chip_en_gpio));
		if (!retval && old)
			st54spi_power_on(st54spi);
		break;
	}
	default:
		/* segmented and/or full-duplex I/O request */
		/* Check message and copy into scratch area */
		ioc = st54spi_get_ioc_message(
			cmd, (struct spi_ioc_transfer __user *)arg, &n_ioc);
		if (IS_ERR(ioc)) {
			retval = PTR_ERR(ioc);
			break;
		}
		if (!ioc)
			break; /* n_ioc is also 0 */

		/* translate to spi_message, execute */
		st54spi_check_tready(st54spi);
		retval = st54spi_message(st54spi, ioc, n_ioc);
		kfree(ioc);
		break;
	}

	mutex_unlock(&st54spi->buf_lock);
	spi_dev_put(spi);

	pr_debug("st54spi ioctl retval %d\n", retval);

	return retval;
}

#ifdef CONFIG_COMPAT
static long st54spi_compat_ioc_message(struct file *filp, unsigned int cmd,
				       unsigned long arg)
{
	struct spi_ioc_transfer __user *u_ioc;
	int retval = 0;
	struct st54spi_data *st54spi;
	struct spi_device *spi;
	unsigned int n_ioc, n;
	struct spi_ioc_transfer *ioc;

	u_ioc = (struct spi_ioc_transfer __user *)compat_ptr(arg);
	if (!access_ok(u_ioc, _IOC_SIZE(cmd)))
		return -EFAULT;

	/* guard against device removal before, or while,
	 * we issue this ioctl.
	 */
	st54spi = filp->private_data;
	mutex_lock(&st54spi->buf_lock);
	spin_lock_irq(&st54spi->spi_lock);
	spi = spi_dev_get(st54spi->spi);
	spin_unlock_irq(&st54spi->spi_lock);

	if (spi == NULL) {
		mutex_unlock(&st54spi->buf_lock);
		return -ESHUTDOWN;
	}

	/* SPI_IOC_MESSAGE needs the buffer locked "normally" */
	dev_dbg(&spi->dev, "st54spi compat_ioctl cmd %d\n", cmd);
	st54spi_check_tready(st54spi);

	/* Check message and copy into scratch area */
	ioc = st54spi_get_ioc_message(cmd, u_ioc, &n_ioc);
	if (IS_ERR(ioc)) {
		retval = PTR_ERR(ioc);
		goto done;
	}
	if (!ioc)
		goto done; /* n_ioc is also 0 */

	/* Convert buffer pointers */
	for (n = 0; n < n_ioc; n++) {
		ioc[n].rx_buf = (uintptr_t)compat_ptr(ioc[n].rx_buf);
		ioc[n].tx_buf = (uintptr_t)compat_ptr(ioc[n].tx_buf);
	}

	/* translate to spi_message, execute */
	st54spi_check_tready(st54spi);
	retval = st54spi_message(st54spi, ioc, n_ioc);
	kfree(ioc);

done:
	mutex_unlock(&st54spi->buf_lock);
	spi_dev_put(spi);
	pr_debug("st54spi compat_ioctl retval %d\n", retval);
	return retval;
}

static long st54spi_compat_ioctl(struct file *filp, unsigned int cmd,
				 unsigned long arg)
{
	if (_IOC_TYPE(cmd) == SPI_IOC_MAGIC &&
	    _IOC_NR(cmd) == _IOC_NR(SPI_IOC_MESSAGE(0)) &&
	    _IOC_DIR(cmd) == _IOC_WRITE)
		return st54spi_compat_ioc_message(filp, cmd, arg);

	return st54spi_ioctl(filp, cmd, (unsigned long)compat_ptr(arg));
}
#else
#define st54spi_compat_ioctl NULL
#endif /* CONFIG_COMPAT */

static int st54spi_open(struct inode *inode, struct file *filp)
{
	struct st54spi_data *st54spi;
	int status = -ENXIO;

	mutex_lock(&device_list_lock);

	list_for_each_entry (st54spi, &device_list, device_entry) {
		if (st54spi->devt == inode->i_rdev) {
			status = 0;
			break;
		}
	}

	if (status) {
		pr_debug("st54spi: nothing for minor %d\n",
			iminor(inode));
		goto err_find_dev;
	}

	/* Authorize only 1 process to open the device. */
	if (st54spi->users > 0) {
		dev_err(st54spi_log_dev(st54spi), "already open\n");
		mutex_unlock(&device_list_lock);
		return -EBUSY;
	}

	dev_dbg(st54spi_log_dev(st54spi), "st54spi: open\n");

	if (!st54spi->tx_buffer) {
		st54spi->tx_buffer = kmalloc(bufsiz, GFP_KERNEL);
		if (!st54spi->tx_buffer) {
			status = -ENOMEM;
			goto err_find_dev;
		}
	}

	if (!st54spi->rx_buffer) {
		st54spi->rx_buffer = kmalloc(bufsiz, GFP_KERNEL);
		if (!st54spi->rx_buffer) {
			status = -ENOMEM;
			goto err_alloc_rx_buf;
		}
	}

	if (!st54spi->scratch_buffer) {
		st54spi->scratch_buffer = kmalloc(bufsiz, GFP_KERNEL);
		if (!st54spi->scratch_buffer) {
			status = -ENOMEM;
			kfree(st54spi->rx_buffer);
			st54spi->rx_buffer = NULL;
			goto err_alloc_rx_buf;
		}
	}
	st54spi->users++;
	filp->private_data = st54spi;
	nonseekable_open(inode, filp);

	dev_dbg(st54spi_log_dev(st54spi), "st54spi: open - force power on\n");
	st54spi_power_on(st54spi);
	st54spi_power_on_for_comm(st54spi);
	mutex_unlock(&device_list_lock);
	return 0;

err_alloc_rx_buf:
	kfree(st54spi->tx_buffer);
	st54spi->tx_buffer = NULL;
err_find_dev:
	mutex_unlock(&device_list_lock);
	return status;
}

static int st54spi_release(struct inode *inode, struct file *filp)
{
	struct st54spi_data *st54spi;

	mutex_lock(&device_list_lock);
	st54spi = filp->private_data;
	filp->private_data = NULL;

	pr_debug("st54spi: release\n");

	/* last close? */
	st54spi->users--;
	if (!st54spi->users) {
		int dofree;

		pr_debug("st54spi: release - may allow power off\n");
		st54spi_power_off_for_comm(st54spi);
		if (!st54spi->sehal_needs_poweron)
			st54spi_power_off(st54spi);


		spin_lock_irq(&st54spi->spi_lock);
		if (st54spi->spi)
			st54spi->speed_hz = st54spi->spi->max_speed_hz;

		/* ... after we unbound from the underlying device? */
		dofree = ((st54spi->spi == NULL) &&
			  (st54spi->spi_reset == NULL));
		spin_unlock_irq(&st54spi->spi_lock);

		if (dofree) {
			kfree(st54spi->tx_buffer);
			kfree(st54spi->rx_buffer);
			kfree(st54spi->scratch_buffer);
			kfree(st54spi);
		}
	}
	mutex_unlock(&device_list_lock);

	return 0;
}

static const struct file_operations st54spi_fops = {
	.owner = THIS_MODULE,
	/*
	 * REVISIT switch to aio primitives, so that userspace
	 * gets more complete API coverage.  It'll simplify things
	 * too, except for the locking.
	 */
	.write = st54spi_write,
	.read = st54spi_read,
	.unlocked_ioctl = st54spi_ioctl,
	.compat_ioctl = st54spi_compat_ioctl,
	.open = st54spi_open,
	.release = st54spi_release,
	.llseek = noop_llseek,
};

/*-------------------------------------------------------------------------*/

/*
 * The main reason to have this class is to make mdev/udev create the
 * /dev/st54spi character device nodes exposing our userspace API.
 * It also simplifies memory management.
 */

static struct class *st54spi_class;

static const struct of_device_id st54spi_dt_ids[] = {
	{ .compatible = "st,st54spi" },
	{},
};
MODULE_DEVICE_TABLE(of, st54spi_dt_ids);

#ifdef CONFIG_ACPI

/* Placeholder SPI devices not to be used in production systems */
#define ST54SPI_ACPI_PLACEHOLDER 1

static const struct acpi_device_id st54spi_acpi_ids[] = {
	/*
	 * The ACPI SPT000* devices are only meant for development and
	 * testing. Systems used in production should have a proper ACPI
	 * description of the connected peripheral and they should also
	 * use a proper driver instead of poking directly to the SPI bus
	 */
	{ "SPT0001", ST54SPI_ACPI_PLACEHOLDER },
	{ "SPT0002", ST54SPI_ACPI_PLACEHOLDER },
	{ "SPT0003", ST54SPI_ACPI_PLACEHOLDER },
	{},
};
MODULE_DEVICE_TABLE(acpi, st54spi_acpi_ids);

static void st54spi_probe_acpi(struct spi_device *spi)
{
	const struct acpi_device_id *id;

	if (!has_acpi_companion(&spi->dev))
		return;

	id = acpi_match_device(st54spi_acpi_ids, &spi->dev);
	if (WARN_ON(!id))
		return;
}
#else
static inline void st54spi_probe_acpi(struct spi_device *spi)
{
}
#endif

/*-------------------------------------------------------------------------*/

static void st54spi_free_gpios(struct st54spi_data *data)
{
	if (data->gpio_owned & GPIO_OWNED_POWER)
		gpio_free(data->power_gpio);
	if (data->gpio_owned & GPIO_OWNED_CHIP)
		gpio_free(data->chip_en_gpio);
	data->gpio_owned = 0;
}

static int st54spi_parse_dt(struct st54spi_data *data)
{
	struct device_node *node;
	const char *mode;
	int chip, power, ret;

	node = of_find_compatible_node(NULL, NULL, "st,st54spi");
	if (!node)
		return 0;

	chip = of_get_named_gpio(node, "gpio-chip_en-std", 0);
	power = of_get_named_gpio(node, "gpio-power_nreset-std", 0);
	mode = of_get_property(node, "power_mode", NULL);
	if (!mode || !strcmp(mode, "ST54J") || !strcmp(mode, "ST54L"))
		data->power_gpio_mode = POWER_MODE_ST54J;
	else if (!strcmp(mode, "none"))
		data->power_gpio_mode = POWER_MODE_NONE;
	else
		data->power_gpio_mode = POWER_MODE_ST54H;
	of_node_put(node);

	/* Missing GPIO properties are optional. Preserve deferred probing. */
	if (chip < 0 && chip != -ENOENT && chip != -ENODATA)
		return chip;
	if (power < 0 && power != -ENOENT && power != -ENODATA)
		return power;
	if (chip >= 0) {
		ret = gpio_request(chip, "gpio-chip_en-std");
		if (ret)
			return ret;
		data->chip_en_gpio = chip;
		data->gpio_owned |= GPIO_OWNED_CHIP;
		ret = gpiod_direction_input(gpio_to_desc(chip));
		if (ret)
			goto free_gpios;
	}
	if (power >= 0) {
		ret = gpio_request(power, "gpio-power_nreset-std");
		if (ret)
			goto free_gpios;
		data->power_gpio = power;
		data->gpio_owned |= GPIO_OWNED_POWER;
		ret = gpiod_direction_output_raw(gpio_to_desc(power), 0);
		if (ret)
			goto free_gpios;
		gpiod_set_raw_value(gpio_to_desc(power), 0);
		data->power_off_time = ktime_get();
	}
	return 0;

free_gpios:
	st54spi_free_gpios(data);
	return ret;
}

static int st54spi_probe(struct spi_device *spi)
{
	struct st54spi_data *st54spi;
	struct device *dev;
	unsigned long minor;
	int status;

	st54spi_probe_acpi(spi);
	st54spi = kzalloc(sizeof(*st54spi), GFP_KERNEL);
	if (!st54spi)
		return -ENOMEM;

	st54spi->spi = spi;
	spin_lock_init(&st54spi->spi_lock);
	mutex_init(&st54spi->buf_lock);
	INIT_LIST_HEAD(&st54spi->device_entry);

	/* Acquire and configure GPIOs before exposing the character device. */
	status = st54spi_parse_dt(st54spi);
	if (status)
		goto free_data;

	/* The NX809J module requests a 20 us chip-select setup delay. */
	spi->cs_setup.value = 20;
	spi->cs_setup.unit = SPI_DELAY_UNIT_USECS;
	st54spi->speed_hz = spi->max_speed_hz;

	mutex_lock(&device_list_lock);
	minor = find_first_zero_bit(minors, N_SPI_MINORS);
	if (minor >= N_SPI_MINORS) {
		status = -ENODEV;
		goto unlock;
	}
	st54spi->devt = MKDEV(st54spi_major, minor);
	dev = device_create(st54spi_class, &spi->dev, st54spi->devt,
			    st54spi, "st54spi");
	status = PTR_ERR_OR_ZERO(dev);
	if (status)
		goto unlock;

	set_bit(minor, minors);
	spi_set_drvdata(spi, st54spi);
	list_add(&st54spi->device_entry, &device_list);
	mutex_unlock(&device_list_lock);
	return 0;

unlock:
	mutex_unlock(&device_list_lock);
	st54spi_free_gpios(st54spi);
free_data:
	kfree(st54spi);
	return status;
}

static void st54spi_remove(struct spi_device *spi)
{
	struct st54spi_data *st54spi = spi_get_drvdata(spi);
	bool free_data;

	/* Serialize removal with open, release and all I/O using GPIOs. */
	mutex_lock(&device_list_lock);
	mutex_lock(&st54spi->buf_lock);
	spin_lock_irq(&st54spi->spi_lock);
	st54spi->spi = NULL;
	st54spi->spi_reset = NULL;
	spin_unlock_irq(&st54spi->spi_lock);
	st54spi->comm_poweron = 0;
	st54spi->se_is_poweron = 0;
	st54spi_free_gpios(st54spi);
	spi_set_drvdata(spi, NULL);
	list_del(&st54spi->device_entry);
	device_destroy(st54spi_class, st54spi->devt);
	clear_bit(MINOR(st54spi->devt), minors);
	free_data = !st54spi->users;
	mutex_unlock(&st54spi->buf_lock);
	if (free_data) {
		kfree(st54spi->tx_buffer);
		kfree(st54spi->rx_buffer);
		kfree(st54spi->scratch_buffer);
		kfree(st54spi);
	}
	mutex_unlock(&device_list_lock);
}

static struct spi_driver st54spi_spi_driver = {
		.driver = {
			.name = "st54spi",
			.of_match_table = of_match_ptr(st54spi_dt_ids),
			.acpi_match_table = ACPI_PTR(st54spi_acpi_ids),
		},
		.probe = st54spi_probe,
		.remove = st54spi_remove,

		/* NOTE:  suspend/resume methods are not necessary here.
		 * We don't do anything except pass the requests to/from
		 * the underlying controller.  The refrigerator handles
		 * most issues; the controller driver handles the rest.
		 */
};

/*-------------------------------------------------------------------------*/

static int __init st54spi_init(void)
{
	int ret;
	pr_info("Loading st54spi driver\n");
	st54spi_major = __register_chrdev(0, 0, 256, "st54spi", &st54spi_fops);
	if (st54spi_major < 0)
		return st54spi_major;
	st54spi_class = class_create("st54spi");
	if (IS_ERR(st54spi_class)) {
		ret = PTR_ERR(st54spi_class);
		goto unregister_chrdev;
	}
	ret = spi_register_driver(&st54spi_spi_driver);
	if (!ret)
		return 0;
	class_destroy(st54spi_class);
unregister_chrdev:
	unregister_chrdev(st54spi_major, "st54spi");
	return ret;
}
module_init(st54spi_init);

static void __exit st54spi_exit(void)
{
	spi_unregister_driver(&st54spi_spi_driver);
	class_destroy(st54spi_class);
	unregister_chrdev(st54spi_major, "st54spi");
}
module_exit(st54spi_exit);

MODULE_AUTHOR("Andrea Paterniani, <a.paterniani@swapp-eng.it>");
MODULE_DESCRIPTION("User mode SPI device interface");
MODULE_LICENSE("GPL");
MODULE_ALIAS("spi:st54spi");
