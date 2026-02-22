"""
美甲美睫店预约管理SaaS系统 - 主应用入口
优化版：延迟导入提升启动速度
"""
import streamlit as st

# 页面配置
st.set_page_config(
    page_title="美甲美睫预约管理系统",
    page_icon="💅",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 自定义CSS样式（浅粉色主题）
st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #ffeef5 0%, #fff5f8 100%);
    }
    .stButton>button {
        background-color: #ff9ec0;
        color: white;
        border-radius: 20px;
        padding: 0.5rem 2rem;
        font-weight: bold;
        border: none;
        width: 100%;
    }
    .stButton>button:hover {
        background-color: #ff7ba8;
        color: white;
    }
    .stTextInput>div>div>input {
        border-radius: 10px;
        border: 2px solid #ffb3d1;
    }
    .stSelectbox>div>div>select {
        border-radius: 10px;
        border: 2px solid #ffb3d1;
    }
    .stDateInput>div>div>input {
        border-radius: 10px;
        border: 2px solid #ffb3d1;
    }
    .stTextArea>div>div>textarea {
        border-radius: 10px;
        border: 2px solid #ffb3d1;
    }
    .stNumberInput>div>div>input {
        border-radius: 10px;
        border: 2px solid #ffb3d1;
    }
    h1 {
        color: #ff6b9d;
    }
    h2 {
        color: #ff7ba8;
    }
    h3 {
        color: #ff8fb3;
    }
    .stMetric {
        background-color: #fff5f8;
        padding: 1rem;
        border-radius: 10px;
        border: 2px solid #ffb3d1;
    }
    /* 隐藏Streamlit默认的Deploy按钮 */
    .stDeployButton {
        display: none;
    }
</style>
""", unsafe_allow_html=True)

# 延迟导入模块，提升启动速度
def lazy_import():
    """延迟导入模块，提升启动速度"""
    global init_database, check_login, login_page, logout, get_user_role
    global appointment, customer, card, report
    
    from database import init_database
    from login import check_login, login_page, logout, get_user_role
    import appointment
    import customer
    import card
    import report

# 初始化数据库
if 'db_initialized' not in st.session_state:
    # 先导入数据库模块
    from database import init_database
    init_database()
    st.session_state.db_initialized = True

def home_page():
    """首页总览"""
    st.title("🏠 首页总览")
    st.markdown("---")
    
    # 自动处理过期预约
    from appointment import auto_handle_overdue_appointments, clean_overdue_appointments
    auto_handle_overdue_appointments()
    clean_overdue_appointments()
    
    role = get_user_role()
    user_id = st.session_state.user_id
    
    if role == 'admin':
        # 老板端首页：显示关键指标
        import sqlite3
        from datetime import date, timedelta
        from database import get_db_connection
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 今日预约数
        cursor.execute('''
            SELECT COUNT(*) FROM appointments
            WHERE appointment_date = ? AND status != '已取消'
        ''', (date.today(),))
        today_appointments = cursor.fetchone()[0]
        
        # 今日营收
        cursor.execute('''
            SELECT COALESCE(SUM(amount), 0) FROM transactions
            WHERE DATE(transaction_date) = ?
        ''', (date.today(),))
        today_revenue = cursor.fetchone()[0]
        
        # 待处理预约
        cursor.execute('''
            SELECT COUNT(*) FROM appointments
            WHERE status = '待到店' AND appointment_date >= ?
        ''', (date.today(),))
        pending_appointments = cursor.fetchone()[0]
        
        # 总客户数
        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'customer'")
        total_customers = cursor.fetchone()[0]
        
        # 活跃技师数
        cursor.execute('''
            SELECT COUNT(*) FROM technicians WHERE status = 'active'
        ''')
        active_technicians = cursor.fetchone()[0]
        
        conn.close()
        
        # 显示关键指标
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("今日预约", today_appointments)
        with col2:
            st.metric("今日营收", f"¥{today_revenue:.2f}")
        with col3:
            st.metric("待处理预约", pending_appointments)
        with col4:
            st.metric("总客户数", total_customers)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("活跃技师", active_technicians)
        
        # 今日预约列表
        st.subheader("📅 今日预约")
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT c.name, t.name, s.name, a.start_time, a.end_time, a.status
            FROM appointments a
            JOIN users c ON a.customer_id = c.id
            JOIN users t ON a.technician_id = t.id
            JOIN services s ON a.service_id = s.id
            WHERE a.appointment_date = ? AND a.status != '已取消'
            ORDER BY a.start_time
        ''', (date.today(),))
        
        today_apts = cursor.fetchall()
        conn.close()
        
        if today_apts:
            for apt in today_apts:
                st.write(f"⏰ {apt[3]}-{apt[4]} | 👤 {apt[0]} | 💅 {apt[2]} | 👨‍💼 {apt[1]} | 📊 {apt[5]}")
        else:
            st.info("今日暂无预约")
        
        # 到期提醒（卡项到期前7天）
        st.subheader("⚠️ 到期提醒")
        from card import view_expiring_cards
        view_expiring_cards()
        
        # 临期预约提醒
        st.subheader("📅 临期预约提醒")
        import sqlite3
        from datetime import date, timedelta
        from database import get_db_connection
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 获取7天内的预约
        seven_days_later = date.today() + timedelta(days=7)
        cursor.execute('''
            SELECT COUNT(*) FROM appointments
            WHERE appointment_date BETWEEN ? AND ?
            AND status != '已取消'
            AND status != '爽约'
        ''', (date.today(), seven_days_later))
        upcoming_count = cursor.fetchone()[0]
        
        if upcoming_count > 0:
            st.info(f"💡 未来7天内有 {upcoming_count} 个预约，请提前安排。")
            
            # 显示具体预约信息
            cursor.execute('''
                SELECT c.name, t.name, s.name, a.appointment_date, a.start_time, a.status
                FROM appointments a
                JOIN users c ON a.customer_id = c.id
                JOIN users t ON a.technician_id = t.id
                JOIN services s ON a.service_id = s.id
                WHERE a.appointment_date BETWEEN ? AND ?
                AND a.status != '已取消'
                AND a.status != '爽约'
                ORDER BY a.appointment_date, a.start_time
                LIMIT 5
            ''', (date.today(), seven_days_later))
            upcoming_appointments = cursor.fetchall()
            
            if upcoming_appointments:
                st.write("近期预约：")
                for apt in upcoming_appointments:
                    st.write(f"⏰ {apt[3]} {apt[4]} | 👤 {apt[0]} | 💅 {apt[2]} | 👨‍💼 {apt[1]} | 📊 {apt[5]}")
        else:
            st.success("🎉 未来7天内暂无预约")
        
        conn.close()
        
    elif role == 'technician':
        # 技师端首页：显示今日排班
        st.subheader("📅 今日排班")
        appointment.view_schedule_technician(user_id)
        
        # 临期预约提醒
        st.subheader("⚠️ 临期预约提醒")
        import sqlite3
        from datetime import date, timedelta
        from database import get_db_connection
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 获取7天内的预约
        seven_days_later = date.today() + timedelta(days=7)
        cursor.execute('''
            SELECT COUNT(*) FROM appointments
            WHERE technician_id = ?
            AND appointment_date BETWEEN ? AND ?
            AND status != '已取消'
            AND status != '爽约'
        ''', (user_id, date.today(), seven_days_later))
        upcoming_count = cursor.fetchone()[0]
        
        if upcoming_count > 0:
            st.info(f"💡 未来7天内您有 {upcoming_count} 个预约，请提前准备。")
            
            # 显示具体预约信息
            cursor.execute('''
                SELECT c.name, s.name, a.appointment_date, a.start_time, a.status
                FROM appointments a
                JOIN users c ON a.customer_id = c.id
                JOIN services s ON a.service_id = s.id
                WHERE a.technician_id = ?
                AND a.appointment_date BETWEEN ? AND ?
                AND a.status != '已取消'
                AND a.status != '爽约'
                ORDER BY a.appointment_date, a.start_time
                LIMIT 5
            ''', (user_id, date.today(), seven_days_later))
            upcoming_appointments = cursor.fetchall()
            
            if upcoming_appointments:
                st.write("近期预约：")
                for apt in upcoming_appointments:
                    st.write(f"⏰ {apt[2]} {apt[3]} | 👤 {apt[0]} | 💅 {apt[1]} | 📊 {apt[4]}")
        else:
            st.success("🎉 未来7天内您暂无预约")
        
        conn.close()
        
    else:  # customer
        # 客户端首页：显示我的预约和卡项
        st.subheader("📅 我的预约")
        # 预约列表函数在预约模块里
        appointment.view_appointments_customer(user_id)
        
        # 临期预约提醒
        st.subheader("⚠️ 临期预约提醒")
        import sqlite3
        from datetime import date, timedelta
        from database import get_db_connection
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 获取7天内的预约
        seven_days_later = date.today() + timedelta(days=7)
        cursor.execute('''
            SELECT COUNT(*) FROM appointments
            WHERE customer_id = ?
            AND appointment_date BETWEEN ? AND ?
            AND status != '已取消'
            AND status != '爽约'
        ''', (user_id, date.today(), seven_days_later))
        upcoming_count = cursor.fetchone()[0]
        
        if upcoming_count > 0:
            st.info(f"💡 未来7天内您有 {upcoming_count} 个预约，请按时到店。")
            
            # 显示具体预约信息
            cursor.execute('''
                SELECT t.name, s.name, a.appointment_date, a.start_time, a.status
                FROM appointments a
                JOIN users t ON a.technician_id = t.id
                JOIN services s ON a.service_id = s.id
                WHERE a.customer_id = ?
                AND a.appointment_date BETWEEN ? AND ?
                AND a.status != '已取消'
                AND a.status != '爽约'
                ORDER BY a.appointment_date, a.start_time
                LIMIT 5
            ''', (user_id, date.today(), seven_days_later))
            upcoming_appointments = cursor.fetchall()
            
            if upcoming_appointments:
                st.write("近期预约：")
                for apt in upcoming_appointments:
                    st.write(f"⏰ {apt[2]} {apt[3]} | 👨‍💼 {apt[0]} | 💅 {apt[1]} | 📊 {apt[2]}")
        else:
            st.success("🎉 未来7天内您暂无预约")
        
        conn.close()
        
        st.subheader("💳 我的卡项")
        card.view_cards_customer(user_id)

def service_settings_page():
    """项目设置页面（仅老板端）"""
    from login import require_role
    require_role(['admin'])
    
    st.title("⚙️ 项目设置")
    st.markdown("---")
    
    import sqlite3
    from database import get_db_connection
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 添加新项目
    with st.expander("➕ 添加新项目"):
        with st.form("add_service_form"):
            name = st.text_input("项目名称")
            service_type = st.selectbox("项目类型", options=["美甲", "美睫", "美甲+美睫"])
            # 默认值不能小于 min_value，否则高版本 Streamlit 会报错
            price = st.number_input("价格", min_value=0.01, value=0.01, step=0.01)
            duration = st.number_input("时长（分钟）", min_value=30, value=60, step=30)
            
            if st.form_submit_button("添加项目"):
                if name and price > 0:
                    cursor.execute('''
                        INSERT INTO services (name, type, price, duration)
                        VALUES (?, ?, ?, ?)
                    ''', (name, service_type, price, duration))
                    conn.commit()
                    st.success("✅ 项目添加成功！")
                    st.rerun()
                else:
                    st.error("❌ 请填写完整信息！")
    
    # 项目列表
    st.subheader("项目列表")
    cursor.execute("SELECT id, name, type, price, duration, status FROM services ORDER BY created_at DESC")
    services = cursor.fetchall()
    
    for service in services:
        with st.expander(f"💅 {service[1]} ({service[2]}) - ¥{service[3]} - {service[4]}分钟 | {service[5]}"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**项目名称：** {service[1]}")
                st.write(f"**项目类型：** {service[2]}")
            with col2:
                st.write(f"**价格：** ¥{service[3]}")
                st.write(f"**时长：** {service[4]}分钟")
                st.write(f"**状态：** {service[5]}")
            
            # 编辑和删除按钮
            col1, col2 = st.columns(2)
            with col1:
                if st.button("编辑", key=f"edit_service_{service[0]}"):
                    st.session_state[f"editing_service_{service[0]}"] = True
            
            with col2:
                if st.button("删除", key=f"delete_service_{service[0]}"):
                    cursor.execute("UPDATE services SET status = 'inactive' WHERE id = ?", (service[0],))
                    conn.commit()
                    st.success("✅ 项目已停用")
                    st.rerun()
            
            # 编辑表单
            if st.session_state.get(f"editing_service_{service[0]}", False):
                with st.form(f"edit_service_{service[0]}_form"):
                    new_name = st.text_input("项目名称", value=service[1])
                    new_type = st.selectbox("项目类型", options=["美甲", "美睫", "美甲+美睫"],
                                          index=["美甲", "美睫", "美甲+美睫"].index(service[2]))
                    new_price = st.number_input("价格", min_value=0.01, value=float(service[3]), step=0.01)
                    new_duration = st.number_input("时长（分钟）", min_value=30, value=service[4], step=30)
                    new_status = st.selectbox("状态", options=["active", "inactive"],
                                            index=0 if service[5] == "active" else 1)
                    
                    if st.form_submit_button("保存"):
                        cursor.execute('''
                            UPDATE services SET name = ?, type = ?, price = ?, duration = ?, status = ?
                            WHERE id = ?
                        ''', (new_name, new_type, new_price, new_duration, new_status, service[0]))
                        conn.commit()
                        st.session_state[f"editing_service_{service[0]}"] = False
                        st.success("✅ 项目信息已更新！")
                        st.rerun()
    
    conn.close()

# 调用延迟导入函数，确保所有模块都被正确导入
lazy_import()

# 检查登录状态
if not check_login():
    login_page()
    st.stop()

# 主应用界面
role = get_user_role()
user_name = st.session_state.name

# 顶部导航栏
st.sidebar.title(f"💅 欢迎，{user_name}")

# 根据角色显示不同的导航菜单
if role == 'admin':
    page = st.sidebar.selectbox(
        "导航菜单",
        ["首页", "预约管理", "客户档案", "卡项管理", "报表统计", "项目设置"]
    )
elif role == 'technician':
    page = st.sidebar.selectbox(
        "导航菜单",
        ["首页", "预约管理"]
    )
else:  # customer
    page = st.sidebar.selectbox(
        "导航菜单",
        ["首页", "预约管理", "客户档案", "卡项管理"]
    )

# 退出登录按钮
if st.sidebar.button("退出登录", use_container_width=True):
    logout()

# 路由到不同页面
if page == "首页":
    home_page()
elif page == "预约管理":
    appointment.appointment_page()
elif page == "客户档案":
    customer.customer_page()
elif page == "卡项管理":
    card.card_page()
elif page == "报表统计":
    report.report_page()
elif page == "项目设置":
    service_settings_page()