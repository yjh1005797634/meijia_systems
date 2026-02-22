"""
预约排班模块
处理预约创建、查询、修改和防撞单逻辑
"""
import streamlit as st
import sqlite3
from datetime import datetime, timedelta, date
from database import get_db_connection
from login import get_user_id, get_user_role, require_role
from utils_time import get_now, get_today_str, parse_date, appointment_time_status, parse_appointment_end_datetime

def appointment_page():
    """预约管理主页面"""
    require_role(['admin', 'technician', 'customer'])
    
    role = get_user_role()
    user_id = get_user_id()
    
    st.title("📅 预约管理")
    st.markdown("---")
    
    # 根据角色显示不同功能
    if role == 'admin':
        tab1, tab2, tab3 = st.tabs(["创建预约", "预约列表", "技师管理"])
        with tab1:
            create_appointment_admin()
        with tab2:
            view_appointments_admin()
        with tab3:
            manage_technicians()
    elif role == 'technician':
        tab1, tab2 = st.tabs(["我的预约", "我的排班"])
        with tab1:
            view_appointments_technician(user_id)
        with tab2:
            view_schedule_technician(user_id)
    else:  # customer
        tab1, tab2 = st.tabs(["我要预约", "我的预约"])
        with tab1:
            create_appointment_customer(user_id)
        with tab2:
            view_appointments_customer(user_id)

def create_appointment_admin():
    """老板端：创建预约"""
    st.subheader("创建新预约")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取客户列表
    cursor.execute("SELECT id, name, phone FROM users WHERE role = 'customer'")
    customers = cursor.fetchall()
    customer_dict = {f"{c[1]} ({c[2]})": c[0] for c in customers}
    
    # 获取技师列表
    cursor.execute('''
        SELECT u.id, u.name FROM users u
        JOIN technicians t ON u.id = t.user_id
        WHERE t.status = 'active'
    ''')
    technicians = cursor.fetchall()
    technician_dict = {t[1]: t[0] for t in technicians}
    
    # 获取项目列表
    cursor.execute("SELECT id, name, type, price FROM services WHERE status = 'active'")
    services = cursor.fetchall()
    service_dict = {f"{s[1]} ({s[2]}) - ¥{s[3]}": s[0] for s in services}
    
    conn.close()
    
    with st.form("create_appointment_form"):
        col1, col2 = st.columns(2)
        with col1:
            customer_name = st.selectbox("选择客户", options=list(customer_dict.keys()))
            customer_id = customer_dict[customer_name]
        with col2:
            technician_name = st.selectbox("选择技师", options=list(technician_dict.keys()))
            technician_id = technician_dict[technician_name]
        
        service_name = st.selectbox("选择项目", options=list(service_dict.keys()))
        service_id = service_dict[service_name]
        
        col1, col2 = st.columns(2)
        with col1:
            appointment_date = st.date_input("预约日期", min_value=date.today())
        with col2:
            # 获取技师的可用时间段
            available_times = get_available_time_slots(technician_id, appointment_date, service_id)
            start_time = st.selectbox("开始时间", options=available_times)
        
        notes = st.text_area("备注（可选）")
        
        submit = st.form_submit_button("创建预约", use_container_width=True)
        
        if submit:
            if not available_times:
                st.error("❌ 该日期没有可用时间段！")
            elif start_time not in available_times:
                st.error("❌ 该时段已被预约，请选择其他时间！")
            else:
                # 计算结束时间
                cursor = get_db_connection().cursor()
                cursor.execute("SELECT duration FROM services WHERE id = ?", (service_id,))
                duration = cursor.fetchone()[0]
                start_hour = int(start_time.split(':')[0])
                start_min = int(start_time.split(':')[1])
                end_time_obj = datetime.combine(appointment_date, datetime.min.time().replace(hour=start_hour, minute=start_min)) + timedelta(minutes=duration)
                end_time = end_time_obj.strftime("%H:%M")
                
                # 创建预约
                create_appointment_db(customer_id, technician_id, service_id, appointment_date, start_time, end_time, notes)
                st.success("✅ 预约成功，已发送提醒（后期对接短信接口）")
                st.rerun()

def create_appointment_customer(customer_id):
    """客户端：创建预约"""
    st.subheader("我要预约")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取技师列表
    cursor.execute('''
        SELECT u.id, u.name FROM users u
        JOIN technicians t ON u.id = t.user_id
        WHERE t.status = 'active'
    ''')
    technicians = cursor.fetchall()
    technician_dict = {t[1]: t[0] for t in technicians}
    
    # 获取项目列表
    cursor.execute("SELECT id, name, type, price FROM services WHERE status = 'active'")
    services = cursor.fetchall()
    service_dict = {f"{s[1]} ({s[2]}) - ¥{s[3]}": s[0] for s in services}
    
    conn.close()
    
    with st.form("create_appointment_customer_form"):
        technician_name = st.selectbox("选择技师", options=list(technician_dict.keys()))
        technician_id = technician_dict[technician_name]
        
        service_name = st.selectbox("选择项目", options=list(service_dict.keys()))
        service_id = service_dict[service_name]
        
        col1, col2 = st.columns(2)
        with col1:
            appointment_date = st.date_input("预约日期", min_value=date.today())
        with col2:
            available_times = get_available_time_slots(technician_id, appointment_date, service_id)
            start_time = st.selectbox("开始时间", options=available_times if available_times else ["无可用时段"])
        
        notes = st.text_area("备注（可选）")
        
        submit = st.form_submit_button("提交预约", use_container_width=True)
        
        if submit:
            if not available_times:
                st.error("❌ 该日期没有可用时间段！")
            elif start_time not in available_times:
                st.error("❌ 该时段已被预约，请选择其他时间/技师！")
            else:
                # 计算结束时间
                cursor = get_db_connection().cursor()
                cursor.execute("SELECT duration FROM services WHERE id = ?", (service_id,))
                duration = cursor.fetchone()[0]
                start_hour = int(start_time.split(':')[0])
                start_min = int(start_time.split(':')[1])
                end_time_obj = datetime.combine(appointment_date, datetime.min.time().replace(hour=start_hour, minute=start_min)) + timedelta(minutes=duration)
                end_time = end_time_obj.strftime("%H:%M")
                
                create_appointment_db(customer_id, technician_id, service_id, appointment_date, start_time, end_time, notes)
                st.success("✅ 预约成功，已发送提醒（后期对接短信接口）")
                st.rerun()

def get_available_time_slots(technician_id, appointment_date, service_id):
    """获取技师的可用时间段（60分钟粒度，09:00-21:00）"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取技师工作时间
    cursor.execute('''
        SELECT work_start_time, work_end_time, max_appointments_per_day
        FROM technicians WHERE user_id = ?
    ''', (technician_id,))
    tech_info = cursor.fetchone()
    
    if not tech_info:
        return []
    
    work_start = tech_info[0]  # '09:00'
    work_end = tech_info[1]     # '18:00'
    max_appointments = tech_info[2]
    
    # 获取项目时长
    cursor.execute("SELECT duration FROM services WHERE id = ?", (service_id,))
    duration = cursor.fetchone()[0]
    
    # 生成所有时间段（60分钟粒度）
    start_hour = int(work_start.split(':')[0])
    end_hour = int(work_end.split(':')[0])
    all_slots = []
    
    for hour in range(start_hour, end_hour):
        slot = f"{hour:02d}:00"
        all_slots.append(slot)
    
    # 获取该日期已预约的时段
    cursor.execute('''
        SELECT start_time, end_time FROM appointments
        WHERE technician_id = ? AND appointment_date = ? AND status != '已取消'
    ''', (technician_id, appointment_date))
    booked_slots = cursor.fetchall()
    
    # 获取该日期已预约数量
    cursor.execute('''
        SELECT COUNT(*) FROM appointments
        WHERE technician_id = ? AND appointment_date = ? AND status != '已取消'
    ''', (technician_id, appointment_date))
    booked_count = cursor.fetchone()[0]
    
    conn.close()
    
    # 检查是否超过最大预约数
    if booked_count >= max_appointments:
        return []
    
    # 过滤掉已预约的时段
    available_slots = []
    for slot in all_slots:
        slot_start = datetime.strptime(slot, "%H:%M").time()
        slot_end = (datetime.combine(date.today(), slot_start) + timedelta(minutes=duration)).time()
        
        is_available = True
        for booked_start_str, booked_end_str in booked_slots:
            booked_start = datetime.strptime(booked_start_str, "%H:%M").time()
            booked_end = datetime.strptime(booked_end_str, "%H:%M").time()
            
            # 检查时间冲突
            if not (slot_end <= booked_start or slot_start >= booked_end):
                is_available = False
                break
        
        if is_available:
            available_slots.append(slot)
    
    return available_slots

def create_appointment_db(customer_id, technician_id, service_id, appointment_date, start_time, end_time, notes):
    """在数据库中创建预约"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO appointments (customer_id, technician_id, service_id, appointment_date, start_time, end_time, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (customer_id, technician_id, service_id, appointment_date, start_time, end_time, notes))
    
    conn.commit()
    conn.close()

def view_appointments_admin():
    """老板端：查看所有预约"""
    st.subheader("预约列表")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 自动处理过期未到客户
    auto_handle_overdue_appointments()
    
    # 显示当前时间（实时更新）
    import time
    current_time = st.empty()
    with current_time.container():
        st.write(f"🕒 当前时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 筛选条件
    col1, col2, col3 = st.columns(3)
    with col1:
        filter_date = st.date_input("筛选日期", value=None)
    with col2:
        filter_status = st.selectbox("筛选状态", options=["全部", "待到店", "已到店", "已取消", "爽约"])
    with col3:
        cursor.execute("SELECT id, name FROM users WHERE role = 'technician'")
        technicians = cursor.fetchall()
        tech_options = ["全部"] + [f"{t[1]}" for t in technicians]
        filter_tech = st.selectbox("筛选技师", options=tech_options)
    
    # 构建查询
    query = '''
        SELECT a.id, c.name, c.phone, t.name, s.name, s.type, a.appointment_date, 
               a.start_time, a.end_time, a.status, a.notes
        FROM appointments a
        JOIN users c ON a.customer_id = c.id
        JOIN users t ON a.technician_id = t.id
        JOIN services s ON a.service_id = s.id
        WHERE 1=1
    '''
    params = []
    
    if filter_date:
        query += " AND a.appointment_date = ?"
        params.append(filter_date)
    
    if filter_status != "全部":
        query += " AND a.status = ?"
        params.append(filter_status)
    
    if filter_tech != "全部":
        tech_name = filter_tech
        query += " AND t.name = ?"
        params.append(tech_name)
    
    query += " ORDER BY a.appointment_date DESC, a.start_time DESC"
    
    cursor.execute(query, params)
    appointments = cursor.fetchall()
    
    conn.close()
    
    if not appointments:
        st.info("暂无预约记录")
        return
    
    # 已过期/临期提醒（按当前时间戳）
    overdue = [a for a in appointments if a[9] not in ("已取消", "爽约") and appointment_time_status(a[6], a[8]) == "past"]
    if overdue:
        st.error(f"⚠️ 有 {len(overdue)} 个预约已过期（结束时间已过），请核对到店状态。")
    
    # 临期预约提醒（7天内）
    upcoming = [a for a in appointments if a[9] not in ("已取消", "爽约") and appointment_time_status(a[6], a[8]) == "upcoming"]
    if upcoming:
        st.info(f"💡 有 {len(upcoming)} 个预约将在7天内到期，请提前准备。")
    
    # 显示预约列表
    for apt in appointments:
        time_key = appointment_time_status(apt[6], apt[8])
        badge = _appointment_badge(time_key)
        title = f"{badge} | 📅 {apt[6]} {apt[7]}-{apt[8]} | {apt[4]} ({apt[5]}) | {apt[3]} | {apt[9]}"
        with st.expander(title):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**客户：** {apt[1]} ({apt[2]})")
                st.write(f"**技师：** {apt[3]}")
                st.write(f"**项目：** {apt[4]} ({apt[5]})")
            with col2:
                st.write(f"**日期：** {apt[6]}")
                st.write(f"**时间：** {apt[7]} - {apt[8]}")
                st.write(f"**状态：** {apt[9]}")
                if apt[10]:
                    st.write(f"**备注：** {apt[10]}")
            
            # 修改状态
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("待到店", key=f"status_pending_{apt[0]}"):
                    update_appointment_status(apt[0], "待到店")
            with col2:
                if st.button("已到店", key=f"status_arrived_{apt[0]}"):
                    update_appointment_status(apt[0], "已到店")
            with col3:
                if st.button("已取消", key=f"status_cancelled_{apt[0]}"):
                    update_appointment_status(apt[0], "已取消")
            
            # 爽约处理
            with st.expander("标记爽约", expanded=False):
                no_show_remark = st.text_input("爽约备注", placeholder="如：临时有事", key=f"no_show_remark_{apt[0]}")
                if st.button("确认标记爽约", key=f"confirm_no_show_{apt[0]}"):
                    update_appointment_status(apt[0], "爽约", no_show_remark)

def view_appointments_technician(technician_id):
    """技师端：查看自己的预约"""
    st.subheader("我的预约")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 筛选条件
    col1, col2 = st.columns(2)
    with col1:
        filter_date = st.date_input("筛选日期", value=None)
    with col2:
        filter_status = st.selectbox("筛选状态", options=["全部", "待到店", "已到店", "已取消", "爽约"])
    
    query = '''
        SELECT a.id, c.name, c.phone, s.name, s.type, a.appointment_date, 
               a.start_time, a.end_time, a.status, a.notes
        FROM appointments a
        JOIN users c ON a.customer_id = c.id
        JOIN services s ON a.service_id = s.id
        WHERE a.technician_id = ?
    '''
    params = [technician_id]
    
    if filter_date:
        query += " AND a.appointment_date = ?"
        params.append(filter_date)
    
    if filter_status != "全部":
        query += " AND a.status = ?"
        params.append(filter_status)
    
    query += " ORDER BY a.appointment_date DESC, a.start_time DESC"
    
    cursor.execute(query, params)
    appointments = cursor.fetchall()
    
    conn.close()
    
    if not appointments:
        st.info("暂无预约记录")
        return
    
    # 临期预约提醒（7天内）
    upcoming = [a for a in appointments if a[8] not in ("已取消", "爽约") and appointment_time_status(a[5], a[7]) == "upcoming"]
    if upcoming:
        st.info(f"💡 您有 {len(upcoming)} 个预约将在7天内到期，请提前准备。")
    
    # 明日预约提醒
    tomorrow_appointments = [a for a in appointments if a[8] not in ("已取消", "爽约") and appointment_time_status(a[5], a[7]) == "tomorrow"]
    if tomorrow_appointments:
        st.info(f"⏰ 您有 {len(tomorrow_appointments)} 个预约安排在明天，请留意时间。")
    
    # 临期预约提醒（7天内）
    upcoming = [a for a in appointments if a[8] not in ("已取消", "爽约") and appointment_time_status(a[5], a[7]) == "upcoming"]
    if upcoming:
        st.info(f"💡 您有 {len(upcoming)} 个预约将在7天内到期，请提前准备。")
    
    # 明日预约提醒
    tomorrow_appointments = [a for a in appointments if a[8] not in ("已取消", "爽约") and appointment_time_status(a[5], a[7]) == "tomorrow"]
    if tomorrow_appointments:
        st.info(f"⏰ 您有 {len(tomorrow_appointments)} 个预约安排在明天，请留意时间。")
    
    for apt in appointments:
        with st.expander(f"📅 {apt[5]} {apt[6]}-{apt[7]} | {apt[3]} ({apt[4]}) | {apt[8]}"):
            st.write(f"**客户：** {apt[1]} ({apt[2]})")
            st.write(f"**项目：** {apt[3]} ({apt[4]})")
            st.write(f"**日期时间：** {apt[5]} {apt[6]}-{apt[7]}")
            st.write(f"**状态：** {apt[8]}")
            if apt[9]:
                st.write(f"**备注：** {apt[9]}")
            
            # 修改状态
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("待到店", key=f"tech_status_pending_{apt[0]}"):
                    update_appointment_status(apt[0], "待到店")
            with col2:
                if st.button("已到店", key=f"tech_status_arrived_{apt[0]}"):
                    update_appointment_status(apt[0], "已到店")
            with col3:
                if st.button("已取消", key=f"tech_status_cancelled_{apt[0]}"):
                    update_appointment_status(apt[0], "已取消")
            
            # 爽约处理
            with st.expander("标记爽约", expanded=False):
                no_show_remark = st.text_input("爽约备注", placeholder="如：临时有事", key=f"tech_no_show_remark_{apt[0]}")
                if st.button("确认标记爽约", key=f"tech_confirm_no_show_{apt[0]}"):
                    update_appointment_status(apt[0], "爽约", no_show_remark)

def _appointment_badge(status_key):
    """返回预约时间状态对应的展示标签"""
    if status_key == "past":
        return "🔴 已过期"
    if status_key == "today":
        return "🟢 今日"
    if status_key == "tomorrow":
        return "🟡 明日"
    return "🟢 临期"


def view_appointments_customer(customer_id):
    """客户端：查看自己的预约（含已过期/临期提醒）"""
    st.subheader("我的预约")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT a.id, t.name, s.name, s.type, a.appointment_date, 
               a.start_time, a.end_time, a.status, a.notes
        FROM appointments a
        JOIN users t ON a.technician_id = t.id
        JOIN services s ON a.service_id = s.id
        WHERE a.customer_id = ?
        ORDER BY a.appointment_date DESC, a.start_time DESC
    ''', (customer_id,))
    
    appointments = cursor.fetchall()
    conn.close()
    
    if not appointments:
        st.info("暂无预约记录")
        return
    
    # 顶部：已过期与临期提醒（基于当前时间戳）
    overdue = []
    upcoming = []
    for apt in appointments:
        if apt[7] in ("已取消", "爽约"):
            continue
        key = appointment_time_status(apt[4], apt[6])
        if key == "past":
            overdue.append(apt)
        elif key in ("today", "tomorrow", "upcoming"):
            upcoming.append(apt)
    if overdue:
        st.error(f"⚠️ 您有 {len(overdue)} 个预约已过期（预约结束时间已过），请及时到店或联系门店。")
    if upcoming and (any(appointment_time_status(a[4], a[6]) == "tomorrow" for a in upcoming) or
                    any(appointment_time_status(a[4], a[6]) == "today" for a in upcoming)):
        st.info("💡 您有今日或明日的预约，请留意到店时间。")
    
    for apt in appointments:
        time_key = appointment_time_status(apt[4], apt[6])
        badge = _appointment_badge(time_key)
        title = f"{badge} | 📅 {apt[4]} {apt[5]}-{apt[6]} | {apt[2]} ({apt[3]}) | {apt[7]}"
        with st.expander(title):
            st.write(f"**技师：** {apt[1]}")
            st.write(f"**项目：** {apt[2]} ({apt[3]})")
            st.write(f"**日期时间：** {apt[4]} {apt[5]}-{apt[6]}")
            st.write(f"**状态：** {apt[7]}")
            if apt[8]:
                st.write(f"**备注：** {apt[8]}")

def view_schedule_technician(technician_id):
    """技师端：查看自己的排班"""
    st.subheader("我的排班")
    
    selected_date = st.date_input("选择日期", value=date.today())
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT a.start_time, a.end_time, c.name, s.name, a.status
        FROM appointments a
        JOIN users c ON a.customer_id = c.id
        JOIN services s ON a.service_id = s.id
        WHERE a.technician_id = ? AND a.appointment_date = ? AND a.status != '已取消'
        ORDER BY a.start_time
    ''', (technician_id, selected_date))
    
    appointments = cursor.fetchall()
    conn.close()
    
    if not appointments:
        st.info(f"{selected_date} 暂无排班")
        return
    
    st.write(f"**{selected_date} 排班表**")
    for apt in appointments:
        st.write(f"⏰ {apt[0]}-{apt[1]} | 👤 {apt[2]} | 💅 {apt[3]} | 📊 {apt[4]}")

def update_appointment_status(appointment_id, status, no_show_remark=None):
    """更新预约状态"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if status == '爽约':
        cursor.execute('''
            UPDATE appointments SET status = ?, no_show_remark = ? WHERE id = ?
        ''', (status, no_show_remark, appointment_id))
    else:
        cursor.execute('''
            UPDATE appointments SET status = ? WHERE id = ?
        ''', (status, appointment_id))
    
    conn.commit()
    conn.close()
    st.success(f"✅ 状态已更新为：{status}")
    st.rerun()

def get_no_show_count(customer_identifier):
    """获取客户的爽约次数"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT COUNT(*) FROM appointments
        WHERE customer_identifier = ? AND status = '爽约'
    ''', (customer_identifier,))
    
    count = cursor.fetchone()[0]
    conn.close()
    return count

def get_no_show_label(count):
    """根据爽约次数获取爽约标签"""
    if count == 0:
        return ""
    elif count == 1:
        return "爽约1次"
    else:
        return "爽约2次+"

def get_no_show_report(start_date=None, end_date=None):
    """获取爽约分析报表数据"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 计算总预约数
    total_query = '''
        SELECT COUNT(*) FROM appointments
        WHERE 1=1
    '''
    params = []
    
    if start_date:
        total_query += " AND appointment_date >= ?"
        params.append(start_date)
    if end_date:
        total_query += " AND appointment_date <= ?"
        params.append(end_date)
    
    cursor.execute(total_query, params)
    total_appointments = cursor.fetchone()[0]
    
    # 计算爽约数
    no_show_query = '''
        SELECT COUNT(*) FROM appointments
        WHERE status = '爽约'
    '''
    if start_date:
        no_show_query += " AND appointment_date >= ?"
        params.append(start_date)
    if end_date:
        no_show_query += " AND appointment_date <= ?"
        params.append(end_date)
    
    cursor.execute(no_show_query, params)
    no_show_count = cursor.fetchone()[0]
    
    # 计算爽约率
    no_show_rate = (no_show_count / total_appointments * 100) if total_appointments > 0 else 0
    
    # 获取爽约排行榜
    rank_query = '''
        SELECT customer_identifier, COUNT(*) as no_show_count
        FROM appointments
        WHERE status = '爽约'
    '''
    if start_date:
        rank_query += " AND appointment_date >= ?"
        params.append(start_date)
    if end_date:
        rank_query += " AND appointment_date <= ?"
        params.append(end_date)
    
    rank_query += " GROUP BY customer_identifier ORDER BY no_show_count DESC LIMIT 5"
    
    cursor.execute(rank_query, params)
    no_show_rank = cursor.fetchall()
    
    conn.close()
    
    return {
        "total_appointments": total_appointments,
        "no_show_count": no_show_count,
        "no_show_rate": no_show_rate,
        "no_show_rank": no_show_rank
    }


def auto_handle_overdue_appointments():
    """自动处理过期未到的预约（结束时间已过且状态为待到店的预约标记为爽约）"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取当前时间
    now = datetime.now()
    
    # 查找过期未到的预约
    cursor.execute('''
        SELECT id, appointment_date, end_time FROM appointments
        WHERE status = '待到店'
    ''')
    appointments = cursor.fetchall()
    
    updated_count = 0
    for apt in appointments:
        apt_id, apt_date, end_time = apt
        # 构建结束时间的datetime对象
        end_dt = parse_appointment_end_datetime(apt_date, end_time)
        if end_dt and end_dt < now:
            # 标记为爽约
            cursor.execute('''
                UPDATE appointments SET status = '爽约' WHERE id = ?
            ''', (apt_id,))
            updated_count += 1
    
    if updated_count > 0:
        conn.commit()
        # 只在有更新时显示提醒
        st.warning(f"⚙️ 系统已自动将 {updated_count} 个过期未到的预约标记为爽约。")
    
    conn.close()

def clean_overdue_appointments():
    """清理过期预约（结束时间已过且状态为已取消或爽约的预约）"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取当前时间
    now = datetime.now()
    
    # 查找过期的预约（结束时间已过且状态为已取消或爽约）
    cursor.execute('''
        SELECT id, appointment_date, end_time, status FROM appointments
    ''')
    appointments = cursor.fetchall()
    
    deleted_count = 0
    for apt in appointments:
        apt_id, apt_date, end_time, status = apt
        # 构建结束时间的datetime对象
        end_dt = parse_appointment_end_datetime(apt_date, end_time)
        if end_dt and end_dt < now and status in ('已取消', '爽约'):
            # 删除过期预约
            cursor.execute('''
                DELETE FROM appointments WHERE id = ?
            ''', (apt_id,))
            deleted_count += 1
    
    if deleted_count > 0:
        conn.commit()
        st.success(f"✅ 系统已自动清理 {deleted_count} 个过期预约。")
    
    conn.close()


def manage_technicians():
    """老板端：管理技师"""
    st.subheader("技师管理")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 添加新技师
    with st.expander("➕ 添加新技师"):
        with st.form("add_technician_form"):
            username = st.text_input("用户名")
            password = st.text_input("密码", type="password")
            name = st.text_input("姓名")
            phone = st.text_input("电话")
            col1, col2 = st.columns(2)
            with col1:
                work_start = st.text_input("上班时间", value="09:00")
            with col2:
                work_end = st.text_input("下班时间", value="18:00")
            max_appointments = st.number_input("每天最大预约数", min_value=1, max_value=20, value=8)
            
            if st.form_submit_button("添加技师"):
                try:
                    # 创建用户
                    cursor.execute('''
                        INSERT INTO users (username, password, role, name, phone)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (username, password, 'technician', name, phone))
                    user_id = cursor.lastrowid
                    
                    # 创建技师信息
                    cursor.execute('''
                        INSERT INTO technicians (user_id, work_start_time, work_end_time, max_appointments_per_day)
                        VALUES (?, ?, ?, ?)
                    ''', (user_id, work_start, work_end, max_appointments))
                    
                    conn.commit()
                    st.success("✅ 技师添加成功！")
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("❌ 用户名已存在！")
    
    # 技师列表
    st.subheader("技师列表")
    cursor.execute('''
        SELECT u.id, u.name, u.phone, t.work_start_time, t.work_end_time, 
               t.max_appointments_per_day, t.status
        FROM users u
        JOIN technicians t ON u.id = t.user_id
    ''')
    technicians = cursor.fetchall()
    
    for tech in technicians:
        with st.expander(f"👤 {tech[1]} ({tech[2]})"):
            st.write(f"**工作时间：** {tech[3]} - {tech[4]}")
            st.write(f"**每天最大预约数：** {tech[5]}")
            st.write(f"**状态：** {tech[6]}")
            
            if st.button("删除技师", key=f"delete_tech_{tech[0]}"):
                cursor.execute("DELETE FROM technicians WHERE user_id = ?", (tech[0],))
                cursor.execute("DELETE FROM users WHERE id = ?", (tech[0],))
                conn.commit()
                st.success("✅ 技师已删除")
                st.rerun()
    
    conn.close()