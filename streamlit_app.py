"""
美甲美睫店预约管理SaaS系统 - 主应用入口
优化界面设计和用户体验
"""
import streamlit as st
import sys
import os
from datetime import datetime

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath('.'))

# 配置页面设置（放在最开始，减少重渲染）
st.set_page_config(
    page_title="美甲美睫预约管理系统",
    page_icon="💅",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 自定义CSS样式（专业粉色主题）
st.markdown("""
<style>
    /* 全局样式 */
    .main {
        background: linear-gradient(135deg, #FFE4E1 0%, #E6E6FA 100%);
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    /* 按钮样式 */
    .stButton>button {
        background-color: #FF69B4;
        color: white;
        border-radius: 25px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        border: none;
        width: 100%;
        transition: all 0.3s ease;
        box-shadow: 0 2px 8px rgba(255, 105, 180, 0.3);
    }
    .stButton>button:hover {
        background-color: #FF1493;
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(255, 105, 180, 0.4);
    }
    
    /* 输入框样式 */
    .stTextInput>div>div>input {
        border-radius: 15px;
        border: 2px solid #FFB6C1;
        padding: 0.75rem;
        transition: all 0.3s ease;
    }
    .stTextInput>div>div>input:focus {
        border-color: #FF69B4;
        box-shadow: 0 0 0 3px rgba(255, 105, 180, 0.1);
    }
    
    /* 选择框样式 */
    .stSelectbox>div>div>select {
        border-radius: 15px;
        border: 2px solid #FFB6C1;
        padding: 0.75rem;
    }
    
    /* 日期选择器样式 */
    .stDateInput>div>div>input {
        border-radius: 15px;
        border: 2px solid #FFB6C1;
        padding: 0.75rem;
    }
    
    /* 文本区域样式 */
    .stTextArea>div>div>textarea {
        border-radius: 15px;
        border: 2px solid #FFB6C1;
        padding: 0.75rem;
    }
    
    /* 数字输入框样式 */
    .stNumberInput>div>div>input {
        border-radius: 15px;
        border: 2px solid #FFB6C1;
        padding: 0.75rem;
    }
    
    /* 标题样式 */
    h1 {
        color: #FF69B4;
        font-weight: 700;
        margin-bottom: 1rem;
        text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.1);
    }
    h2 {
        color: #FF69B4;
        font-weight: 600;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
    h3 {
        color: #DA70D6;
        font-weight: 500;
        margin-top: 1rem;
        margin-bottom: 0.75rem;
    }
    
    /* 指标卡片样式 */
    .stMetric {
        background-color: white;
        padding: 1.5rem;
        border-radius: 15px;
        border: 2px solid #FFB6C1;
        box-shadow: 0 4px 12px rgba(255, 182, 193, 0.2);
        transition: all 0.3s ease;
    }
    .stMetric:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(255, 182, 193, 0.3);
    }
    
    /* 展开框样式 */
    .streamlit-expander-header {
        background-color: white;
        border-radius: 10px;
        padding: 0.75rem;
        margin-bottom: 0.5rem;
        box-shadow: 0 2px 8px rgba(255, 182, 193, 0.2);
    }
    
    /* 表格样式 */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 2px 8px rgba(255, 182, 193, 0.2);
    }
    
    /* 分割线样式 */
    hr {
        border: 1px solid #FFB6C1;
        margin: 1.5rem 0;
    }
    
    /* 侧边栏样式 */
    .css-1d391kg {
        background-color: white;
        border-radius: 0 20px 20px 0;
        box-shadow: 2px 0 10px rgba(255, 182, 193, 0.2);
    }
    
    /* 标签样式 */
    .stBadge {
        background-color: #FFB6C1;
        color: #FF69B4;
        border-radius: 12px;
        padding: 0.25rem 0.75rem;
        font-weight: 500;
    }
    
    /* 隐藏Streamlit默认的Deploy按钮 */
    .stDeployButton {
        display: none;
    }
    
    /* 登录页面样式 */
    .login-container {
        max-width: 400px;
        margin: 0 auto;
        background: white;
        padding: 2.5rem;
        border-radius: 20px;
        box-shadow: 0 8px 32px rgba(255, 105, 180, 0.2);
        text-align: center;
    }
    .login-title {
        color: #FF69B4;
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 2rem;
    }
    .login-subtitle {
        color: #DA70D6;
        margin-bottom: 2rem;
    }
    .login-button {
        margin-top: 1.5rem;
    }
    .register-link {
        margin-top: 1.5rem;
        color: #DA70D6;
    }
    .register-link a {
        color: #FF69B4;
        font-weight: 600;
        text-decoration: none;
    }
    .register-link a:hover {
        text-decoration: underline;
    }
    
    /* 动画效果 */
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    .animate-fade-in {
        animation: fadeIn 0.6s ease-out forwards;
    }
    
    /* 响应式设计 */
    @media (max-width: 768px) {
        .main {
            padding: 1rem;
        }
        .stMetric {
            margin-bottom: 1rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# 导入所有必要的模块
from database import init_database
from login import check_login, login_page, logout, get_user_role, register_user
import appointment
import customer
import card
import report
import consumption

# 初始化数据库
if 'db_initialized' not in st.session_state:
    init_database()
    st.session_state.db_initialized = True

# 登录页面
def show_login_page():
    """显示登录和注册页面"""
    # 页面标题和品牌元素
    st.markdown("""
    <div class="login-container animate-fade-in">
        <h1 class="login-title">💅 美甲美睫预约管理系统</h1>
        <p class="login-subtitle">专业的店铺管理解决方案</p>
    """, unsafe_allow_html=True)
    
    # 登录/注册选项卡
    tab1, tab2 = st.tabs(["登录", "注册"])
    
    with tab1:
        # 登录表单
        with st.form("login_form"):
            username = st.text_input("用户名")
            password = st.text_input("密码", type="password")
            
            if st.form_submit_button("登录", use_container_width=True):
                from login import login_user
                if login_user(username, password):
                    st.success("登录成功！")
                    st.rerun()
                else:
                    st.error("用户名或密码错误")
    
    with tab2:
            with st.form("register_form"):
                username = st.text_input("用户名", placeholder="请设置用户名")
                password = st.text_input("密码", placeholder="请设置密码", type="password")
                name = st.text_input("姓名（选填）", placeholder="请输入姓名")
                role = st.selectbox("注册身份", options=["客户", "技师"])
                if st.form_submit_button("注册", use_container_width=True):
                    if not username:
                        st.error("请设置用户名")
                    elif not password:
                        st.error("请设置密码")
                    else:
                        role_map = {"客户": "customer", "技师": "technician"}
                        if register_user(username, password, name, role_map[role]):
                            st.success("注册成功！")
                        else:
                            st.error("用户名已存在")

# 首页总览
def home_page():
    """首页总览"""
    st.title("🏠 首页总览")
    st.markdown("---")
    
    # 线上/线下模式切换入口
    st.subheader("模式切换")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("线上预约", use_container_width=True, help="生成线上预约链接，客户无需登录即可预约"):
            # 生成线上预约链接
            online_link = f"http://localhost:8502/?online_appointment=true"
            st.success(f"线上预约链接：{online_link}")
            st.info("您可以将此链接生成二维码，客户扫码后即可填写预约信息")
    with col2:
        if st.button("线下登记", use_container_width=True, help="进入线下手动登记模式"):
            st.success("已切换到线下登记模式")
    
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
        
        # 交易记录管理
        st.subheader("💳 交易记录")
        import sqlite3
        from datetime import date
        from database import get_db_connection
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 添加交易记录
        with st.expander("➕ 录入交易记录"):
            with st.form("add_transaction_form"):
                # 获取今日预约的客户列表
                cursor.execute('''
                    SELECT DISTINCT c.id, c.name FROM appointments a
                    JOIN users c ON a.customer_id = c.id
                    WHERE a.appointment_date = ?
                ''', (date.today(),))
                today_customers = cursor.fetchall()
                
                # 客户选择
                customer_options = [(c[1], c[0]) for c in today_customers]
                if customer_options:
                    selected_customer = st.selectbox("选择客户", options=[opt[0] for opt in customer_options])
                    customer_id = dict(customer_options)[selected_customer]
                else:
                    st.info("今日暂无预约客户")
                    customer_id = None
                
                # 项目选择
                cursor.execute("SELECT id, name, price FROM services WHERE status = 'active'")
                services = cursor.fetchall()
                service_options = [(f"{s[1]} (¥{s[2]})", s[0], s[2]) for s in services]
                selected_service = st.selectbox("选择项目", options=[opt[0] for opt in service_options] if service_options else [])
                service_id = dict([(opt[0], opt[1]) for opt in service_options])[selected_service] if service_options and selected_service else None
                service_price = dict([(opt[0], opt[2]) for opt in service_options])[selected_service] if service_options and selected_service else 0
                
                # 技师选择
                cursor.execute('''
                    SELECT u.id, u.name FROM users u
                    JOIN technicians t ON u.id = t.user_id
                    WHERE u.role = 'technician' AND t.status = 'active'
                ''')
                technicians = cursor.fetchall()
                technician_options = [(t[1], t[0]) for t in technicians]
                selected_technician = st.selectbox("选择技师", options=[opt[0] for opt in technician_options] if technician_options else [])
                technician_id = dict(technician_options)[selected_technician] if technician_options and selected_technician else None
                
                # 金额和支付方式
                amount = st.number_input("金额", min_value=0.01, value=float(service_price), step=0.01)
                payment_method = st.selectbox("支付方式", options=["现金", "微信", "支付宝", "次卡", "月卡", "季卡", "充值卡"])
                notes = st.text_input("备注")
                
                if st.form_submit_button("确认录入"):
                    if customer_id and service_id and amount > 0:
                        cursor.execute('''
                            INSERT INTO transactions (customer_id, service_id, technician_id, amount, payment_method, notes)
                            VALUES (?, ?, ?, ?, ?, ?)
                        ''', (customer_id, service_id, technician_id, amount, payment_method, notes))
                        conn.commit()
                        st.success("✅ 交易记录录入成功！")
                        st.rerun()
                    else:
                        st.error("❌ 请填写完整信息！")
        
        # 今日交易记录
        st.subheader("今日交易明细")
        cursor.execute('''
            SELECT c.name, s.name, tech.name, t.amount, t.payment_method, t.transaction_date, t.notes
            FROM transactions t
            JOIN users c ON t.customer_id = c.id
            JOIN services s ON t.service_id = s.id
            JOIN users tech ON t.technician_id = tech.id
            WHERE DATE(t.transaction_date) = ?
            ORDER BY t.transaction_date DESC
        ''', (date.today(),))
        today_transactions = cursor.fetchall()
        
        if today_transactions:
            total_amount = sum(t[3] for t in today_transactions)
            st.write(f"**今日总营收：¥{total_amount:.2f}**")
            
            for trans in today_transactions:
                # 安全处理交易日期
                try:
                    if hasattr(trans[5], 'strftime'):
                        time_str = trans[5].strftime('%H:%M:%S')
                    else:
                        time_str = str(trans[5])
                except:
                    time_str = '未知时间'
                
                # 安全处理其他字段
                customer_name = trans[0] if trans[0] else '未知客户'
                service_name = trans[1] if trans[1] else '未知项目'
                technician_name = trans[2] if trans[2] else '未知技师'
                amount = trans[3] if trans[3] else 0
                payment_method = trans[4] if trans[4] else '未知支付方式'
                notes = trans[6] if trans[6] else '无'
                
                st.write(f"⏰ {time_str} | 👤 {customer_name} | 💅 {service_name} | 👨‍💼 {technician_name} | ¥{amount:.2f} | 💳 {payment_method} | 备注: {notes}")
        else:
            st.info("今日暂无交易记录")
        
        conn.close()
        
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
                AND status != '已取消'
                AND status != '爽约'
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
                AND status != '已取消'
                AND status != '爽约'
                ORDER BY a.appointment_date, a.start_time
                LIMIT 5
            ''', (user_id, date.today(), seven_days_later))
            upcoming_appointments = cursor.fetchall()
            
            if upcoming_appointments:
                st.write("近期预约：")
                for apt in upcoming_appointments:
                    st.write(f"⏰ {apt[2]} {apt[3]} | 👨‍💼 {apt[0]} | 💅 {apt[1]} | 📊 {apt[4]}")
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

# 检查登录状态
if not check_login():
    show_login_page()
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
        ["首页", "预约管理", "客户档案", "卡项管理", "消费记录", "报表统计", "项目设置", "线上预约", "数据总览"]
    )
elif role == 'technician':
    page = st.sidebar.selectbox(
        "导航菜单",
        ["首页", "预约管理"]
    )
else:  # customer
    page = st.sidebar.selectbox(
        "导航菜单",
        ["首页", "预约管理", "客户档案", "卡项管理", "线上预约"]
    )

# 退出登录按钮
if st.sidebar.button("退出登录", use_container_width=True):
    logout()

def data_overview_page():
    """数据总览页面"""
    from login import require_role
    from database import get_db_connection
    require_role(['admin'])
    
    st.title("📊 数据总览")
    st.markdown("---")
    
    # 筛选条件
    col1, col2, col3 = st.columns(3)
    with col1:
        filter_date_start = st.date_input("开始日期", value=None)
        filter_date_end = st.date_input("结束日期", value=None)
    with col2:
        filter_source = st.selectbox("数据来源", options=["全部", "线上", "线下"])
    with col3:
        filter_customer = st.text_input("客户标识", placeholder="输入客户标识进行筛选")
    
    # 预约数据
    st.subheader("预约数据")
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = '''
        SELECT a.appointment_date, a.start_time, a.end_time, a.customer_identifier, 
               s.name, t.name, a.status, a.source
        FROM appointments a
        LEFT JOIN services s ON a.service_id = s.id
        LEFT JOIN users t ON a.technician_id = t.id
        WHERE 1=1
    '''
    params = []
    
    if filter_date_start:
        query += " AND a.appointment_date >= ?"
        params.append(filter_date_start)
    if filter_date_end:
        query += " AND a.appointment_date <= ?"
        params.append(filter_date_end)
    if filter_source != "全部":
        query += " AND a.source = ?"
        params.append(filter_source)
    if filter_customer:
        query += " AND a.customer_identifier LIKE ?"
        params.append(f"%{filter_customer}%")
    
    query += " ORDER BY a.appointment_date DESC, a.start_time DESC"
    
    cursor.execute(query, params)
    appointments = cursor.fetchall()
    
    if appointments:
        for apt in appointments:
            st.write(f"📅 {apt[0]} {apt[1]}-{apt[2]} | 👤 {apt[3]} | 💅 {apt[4]} | 👨‍💼 {apt[5]} | 📊 {apt[6]} | 📍 {apt[7]}")
    else:
        st.info("暂无预约数据")
    
    # 消费数据
    st.subheader("消费数据")
    query = '''
        SELECT t.transaction_date, t.customer_identifier, s.name, tech.name, 
               t.amount, t.payment_method, t.source
        FROM transactions t
        LEFT JOIN services s ON t.service_id = s.id
        LEFT JOIN users tech ON t.technician_id = tech.id
        WHERE 1=1
    '''
    params = []
    
    if filter_date_start:
        query += " AND DATE(t.transaction_date) >= ?"
        params.append(filter_date_start)
    if filter_date_end:
        query += " AND DATE(t.transaction_date) <= ?"
        params.append(filter_date_end)
    if filter_source != "全部":
        query += " AND t.source = ?"
        params.append(filter_source)
    if filter_customer:
        query += " AND t.customer_identifier LIKE ?"
        params.append(f"%{filter_customer}%")
    
    query += " ORDER BY t.transaction_date DESC"
    
    cursor.execute(query, params)
    transactions = cursor.fetchall()
    
    if transactions:
        total_amount = sum(t[4] for t in transactions)
        st.metric("总消费金额", f"¥{total_amount:.2f}")
        
        for trans in transactions:
            st.write(f"💰 {trans[0]} | 👤 {trans[1]} | 💅 {trans[2]} | 👨‍💼 {trans[3]} | ¥{trans[4]} | 💳 {trans[5]} | 📍 {trans[6]}")
    else:
        st.info("暂无消费数据")
    
    # 数据统计
    st.subheader("数据统计")
    col1, col2, col3 = st.columns(3)
    
    # 总预约数
    cursor.execute('''
        SELECT COUNT(*) FROM appointments
        WHERE 1=1
    ''' + (" AND source = ?" if filter_source != "全部" else ""), 
                  (filter_source,) if filter_source != "全部" else ())
    total_appointments = cursor.fetchone()[0]
    
    # 总消费次数
    cursor.execute('''
        SELECT COUNT(*) FROM transactions
        WHERE 1=1
    ''' + (" AND source = ?" if filter_source != "全部" else ""), 
                  (filter_source,) if filter_source != "全部" else ())
    total_transactions = cursor.fetchone()[0]
    
    # 总客户数
    cursor.execute("SELECT COUNT(*) FROM customers")
    total_customers = cursor.fetchone()[0]
    
    with col1:
        st.metric("总预约数", total_appointments)
    with col2:
        st.metric("总消费次数", total_transactions)
    with col3:
        st.metric("总客户数", total_customers)
    
    conn.close()

# 路由到不同页面
if page == "首页":
    home_page()
elif page == "预约管理":
    appointment.appointment_page()
elif page == "客户档案":
    customer.customer_page()
elif page == "卡项管理":
    card.card_page()
elif page == "消费记录":
    consumption.consumption_page()
elif page == "报表统计":
    report.report_page()
elif page == "项目设置":
    service_settings_page()
elif page == "线上预约":
    customer.online_appointment_form()
elif page == "数据总览":
    data_overview_page()

# 检查是否为线上预约链接（无需登录）
if 'online_appointment' in st.query_params:
    customer.online_appointment_form()
    st.stop()