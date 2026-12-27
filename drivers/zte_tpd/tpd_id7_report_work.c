void tpd_id7_report_work(struct work_struct *work)
{
  (void)work;
  edge_long_press_up(point_report_info[7].input, 7);
}
