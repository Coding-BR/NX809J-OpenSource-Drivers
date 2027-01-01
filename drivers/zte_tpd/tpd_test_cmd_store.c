int tpd_test_cmd_store(struct ztp_device *cdev)
{
	struct syna_tcm *tcm;
	const char *message = NULL;
	int result = 0;

	if (!cdev || !cdev->syna)
		return -EINVAL;

	tcm = cdev->syna;
	if (!tcm->hw_if)
		return -EINVAL;

	if (tcm->power_state == 1) {
		printk("\0016[info ] %s: enter\n", "tpd_test_cmd_store");
		result = syna_testing_pt01_zte(tcm);
		if (result < 0) {
			message = "\0013[error] %s: Fail to run test pt01";
		} else {
			result = syna_testing_pt05_zte(tcm);
			if (result < 0) {
				message = "\0013[error] %s: Fail to run test pt05";
			} else {
				result = syna_testing_pt0a_zte(tcm);
				if (result < 0)
					message = "\0013[error] %s: Fail to run test pt0a";
			}
		}
	} else {
		message = "\0013[error] %s: error, change set in suspend!";
	}

	if (message)
		printk(message, "tpd_test_cmd_store");

	syna_spi_hw_reset(tcm->hw_if);
	printk("\0016[info ] %s: end\n", "tpd_test_cmd_store");
	return result;
}
