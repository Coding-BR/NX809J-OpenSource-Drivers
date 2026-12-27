void tpd_id5_report_work(struct work_struct *work)
{
  (void)work;
  edge_long_press_up(point_report_info[5].input, 5);
}
