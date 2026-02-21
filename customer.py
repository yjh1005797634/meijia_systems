"""
客户档案模块
处理客户信息管理、标签管理、消费记录
"""
import streamlit as st
import sqlite3
from datetime import datetime
from database import get_db_connection
from login import get_user_id, get_user_role, require_role

def customer_page():
    """客户档案主页面"""
    role = get_user_role()
    user_id = get_user_id()
    
    if role == 'admin':
        require_role(['admin'])
        tab1, tab2, tab3 = st.tabs(["客户列表", "添加客户", "消费记录"])
        with tab1:
            view_customers_admin()
        with tab2:
            add_customer()
        with tab3:
            view_transactions_admin()
    elif role == 'customer':
        require_role(['customer'])
        tab1, tab2 = st.tabs(["我的档案", "我的消费记录"])
        with tab1:
            view_customer_profile(user_id)
        with tab2:
            view_transactions_customer(user_id)
    else:
        st.info("技师端暂不支持客户档案功能")

def view_customers_admin():
    """老板端：查看客户列表"""
    st.subheader("客户列表")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 筛选条件
    col1, col2 = st.columns(2)
    with col1:
        search_keyword = st.text_input("🔍 搜索（姓名/电话）", "")
    with col2:
        cursor.execute("SELECT DISTINCT tags FROM customers WHERE tags IS NOT NULL AND tags != ''")
        all_tags = []
        for row in cursor.fetchall():
            if row[0]:
                all_tags.extend(row[0].split(','))
        unique_tags = list(set(all_tags))
        filter_tag = st.selectbox("筛选标签", options=["全部"] + unique_tags)
    
    # 构建查询
    query = '''
        SELECT u.id, u.name, u.phone, c.wechat, c.birthday, c.preferred_style,
               c.preferred_color, c.is_sensitive_skin, c.nail_length, c.tags, c.notes
        FROM users u
        LEFT JOIN customers c ON u.id = c.user_id
        WHERE u.role = 'customer'
    '''
    params = []
    
    if search_keyword:
        query += " AND (u.name LIKE ? OR u.phone LIKE ?)"
        params.extend([f"%{search_keyword}%", f"%{search_keyword}%"])
    
    if filter_tag != "全部":
        query += " AND c.tags LIKE ?"
        params.append(f"%{filter_tag}%")
    
    query += " ORDER BY u.name"
    
    cursor.execute(query, params)
    customers = cursor.fetchall()
    
    conn.close()
    
    if not customers:
        st.info("暂无客户记录")
        return
    
    # 显示客户列表
    for cust in customers:
        with st.expander(f"👤 {cust[1]} ({cust[2]})"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**电话：** {cust[2]}")
                if cust[3]:
                    st.write(f"**微信：** {cust[3]}")
                if cust[4]:
                    st.write(f"**生日：** {cust[4]}")
                if cust[9]:
                    st.write(f"**标签：** {cust[9]}")
            with col2:
                if cust[5]:
                    st.write(f"**常用款式：** {cust[5]}")
                if cust[6]:
                    st.write(f"**色系偏好：** {cust[6]}")
                if cust[7]:
                    st.write(f"**敏感肌：** {'是' if cust[7] else '否'}")
                if cust[8]:
                    st.write(f"**美甲长度：** {cust[8]}")
            if cust[10]:
                st.write(f"**备注：** {cust[10]}")
            
            # 编辑按钮
            if st.button("编辑", key=f"edit_customer_{cust[0]}"):
                st.session_state[f"editing_customer_{cust[0]}"] = True
            
            if st.session_state.get(f"editing_customer_{cust[0]}", False):
                edit_customer_form(cust[0])

def add_customer():
    """老板端：添加新客户"""
    st.subheader("添加新客户")
    
    with st.form("add_customer_form"):
        col1, col2 = st.columns(2)
        with col1:
            username = st.text_input("用户名（必填）")
            name = st.text_input("姓名（必填）")
            phone = st.text_input("电话（必填）")
            password = st.text_input("密码", value="123456", type="password")
        with col2:
            wechat = st.text_input("微信")
            birthday = st.date_input("生日", value=None)
            notes = st.text_area("备注")
        
        st.markdown("**偏好信息**")
        col1, col2, col3 = st.columns(3)
        with col1:
            preferred_style = st.selectbox("常用款式", options=["", "美甲", "美睫", "美甲+美睫"])
        with col2:
            preferred_color = st.text_input("色系偏好")
        with col3:
            nail_length = st.selectbox("美甲长度", options=["", "短", "中", "长"])
        
        is_sensitive_skin = st.checkbox("敏感肌")
        tags = st.text_input("标签（用逗号分隔，如：新客,高客单）")
        
        submit = st.form_submit_button("添加客户", use_container_width=True)
        
        if submit:
            if not username or not name or not phone:
                st.error("❌ 用户名、姓名、电话为必填项！")
            else:
                conn = get_db_connection()
                cursor = conn.cursor()
                
                try:
                    # 创建用户
                    cursor.execute('''
                        INSERT INTO users (username, password, role, name, phone)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (username, password, 'customer', name, phone))
                    user_id = cursor.lastrowid
                    
                    # 创建客户信息
                    cursor.execute('''
                        INSERT INTO customers (user_id, wechat, birthday, preferred_style,
                                             preferred_color, is_sensitive_skin, nail_length, tags, notes)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (user_id, wechat if wechat else None, birthday, preferred_style if preferred_style else None,
                          preferred_color if preferred_color else None, 1 if is_sensitive_skin else 0,
                          nail_length if nail_length else None, tags if tags else None, notes if notes else None))
                    
                    conn.commit()
                    conn.close()
                    st.success("✅ 客户添加成功！")
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("❌ 用户名已存在！")
                    conn.close()

def edit_customer_form(customer_id):
    """编辑客户信息表单"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT u.name, u.phone, c.wechat, c.birthday, c.preferred_style,
               c.preferred_color, c.is_sensitive_skin, c.nail_length, c.tags, c.notes
        FROM users u
        LEFT JOIN customers c ON u.id = c.user_id
        WHERE u.id = ?
    ''', (customer_id,))
    cust = cursor.fetchone()
    
    conn.close()
    
    with st.form(f"edit_customer_{customer_id}_form"):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("姓名", value=cust[0])
            phone = st.text_input("电话", value=cust[1])
            wechat = st.text_input("微信", value=cust[2] if cust[2] else "")
            birthday = st.date_input("生日", value=datetime.strptime(cust[3], "%Y-%m-%d").date() if cust[3] else None)
        with col2:
            preferred_style = st.selectbox("常用款式", 
                                         options=["", "美甲", "美睫", "美甲+美睫"],
                                         index=["", "美甲", "美睫", "美甲+美睫"].index(cust[4]) if cust[4] else 0)
            preferred_color = st.text_input("色系偏好", value=cust[5] if cust[5] else "")
            nail_length = st.selectbox("美甲长度",
                                     options=["", "短", "中", "长"],
                                     index=["", "短", "中", "长"].index(cust[7]) if cust[7] else 0)
            is_sensitive_skin = st.checkbox("敏感肌", value=bool(cust[6]))
        
        tags = st.text_input("标签", value=cust[8] if cust[8] else "")
        notes = st.text_area("备注", value=cust[9] if cust[9] else "")
        
        if st.form_submit_button("保存"):
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('UPDATE users SET name = ?, phone = ? WHERE id = ?', (name, phone, customer_id))
            
            cursor.execute('''
                UPDATE customers SET wechat = ?, birthday = ?, preferred_style = ?,
                                   preferred_color = ?, is_sensitive_skin = ?, nail_length = ?,
                                   tags = ?, notes = ?
                WHERE user_id = ?
            ''', (wechat if wechat else None, birthday, preferred_style if preferred_style else None,
                  preferred_color if preferred_color else None, 1 if is_sensitive_skin else 0,
                  nail_length if nail_length else None, tags if tags else None, notes if notes else None, customer_id))
            
            conn.commit()
            conn.close()
            st.session_state[f"editing_customer_{customer_id}"] = False
            st.success("✅ 客户信息已更新！")
            st.rerun()

def view_customer_profile(customer_id):
    """客户端：查看自己的档案"""
    st.subheader("我的档案")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT u.name, u.phone, c.wechat, c.birthday, c.preferred_style,
               c.preferred_color, c.is_sensitive_skin, c.nail_length, c.tags, c.notes
        FROM users u
        LEFT JOIN customers c ON u.id = c.user_id
        WHERE u.id = ?
    ''', (customer_id,))
    
    cust = cursor.fetchone()
    conn.close()
    
    if cust:
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**姓名：** {cust[0]}")
            st.write(f"**电话：** {cust[1]}")
            if cust[2]:
                st.write(f"**微信：** {cust[2]}")
            if cust[3]:
                st.write(f"**生日：** {cust[3]}")
            if cust[8]:
                st.write(f"**标签：** {cust[8]}")
        with col2:
            if cust[4]:
                st.write(f"**常用款式：** {cust[4]}")
            if cust[5]:
                st.write(f"**色系偏好：** {cust[5]}")
            st.write(f"**敏感肌：** {'是' if cust[6] else '否'}")
            if cust[7]:
                st.write(f"**美甲长度：** {cust[7]}")
        if cust[9]:
            st.write(f"**备注：** {cust[9]}")

def view_transactions_admin():
    """老板端：查看所有消费记录"""
    st.subheader("消费记录")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 筛选条件
    col1, col2 = st.columns(2)
    with col1:
        filter_customer = st.text_input("筛选客户（姓名/电话）", "")
    with col2:
        filter_date_start = st.date_input("开始日期", value=None)
        filter_date_end = st.date_input("结束日期", value=None)
    
    query = '''
        SELECT t.id, c.name, c.phone, s.name, tech.name, t.amount, 
               t.payment_method, t.transaction_date, t.notes
        FROM transactions t
        JOIN users c ON t.customer_id = c.id
        LEFT JOIN services s ON t.service_id = s.id
        LEFT JOIN users tech ON t.technician_id = tech.id
        WHERE 1=1
    '''
    params = []
    
    if filter_customer:
        query += " AND (c.name LIKE ? OR c.phone LIKE ?)"
        params.extend([f"%{filter_customer}%", f"%{filter_customer}%"])
    
    if filter_date_start:
        query += " AND DATE(t.transaction_date) >= ?"
        params.append(filter_date_start)
    
    if filter_date_end:
        query += " AND DATE(t.transaction_date) <= ?"
        params.append(filter_date_end)
    
    query += " ORDER BY t.transaction_date DESC"
    
    cursor.execute(query, params)
    transactions = cursor.fetchall()
    
    conn.close()
    
    if not transactions:
        st.info("暂无消费记录")
        return
    
    # 显示消费记录
    total_amount = sum(t[5] for t in transactions)
    st.metric("总消费金额", f"¥{total_amount:.2f}")
    
    for trans in transactions:
        with st.expander(f"💰 ¥{trans[5]} | {trans[3] if trans[3] else '其他'} | {trans[6]} | {trans[7]}"):
            st.write(f"**客户：** {trans[1]} ({trans[2]})")
            if trans[3]:
                st.write(f"**项目：** {trans[3]}")
            if trans[4]:
                st.write(f"**技师：** {trans[4]}")
            st.write(f"**金额：** ¥{trans[5]}")
            st.write(f"**支付方式：** {trans[6]}")
            st.write(f"**时间：** {trans[7]}")
            if trans[8]:
                st.write(f"**备注：** {trans[8]}")

def view_transactions_customer(customer_id):
    """客户端：查看自己的消费记录"""
    st.subheader("我的消费记录")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 筛选条件
    filter_date_start = st.date_input("开始日期", value=None)
    filter_date_end = st.date_input("结束日期", value=None)
    
    query = '''
        SELECT t.id, s.name, tech.name, t.amount, t.payment_method, t.transaction_date, t.notes
        FROM transactions t
        LEFT JOIN services s ON t.service_id = s.id
        LEFT JOIN users tech ON t.technician_id = tech.id
        WHERE t.customer_id = ?
    '''
    params = [customer_id]
    
    if filter_date_start:
        query += " AND DATE(t.transaction_date) >= ?"
        params.append(filter_date_start)
    
    if filter_date_end:
        query += " AND DATE(t.transaction_date) <= ?"
        params.append(filter_date_end)
    
    query += " ORDER BY t.transaction_date DESC"
    
    cursor.execute(query, params)
    transactions = cursor.fetchall()
    
    conn.close()
    
    if not transactions:
        st.info("暂无消费记录")
        return
    
    # 显示消费记录
    total_amount = sum(t[3] for t in transactions)
    st.metric("总消费金额", f"¥{total_amount:.2f}")
    
    for trans in transactions:
        st.write(f"**{trans[1] if trans[1] else '其他'}** | {trans[4]} | ¥{trans[3]} | {trans[5]}")
        if trans[2]:
            st.caption(f"技师：{trans[2]}")
        if trans[6]:
            st.caption(f"备注：{trans[6]}")
        st.markdown("---")

def add_transaction(customer_id, service_id, technician_id, amount, payment_method, card_id=None, notes=None):
    """添加消费记录"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO transactions (customer_id, service_id, technician_id, amount, payment_method, card_id, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (customer_id, service_id, technician_id, amount, payment_method, card_id, notes))
    
    conn.commit()
    conn.close()
