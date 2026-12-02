from datetime import date, timedelta


def build_series(stats, start: date, days: int) -> tuple[list[str], list[int], list[int]]:
    """把按天聚合记录补齐为连续日期序列，避免图表断点。"""
    mapping = {item.stat_date: item for item in stats}
    labels: list[str] = []
    queries: list[int] = []
    scans: list[int] = []
    for index in range(days):
        current = start + timedelta(days=index)
        record = mapping.get(current)
        labels.append(current.strftime("%m/%d"))
        queries.append(record.query_count if record else 0)
        scans.append(record.scan_count if record else 0)
    return labels, queries, scans
