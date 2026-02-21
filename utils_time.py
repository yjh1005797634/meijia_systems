"""
统一时间工具：所有“当前时间/日期”和“临期/过期”判断都走这里，避免时区和取值不一致。
"""
from datetime import datetime, date, time, timedelta


def get_now():
    """当前本地时间（用于预约结束时间比较、临期判断）"""
    return datetime.now()


def get_today():
    """当前本地日期"""
    return date.today()


def get_today_str():
    """当前日期字符串 YYYY-MM-DD，用于 SQL 比较"""
    return get_today().strftime("%Y-%m-%d")


def parse_date(s):
    """从 DB 读出的日期（可能是 str 或 date）转 date"""
    if s is None:
        return None
    if isinstance(s, date):
        return s
    return datetime.strptime(str(s)[:10], "%Y-%m-%d").date()


def parse_time(s):
    """从 DB 读出的时间字符串 HH:MM 转 time"""
    if not s:
        return None
    s = str(s).strip()
    if len(s) >= 5:
        return datetime.strptime(s[:5], "%H:%M").time()
    return None


def parse_appointment_end_datetime(appointment_date, end_time_str):
    """
    预约日期 + 结束时间 -> 结束时刻的 datetime（本地）。
    用于判断预约是否已过期（结束时刻 < now）。
    """
    d = parse_date(appointment_date)
    t = parse_time(end_time_str)
    if d is None or t is None:
        return None
    return datetime.combine(d, t)


def appointment_time_status(appointment_date, end_time_str):
    """
    根据当前时间判断预约状态，用于展示“已过期/今日/明日/临期”。
    返回: "past" | "today" | "tomorrow" | "upcoming"
    """
    end_dt = parse_appointment_end_datetime(appointment_date, end_time_str)
    if end_dt is None:
        return "upcoming"
    now = get_now()
    today = get_today()
    apt_date = parse_date(appointment_date)

    if end_dt < now:
        return "past"
    if apt_date == today:
        return "today"
    if apt_date == today + timedelta(days=1):
        return "tomorrow"
    if (apt_date - today).days <= 7:
        return "upcoming"  # 7 天内可视为临期
    return "upcoming"


def card_days_left(end_date_str):
    """卡项到期剩余天数。已过期返回负数，无到期日返回 None。"""
    if not end_date_str:
        return None
    end_date = parse_date(end_date_str)
    if end_date is None:
        return None
    return (end_date - get_today()).days
