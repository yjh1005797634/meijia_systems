"""
消费记录模块
处理消费记录的手动录入、查询和管理
"""
import streamlit as st
import sqlite3
from datetime import datetime, timedelta, date
from database import get_db_connection
from login import get_user_id, get_user_role, require_role
from customer import generate_anonymous_customer_id

def consumption_page():
    """消费记录管理页面"""
    require_role(['admin'])
    
    st.title("💰 消费记录管理")
    st.markdown("---")
    
    tab1, tab2 = st.tabs(["手动录入", "消费记录列表"])
    with tab1:
        manual_entry_form()
    with tab2:
        view_consumption_records()

def manual_entry_form():
    """消费记录手动录入表单"""
    st.subheader("手动录入消费记录")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 客户标识输入
    customer_identifier = st.text_input("客户标识", placeholder="输入客户标识，系统会自动联想匹配")
    
    # 客户标识联想
    if customer_identifier:
        cursor.execute('''
            SELECT customer_id FROM customers
            WHERE customer_id LIKE ?
            LIMIT 10
        ''', (f"%{customer_identifier}%",))
        suggestions = cursor.fetchall()
        if suggestions:
            st.write("**匹配的客户标识：**")
            for suggestion in suggestions:
                if st.button(suggestion[0], key=f"suggestion_{suggestion[0]}"):
                    st.session_state.customer_identifier = suggestion[0]
                    st.rerun()
    
    # 匿名客户选择
    if st.checkbox("使用匿名客户"):
        anonymous_id = generate_anonymous_customer_id()
        st.info(f"生成的匿名客户标识：{anonymous_id}")
        customer_identifier = anonymous_id
    
    # 消费项目选择
    cursor.execute("SELECT id, name FROM services WHERE status = 'active'")
    services = cursor.fetchall()
    service_options = [s[1] for s in services]
    service_dict = {s[1]: s[0] for s in services}
    
    # 常用项目列表
    common_services = ["美甲", "美睫", "手足护理", "其他"]
    service_category = st.selectbox("项目类别", options=common_services)
    
    service_name = st.selectbox("消费项目", options=service_options)
    service_id = service_dict[service_name]
    
    # 消费金额
    amount = st.number_input("消费金额", min_value=0.01, value=0.01, step=0.01)
    
    # 其他字段（默认填充）
    col1, col2 = st.columns(2)
    with col1:
        consumption_time = st.datetime_input("消费时间", value=datetime.now())
    with col2:
        # 获取技师列表
        cursor.execute("SELECT id, name FROM users WHERE role = 'technician'")
        technicians = cursor.fetchall()
        tech_options = [t[1] for t in technicians]
        tech_dict = {t[1]: t[0] for t in technicians}
        technician_name = st.selectbox("技师", options=tech_options)
        technician_id = tech_dict[technician_name]
    
    # 备注
    remark = st.text_area("备注", placeholder="添加备注信息")
    
    # 支付方式
    payment_method = st.selectbox("支付方式", options=["现金", "微信", "支付宝", "次卡", "月卡", "季卡", "充值卡"])
    
    conn.close()
    
    if st.button("提交消费记录", use_container_width=True):
        # 检查必填字段
        if not customer_identifier:
            st.error("❌ 客户标识为必填项！")
        elif not service_name:
            st.error("❌ 消费项目为必填项！")
        elif amount <= 0:
            st.error("❌ 消费金额必须大于0！")
        else:
            # 检查重复录入
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # 1小时内相同客户、相同项目的消费记录
            one_hour_ago = datetime.now() - timedelta(hours=1)
            cursor.execute('''
                SELECT id FROM transactions
                WHERE customer_identifier = ? AND service_id = ?
                AND transaction_date >= ?
            ''', (customer_identifier, service_id, one_hour_ago))
            
            if cursor.fetchone():
                if st.button("确认继续录入", key="confirm_duplicate"):
                    add_consumption_record(customer_identifier, service_id, technician_id, amount, payment_method, consumption_time, remark)
            else:
                add_consumption_record(customer_identifier, service_id, technician_id, amount, payment_method, consumption_time, remark)
            
            conn.close()

def add_consumption_record(customer_identifier, service_id, technician_id, amount, payment_method, consumption_time, remark):
    """添加消费记录"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 检查客户标识是否存在
        cursor.execute("SELECT id FROM customers WHERE customer_id = ?", (customer_identifier,))
        if not cursor.fetchone():
            # 创建客户档案
            cursor.execute('''
                INSERT INTO customers (customer_id)
                VALUES (?)
            ''', (customer_identifier,))
        
        # 添加消费记录
        cursor.execute('''
            INSERT INTO transactions (customer_identifier, service_id, technician_id, 
                                   amount, payment_method, transaction_date, notes, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (customer_identifier, service_id, technician_id, 
              amount, payment_method, consumption_time, remark, "线下"))
        
        conn.commit()
        conn.close()
        
        st.success("✅ 消费记录添加成功！")
        st.rerun()
    except Exception as e:
        conn.rollback()
        conn.close()
        st.error(f"❌ 添加消费记录失败：{str(e)}")

def view_consumption_records():
    """查看消费记录列表"""
    st.subheader("消费记录列表")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 筛选条件
    col1, col2, col3 = st.columns(3)
    with col1:
        filter_date_start = st.date_input("开始日期", value=None)
        filter_date_end = st.date_input("结束日期", value=None)
    with col2:
        filter_customer = st.text_input("客户标识", placeholder="输入客户标识进行筛选")
    with col3:
        filter_service = st.text_input("消费项目", placeholder="输入消费项目进行筛选")
    
    # 构建查询
    query = '''
        SELECT t.id, t.customer_identifier, s.name, u.name, t.amount, 
               t.payment_method, t.transaction_date, t.notes, t.source
        FROM transactions t
        LEFT JOIN services s ON t.service_id = s.id
        LEFT JOIN users u ON t.technician_id = u.id
        WHERE 1=1
    '''
    params = []
    
    if filter_date_start:
        query += " AND DATE(t.transaction_date) >= ?"
        params.append(filter_date_start)
    if filter_date_end:
        query += " AND DATE(t.transaction_date) <= ?"
        params.append(filter_date_end)
    if filter_customer:
        query += " AND t.customer_identifier LIKE ?"
        params.append(f"%{filter_customer}%")
    if filter_service:
        query += " AND s.name LIKE ?"
        params.append(f"%{filter_service}%")
    
    query += " ORDER BY t.transaction_date DESC"
    
    cursor.execute(query, params)
    records = cursor.fetchall()
    
    conn.close()
    
    if not records:
        st.info("暂无消费记录")
        return
    
    # 显示消费记录
    for record in records:
        with st.expander(f"💰 {record[2]} | ¥{record[4]} | {record[6].strftime('%Y-%m-%d %H:%M')}"):
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**客户标识：** {record[1]}")
                st.write(f"**消费项目：** {record[2]}")
                st.write(f"**技师：** {record[3]}")
            with col2:
                st.write(f"**消费金额：** ¥{record[4]}")
                st.write(f"**支付方式：** {record[5]}")
                st.write(f"**消费时间：** {record[6].strftime('%Y-%m-%d %H:%M')}")
                st.write(f"**来源：** {record[8]}")
            if record[7]:
                st.write(f"**备注：** {record[7]}")
