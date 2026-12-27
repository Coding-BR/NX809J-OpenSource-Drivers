void tpd_id8_report_work(struct work_struct *work)
{
  (void)work;
  edge_long_press_up(point_report_info[8].input, 8);
}
