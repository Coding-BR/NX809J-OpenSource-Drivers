void tpd_id0_report_work(struct work_struct *work)
{
  (void)work;
  edge_long_press_up(point_report_info[0].input, 0);
}
