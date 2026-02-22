"""
客户档案模块
处理客户信息管理、标签管理、消费记录
"""
import streamlit as st
import sqlite3
from datetime import datetime, date
from database import get_db_connection
from login import get_user_id, get_user_role, require_role

def customer_page():
    """客户档案主页面"""
    role = get_user_role()
    user_id = get_user_id()
    
    if role == 'admin':
        require_role(['admin'])
        tab1, tab2 = st.tabs(["客户列表", "添加客户"])
        with tab1:
            view_customers_admin()
        with tab2:
            add_customer()
    elif role == 'customer':
        require_role(['customer'])
        view_customer_profile(user_id)
    else:
        st.info("技师端暂不支持客户档案功能")

def generate_anonymous_customer_id():
    """生成匿名客户标识，格式：日期+匿名+序号"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取今天的日期
    today = date.today().strftime("%Y%m%d")
    
    # 查找今天的最大序号
    cursor.execute('''
        SELECT MAX(CAST(SUBSTR(customer_id, LENGTH(? || '_匿名_') + 1) AS INTEGER))
        FROM customers
        WHERE customer_id LIKE ?
    ''', (today, f"{today}_匿名_%"))
    
    max_seq = cursor.fetchone()[0]
    if max_seq is None:
        max_seq = 0
    
    # 生成新序号
    new_seq = max_seq + 1
    customer_id = f"{today}_匿名_{new_seq:03d}"
    
    conn.close()
    return customer_id

def view_customers_admin():
    """老板端：查看客户列表"""
    st.subheader("客户列表")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 筛选条件
    col1, col2 = st.columns(2)
    with col1:
        search_keyword = st.text_input("🔍 搜索客户标识", "", help="输入客户标识进行模糊搜索")
    
    # 构建查询
    query = '''
        SELECT c.id, c.customer_id, c.name, c.remark, c.phone_last4, c.preference, c.create_time
        FROM customers c
        WHERE 1=1
    '''
    params = []
    
    if search_keyword:
        query += " AND c.customer_id LIKE ?"
        params.append(f"%{search_keyword}%")
    
    query += " ORDER BY c.create_time DESC"
    
    cursor.execute(query, params)
    customers = cursor.fetchall()
    
    conn.close()
    
    if not customers:
        st.info("暂无客户记录")
        return
    
    # 显示客户列表
    for cust in customers:
        with st.expander(f"👤 {cust[1]} - {cust[2] if cust[2] else '匿名客户'}"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**客户标识：** {cust[1]}")
                if cust[2]:
                    st.write(f"**姓名：** {cust[2]}")
                if cust[4]:
                    st.write(f"**手机号后四位：** {cust[4]}")
            with col2:
                if cust[3]:
                    st.write(f"**特征备注：** {cust[3]}")
                if cust[5]:
                    st.write(f"**消费偏好：** {cust[5]}")
                st.write(f"**创建时间：** {cust[6]}")
            
            # 查看详情按钮
            if st.button("查看详情", key=f"view_detail_{cust[0]}"):
                view_customer_detail(cust[1])
            
            # 编辑按钮
            if st.button("编辑", key=f"edit_customer_{cust[0]}"):
                st.session_state[f"editing_customer_{cust[0]}"] = True
            
            if st.session_state.get(f"editing_customer_{cust[0]}", False):
                edit_customer_form(cust[0], cust[1])

def view_customer_detail(customer_identifier):
    """查看客户详细信息和历史记录"""
    st.subheader(f"客户详情：{customer_identifier}")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 客户基本信息
    cursor.execute('''
        SELECT c.name, c.remark, c.phone_last4, c.preference, c.create_time
        FROM customers c
        WHERE c.customer_id = ?
    ''', (customer_identifier,))
    customer = cursor.fetchone()
    
    if customer:
        col1, col2 = st.columns(2)
        with col1:
            if customer[0]:
                st.write(f"**姓名：** {customer[0]}")
            if customer[2]:
                st.write(f"**手机号后四位：** {customer[2]}")
        with col2:
            if customer[1]:
                st.write(f"**特征备注：** {customer[1]}")
            if customer[3]:
                st.write(f"**消费偏好：** {customer[3]}")
        st.write(f"**创建时间：** {customer[4]}")
    
    # 历史预约记录
    st.subheader("历史预约记录")
    cursor.execute('''
        SELECT a.appointment_date, a.start_time, a.end_time, s.name, t.name, a.status, a.source
        FROM appointments a
        LEFT JOIN services s ON a.service_id = s.id
        LEFT JOIN users t ON a.technician_id = t.id
        WHERE a.customer_identifier = ?
        ORDER BY a.appointment_date DESC
    ''', (customer_identifier,))
    appointments = cursor.fetchall()
    
    if appointments:
        for apt in appointments:
            st.write(f"📅 {apt[0]} {apt[1]}-{apt[2]} | 💅 {apt[3]} | 👨‍💼 {apt[4]} | 📊 {apt[5]} | 📍 {apt[6]}")
    else:
        st.info("暂无预约记录")
    
    # 历史消费记录
    st.subheader("历史消费记录")
    cursor.execute('''
        SELECT t.transaction_date, s.name, tech.name, t.amount, t.payment_method, t.source
        FROM transactions t
        LEFT JOIN services s ON t.service_id = s.id
        LEFT JOIN users tech ON t.technician_id = tech.id
        WHERE t.customer_identifier = ?
        ORDER BY t.transaction_date DESC
    ''', (customer_identifier,))
    transactions = cursor.fetchall()
    
    if transactions:
        total_amount = sum(t[3] for t in transactions)
        st.metric("总消费金额", f"¥{total_amount:.2f}")
        
        for trans in transactions:
            st.write(f"💰 {trans[0]} | {trans[1] if trans[1] else '其他'} | 👨‍💼 {trans[2]} | ¥{trans[3]} | 💳 {trans[4]} | 📍 {trans[5]}")
    else:
        st.info("暂无消费记录")
    
    conn.close()

def add_customer():
    """老板端：添加新客户"""
    st.subheader("添加新客户")
    
    with st.form("add_customer_form"):
        # 客户标识输入
        col1, col2 = st.columns([3, 1])
        with col1:
            customer_id = st.text_input("客户唯一标识（必填）", help="客户的唯一标识，系统会自动关联该标识下的所有数据")
        with col2:
            if st.form_submit_button("生成匿名标识", use_container_width=True, help="自动生成匿名客户标识"):
                anonymous_id = generate_anonymous_customer_id()
                st.session_state.anonymous_id = anonymous_id
                st.success(f"生成匿名标识：{anonymous_id}")
        
        # 如果有生成的匿名标识，自动填充
        if 'anonymous_id' in st.session_state:
            customer_id = st.session_state.anonymous_id
        
        # 其他信息
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("客户姓名", help="客户的真实姓名")
            phone_last4 = st.text_input("手机号后四位", help="客户手机号的后四位")
        with col2:
            remark = st.text_input("特征备注", help="客户的特征描述，如长卷发、戴眼镜等")
            preference = st.text_input("消费偏好", help="客户的消费偏好，如喜欢美甲、美睫等")
        
        submit = st.form_submit_button("添加客户", use_container_width=True, help="创建新客户档案")
        
        if submit:
            if not customer_id:
                st.error("❌ 客户唯一标识为必填项！")
            else:
                conn = get_db_connection()
                cursor = conn.cursor()
                
                try:
                    # 检查客户标识是否已存在
                    cursor.execute("SELECT id FROM customers WHERE customer_id = ?", (customer_id,))
                    if cursor.fetchone():
                        st.error("❌ 客户标识已存在！")
                        conn.close()
                        return
                    
                    # 创建客户信息
                    cursor.execute('''
                        INSERT INTO customers (customer_id, name, remark, phone_last4, preference)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (customer_id, name if name else None, remark if remark else None, 
                          phone_last4 if phone_last4 else None, preference if preference else None))
                    
                    conn.commit()
                    conn.close()
                    
                    # 清除会话中的匿名标识
                    if 'anonymous_id' in st.session_state:
                        del st.session_state.anonymous_id
                    
                    st.success("✅ 客户添加成功！")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ 添加客户失败：{str(e)}")
                    conn.close()

def edit_customer_form(customer_record_id, old_customer_id):
    """编辑客户信息表单"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取客户信息
    cursor.execute('''
        SELECT c.customer_id, c.name, c.remark, c.phone_last4, c.preference
        FROM customers c
        WHERE c.id = ?
    ''', (customer_record_id,))
    cust = cursor.fetchone()
    
    conn.close()
    
    with st.form(f"edit_customer_{customer_record_id}_form"):
        customer_id = st.text_input("客户唯一标识", value=cust[0], help="修改客户标识后，历史数据会自动同步")
        
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("客户姓名", value=cust[1] if cust[1] else "")
            phone_last4 = st.text_input("手机号后四位", value=cust[3] if cust[3] else "")
        with col2:
            remark = st.text_input("特征备注", value=cust[2] if cust[2] else "")
            preference = st.text_input("消费偏好", value=cust[4] if cust[4] else "")
        
        if st.form_submit_button("保存", help="保存修改后的客户信息"):
            if not customer_id:
                st.error("❌ 客户唯一标识为必填项！")
            else:
                conn = get_db_connection()
                cursor = conn.cursor()
                
                try:
                    # 检查客户标识是否已存在（除了自己）
                    cursor.execute("SELECT id FROM customers WHERE customer_id = ? AND id != ?", (customer_id, customer_record_id))
                    if cursor.fetchone():
                        st.error("❌ 客户标识已存在！")
                        conn.close()
                        return
                    
                    # 开始事务
                    conn.execute('BEGIN TRANSACTION')
                    
                    # 更新客户信息
                    cursor.execute('''
                        UPDATE customers SET customer_id = ?, name = ?, remark = ?, 
                                       phone_last4 = ?, preference = ?
                        WHERE id = ?
                    ''', (customer_id, name if name else None, remark if remark else None, 
                          phone_last4 if phone_last4 else None, preference if preference else None, customer_record_id))
                    
                    # 如果客户标识发生变化，更新相关数据
                    if customer_id != old_customer_id:
                        # 更新预约记录
                        cursor.execute('''
                            UPDATE appointments SET customer_identifier = ?
                            WHERE customer_identifier = ?
                        ''', (customer_id, old_customer_id))
                        
                        # 更新交易记录
                        cursor.execute('''
                            UPDATE transactions SET customer_identifier = ?
                            WHERE customer_identifier = ?
                        ''', (customer_id, old_customer_id))
                    
                    conn.commit()
                    conn.close()
                    
                    st.session_state[f"editing_customer_{customer_record_id}"] = False
                    st.success("✅ 客户信息已更新！")
                    st.rerun()
                except Exception as e:
                    conn.rollback()
                    conn.close()
                    st.error(f"❌ 更新客户失败：{str(e)}")

def view_customer_profile(customer_id):
    """客户端：查看自己的档案"""
    st.subheader("我的档案")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取客户信息
    cursor.execute('''
        SELECT c.customer_id, c.name, c.remark, c.phone_last4, c.preference
        FROM customers c
        WHERE c.user_id = ?
    ''', (customer_id,))
    
    cust = cursor.fetchone()
    conn.close()
    
    if cust:
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**客户标识：** {cust[0]}")
            if cust[1]:
                st.write(f"**姓名：** {cust[1]}")
            if cust[3]:
                st.write(f"**手机号后四位：** {cust[3]}")
        with col2:
            if cust[2]:
                st.write(f"**特征备注：** {cust[2]}")
            if cust[4]:
                st.write(f"**消费偏好：** {cust[4]}")
    else:
        st.info("暂无客户档案信息")

# 线上预约相关功能
def online_appointment_form():
    """线上预约表单（无需登录）"""
    st.title("线上预约")
    st.markdown("---")
    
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
    
    with st.form("online_appointment_form"):
        # 客户信息
        st.subheader("客户信息")
        phone = st.text_input("手机号", placeholder="请输入手机号码")
        name = st.text_input("姓名", placeholder="请输入姓名")
        
        # 预约信息
        st.subheader("预约信息")
        technician_name = st.selectbox("选择技师", options=list(technician_dict.keys()))
        technician_id = technician_dict[technician_name]
        
        service_name = st.selectbox("选择项目", options=list(service_dict.keys()))
        service_id = service_dict[service_name]
        
        appointment_date = st.date_input("预约日期", min_value=date.today())
        start_time = st.selectbox("开始时间", options=["09:00", "10:00", "11:00", "12:00", 
                                                    "13:00", "14:00", "15:00", "16:00", "17:00"])
        
        notes = st.text_area("备注", placeholder="请输入其他需求或备注")
        
        submit = st.form_submit_button("提交预约", use_container_width=True)
        
        if submit:
            if not phone:
                st.error("❌ 手机号为必填项！")
            else:
                # 生成客户标识
                if phone:
                    # 使用手机号后四位+日期作为客户标识
                    phone_last4 = phone[-4:]
                    today = date.today().strftime("%Y%m%d")
                    customer_identifier = f"{phone_last4}_{today}"
                else:
                    # 生成匿名标识
                    customer_identifier = generate_anonymous_customer_id()
                
                # 检查客户标识是否已存在
                conn = get_db_connection()
                cursor = conn.cursor()
                
                cursor.execute("SELECT id FROM customers WHERE customer_id = ?", (customer_identifier,))
                if not cursor.fetchone():
                    # 创建客户档案
                    cursor.execute('''
                        INSERT INTO customers (customer_id, name, phone_last4)
                        VALUES (?, ?, ?)
                    ''', (customer_identifier, name if name else None, phone_last4 if phone else None))
                
                # 计算结束时间
                cursor.execute("SELECT duration FROM services WHERE id = ?", (service_id,))
                duration = cursor.fetchone()[0]
                start_hour = int(start_time.split(':')[0])
                start_min = int(start_time.split(':')[1])
                end_time_obj = datetime.combine(appointment_date, datetime.min.time().replace(hour=start_hour, minute=start_min)) \
                              + timedelta(minutes=duration)
                end_time = end_time_obj.strftime("%H:%M")
                
                # 创建预约
                cursor.execute('''
                    INSERT INTO appointments (customer_identifier, technician_id, service_id, 
                                           appointment_date, start_time, end_time, notes, source)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (customer_identifier, technician_id, service_id, 
                      appointment_date, start_time, end_time, notes, "线上"))
                
                conn.commit()
                conn.close()
                
                st.success("✅ 预约提交成功！")
                st.write(f"您的客户标识：{customer_identifier}")
                st.write("请保存此标识，以便后续查询和管理您的预约。")

def add_transaction(customer_id, service_id, technician_id, amount, payment_method, card_id=None, notes=None):
    """添加交易记录"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO transactions (customer_id, service_id, technician_id, 
                                   amount, payment_method, card_id, notes, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (customer_id, service_id, technician_id, 
              amount, payment_method, card_id, notes, "线下"))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        conn.rollback()
        conn.close()
        return False
