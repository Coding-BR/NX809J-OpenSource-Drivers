void tpd_id6_report_work(struct work_struct *work)
{
  (void)work;
  edge_long_press_up(point_report_info[6].input, 6);
}
