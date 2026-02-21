"""
卡项管理模块
处理次卡、月卡、季卡、充值卡的管理和扣次逻辑
"""
import streamlit as st
import sqlite3
from datetime import datetime, timedelta, date
from database import get_db_connection
from login import get_user_id, get_user_role, require_role
from customer import add_transaction
from utils_time import get_today, get_today_str, card_days_left

def card_page():
    """卡项管理主页面"""
    role = get_user_role()
    user_id = get_user_id()
    
    if role == 'admin':
        require_role(['admin'])
        tab1, tab2, tab3 = st.tabs(["卡项列表", "创建卡项", "到期提醒"])
        with tab1:
            view_cards_admin()
        with tab2:
            create_card()
        with tab3:
            view_expiring_cards()
    elif role == 'customer':
        require_role(['customer'])
        view_cards_customer(user_id)
    else:
        st.info("技师端暂不支持卡项管理功能")

def create_card():
    """老板端：创建卡项"""
    st.subheader("创建新卡项")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取客户列表
    cursor.execute("SELECT id, name, phone FROM users WHERE role = 'customer'")
    customers = cursor.fetchall()
    customer_dict = {f"{c[1]} ({c[2]})": c[0] for c in customers}
    
    conn.close()
    
    with st.form("create_card_form"):
        customer_name = st.selectbox("选择客户", options=list(customer_dict.keys()))
        customer_id = customer_dict[customer_name]
        
        card_type = st.selectbox("卡项类型", options=["次卡", "月卡", "季卡", "充值卡"])
        
        if card_type == "次卡":
            col1, col2 = st.columns(2)
            with col1:
                total_count = st.number_input("总次数", min_value=1, value=10)
            with col2:
                st.info("次卡无到期时间")
        elif card_type == "充值卡":
            total_amount = st.number_input("充值金额", min_value=0.01, value=500.0, step=0.01)
            st.info("充值卡无到期时间")
        else:  # 月卡或季卡
            days = 30 if card_type == "月卡" else 90
            start_date = st.date_input("开始日期", value=get_today())
            end_date = start_date + timedelta(days=days)
            st.info(f"到期日期：{end_date}")
        
        notes = st.text_area("备注（可选）")
        
        submit = st.form_submit_button("创建卡项", use_container_width=True)
        
        if submit:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            if card_type == "次卡":
                cursor.execute('''
                    INSERT INTO cards (customer_id, card_type, total_count, remaining_count, start_date, notes)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (customer_id, card_type, total_count, total_count, get_today_str(), notes if notes else None))
            elif card_type == "充值卡":
                cursor.execute('''
                    INSERT INTO cards (customer_id, card_type, total_amount, remaining_amount, start_date, notes)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (customer_id, card_type, total_amount, total_amount, get_today_str(), notes if notes else None))
            else:  # 月卡或季卡
                cursor.execute('''
                    INSERT INTO cards (customer_id, card_type, start_date, end_date, notes)
                    VALUES (?, ?, ?, ?, ?)
                ''', (customer_id, card_type, start_date, end_date, notes if notes else None))
            
            conn.commit()
            conn.close()
            st.success("✅ 卡项创建成功！")
            st.rerun()

def sync_expired_cards(conn=None):
    """根据当前日期把已过期的卡项状态更新为 expired（有 end_date 且 end_date < 今天）"""
    if conn is None:
        conn = get_db_connection()
    cursor = conn.cursor()
    today = get_today_str()
    cursor.execute('''
        UPDATE cards SET status = 'expired'
        WHERE status = 'active' AND end_date IS NOT NULL AND end_date < ?
    ''', (today,))
    conn.commit()
    if conn is None:
        conn.close()


def view_cards_admin():
    """老板端：查看所有卡项"""
    st.subheader("卡项列表")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    sync_expired_cards(conn)
    
    # 筛选条件
    col1, col2 = st.columns(2)
    with col1:
        filter_customer = st.text_input("筛选客户（姓名/电话）", "")
    with col2:
        filter_type = st.selectbox("筛选类型", options=["全部", "次卡", "月卡", "季卡", "充值卡"])
        filter_status = st.selectbox("筛选状态", options=["全部", "active", "expired", "used"])
    
    query = '''
        SELECT c.id, u.name, u.phone, c.card_type, c.total_count, c.remaining_count,
               c.total_amount, c.remaining_amount, c.start_date, c.end_date, c.status
        FROM cards c
        JOIN users u ON c.customer_id = u.id
        WHERE 1=1
    '''
    params = []
    
    if filter_customer:
        query += " AND (u.name LIKE ? OR u.phone LIKE ?)"
        params.extend([f"%{filter_customer}%", f"%{filter_customer}%"])
    
    if filter_type != "全部":
        query += " AND c.card_type = ?"
        params.append(filter_type)
    
    if filter_status != "全部":
        query += " AND c.status = ?"
        params.append(filter_status)
    
    query += " ORDER BY c.created_at DESC"
    
    cursor.execute(query, params)
    cards = cursor.fetchall()
    
    conn.close()
    
    if not cards:
        st.info("暂无卡项记录")
        return
    
    # 显示卡项列表
    for card in cards:
        card_info = f"💳 {card[3]} | {card[1]} ({card[2]})"
        if card[3] == "次卡":
            card_info += f" | {card[5]}/{card[4]}次"
        elif card[3] == "充值卡":
            card_info += f" | ¥{card[7]:.2f}"
        else:
            card_info += f" | 到期：{card[9]}"
        card_info += f" | {card[10]}"
        
        with st.expander(card_info):
            st.write(f"**客户：** {card[1]} ({card[2]})")
            st.write(f"**卡项类型：** {card[3]}")
            
            if card[3] == "次卡":
                st.write(f"**剩余次数：** {card[5]}/{card[4]}")
            elif card[3] == "充值卡":
                st.write(f"**剩余金额：** ¥{card[7]:.2f} / ¥{card[6]:.2f}")
            else:
                st.write(f"**开始日期：** {card[8]}")
                st.write(f"**到期日期：** {card[9]}")
                if card[9]:
                    days_left = card_days_left(card[9])
                    if days_left is not None:
                        if days_left > 0:
                            st.write(f"**剩余天数：** {days_left}天")
                        else:
                            st.warning("⚠️ 已过期")
            
            st.write(f"**状态：** {card[10]}")
            
            # 操作按钮
            if card[10] == "active":
                if st.button("手动扣次/扣费", key=f"deduct_card_{card[0]}"):
                    deduct_card(card[0], card[3], card[1])

def view_cards_customer(customer_id):
    """客户端：查看自己的卡项"""
    st.subheader("我的卡项")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    sync_expired_cards(conn)
    
    cursor.execute('''
        SELECT id, card_type, total_count, remaining_count, total_amount, remaining_amount,
               start_date, end_date, status
        FROM cards
        WHERE customer_id = ?
        ORDER BY created_at DESC
    ''', (customer_id,))
    
    cards = cursor.fetchall()
    conn.close()
    
    if not cards:
        st.info("暂无卡项")
        return
    
    # 临期提醒（到期前7天）与已过期提醒
    for card in cards:
        if not card[7] or card[8] != "active":
            continue
        days_left = card_days_left(card[7])
        if days_left is None:
            continue
        if days_left < 0:
            st.error(f"⚠️ 您的{card[1]}已过期 {abs(days_left)} 天")
        elif 0 <= days_left <= 7:
            st.warning(f"⚠️ 您的{card[1]}将在{days_left}天后到期！")
    
    # 显示卡项
    for card in cards:
        card_info = f"💳 {card[1]}"
        if card[1] == "次卡":
            card_info += f" | 剩余 {card[3]}/{card[2]}次"
        elif card[1] == "充值卡":
            card_info += f" | 剩余 ¥{card[5]:.2f}"
        else:
            card_info += f" | 到期：{card[7]}"
        
        with st.expander(card_info):
            st.write(f"**卡项类型：** {card[1]}")
            
            if card[1] == "次卡":
                st.write(f"**剩余次数：** {card[3]}/{card[2]}")
            elif card[1] == "充值卡":
                st.write(f"**剩余金额：** ¥{card[5]:.2f} / ¥{card[4]:.2f}")
            else:
                st.write(f"**开始日期：** {card[6]}")
                st.write(f"**到期日期：** {card[7]}")
                if card[7]:
                    days_left = card_days_left(card[7])
                    if days_left is not None:
                        if days_left > 0:
                            st.write(f"**剩余天数：** {days_left}天")
                        else:
                            st.warning("⚠️ 已过期")
            
            st.write(f"**状态：** {card[8]}")

def view_expiring_cards():
    """老板端：查看即将到期的卡项（到期前7天）与已过期未标记的卡项"""
    st.subheader("到期提醒")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    sync_expired_cards(conn)
    
    today_str = get_today_str()
    seven_days_later = (get_today() + timedelta(days=7)).strftime("%Y-%m-%d")
    
    # 已过期（end_date < 今天，状态可能刚被同步为 expired）
    cursor.execute('''
        SELECT c.id, u.name, u.phone, c.card_type, c.end_date
        FROM cards c
        JOIN users u ON c.customer_id = u.id
        WHERE c.end_date IS NOT NULL AND c.end_date < ?
        ORDER BY c.end_date DESC
    ''', (today_str,))
    overdue_cards = cursor.fetchall()
    
    # 7 天内到期（today <= end_date <= today+7，且仍 active）
    cursor.execute('''
        SELECT c.id, u.name, u.phone, c.card_type, c.end_date
        FROM cards c
        JOIN users u ON c.customer_id = u.id
        WHERE c.status = 'active' AND c.end_date IS NOT NULL
        AND c.end_date >= ? AND c.end_date <= ?
        ORDER BY c.end_date
    ''', (today_str, seven_days_later))
    expiring_cards = cursor.fetchall()
    
    conn.close()
    
    if overdue_cards:
        st.error(f"⚠️ 已过期卡项：{len(overdue_cards)} 张")
        for card in overdue_cards:
            days_left = card_days_left(card[4])
            st.write(f"**{card[1]} ({card[2]})** | {card[3]} | 到期：{card[4]} | 已过期{abs(days_left) if days_left is not None else 0}天")
        st.markdown("---")
    
    if not expiring_cards:
        if not overdue_cards:
            st.success("✅ 未来7天内没有即将到期的卡项")
        else:
            st.success("✅ 未来7天内没有即将到期的卡项")
        return
    
    st.warning(f"⚠️ 7天内即将到期：{len(expiring_cards)} 张")
    for card in expiring_cards:
        days_left = card_days_left(card[4])
        st.write(f"**{card[1]} ({card[2]})** | {card[3]} | 到期：{card[4]} | 剩余{days_left}天")
        st.markdown("---")

def deduct_card(card_id, card_type, customer_name):
    """扣次/扣费功能"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 获取卡项信息
    cursor.execute('''
        SELECT customer_id, remaining_count, remaining_amount, status
        FROM cards WHERE id = ?
    ''', (card_id,))
    card_info = cursor.fetchone()
    
    conn.close()
    
    if not card_info or card_info[3] != "active":
        st.error("❌ 卡项无效或已过期")
        return
    
    with st.form(f"deduct_card_{card_id}_form"):
        if card_type == "次卡":
            deduct_count = st.number_input("扣次数量", min_value=1, max_value=card_info[1], value=1)
        elif card_type == "充值卡":
            deduct_amount = st.number_input("扣费金额", min_value=0.01, max_value=float(card_info[2]), value=0.01, step=0.01)
        else:
            st.info("月卡/季卡无需扣次，到期自动失效")
            st.stop()
        
        service_name = st.text_input("服务项目")
        notes = st.text_area("备注")
        
        if st.form_submit_button("确认扣次/扣费"):
            conn = get_db_connection()
            cursor = conn.cursor()
            
            if card_type == "次卡":
                new_remaining = card_info[1] - deduct_count
                if new_remaining <= 0:
                    cursor.execute('UPDATE cards SET remaining_count = 0, status = "used" WHERE id = ?', (card_id,))
                else:
                    cursor.execute('UPDATE cards SET remaining_count = ? WHERE id = ?', (new_remaining, card_id))
            elif card_type == "充值卡":
                new_remaining = card_info[2] - deduct_amount
                if new_remaining <= 0:
                    cursor.execute('UPDATE cards SET remaining_amount = 0, status = "used" WHERE id = ?', (card_id,))
                else:
                    cursor.execute('UPDATE cards SET remaining_amount = ? WHERE id = ?', (new_remaining, card_id))
            
            # 记录消费
            add_transaction(
                card_info[0], None, None,
                deduct_amount if card_type == "充值卡" else 0,
                card_type,
                card_id,
                notes
            )
            
            conn.commit()
            conn.close()
            st.success("✅ 扣次/扣费成功！")
            st.rerun()

def use_card_for_appointment(customer_id, service_id, technician_id, service_type, amount):
    """预约时使用卡项扣次/扣费"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 查找客户的有效卡项
    cursor.execute('''
        SELECT id, card_type, remaining_count, remaining_amount
        FROM cards
        WHERE customer_id = ? AND status = 'active'
        ORDER BY created_at DESC
    ''', (customer_id,))
    
    cards = cursor.fetchall()
    
    if not cards:
        return None, "无可用卡项"
    
    # 根据服务类型计算扣次
    deduct_count = 1 if service_type in ["美甲", "美睫"] else 2
    
    # 优先使用次卡
    for card in cards:
        if card[1] == "次卡" and card[2] >= deduct_count:
            new_remaining = card[2] - deduct_count
            if new_remaining <= 0:
                cursor.execute('UPDATE cards SET remaining_count = 0, status = "used" WHERE id = ?', (card[0],))
            else:
                cursor.execute('UPDATE cards SET remaining_count = ? WHERE id = ?', (new_remaining, card[0]))
            
            conn.commit()
            conn.close()
            return card[0], "次卡"
        
        elif card[1] == "充值卡" and card[3] >= amount:
            new_remaining = card[3] - amount
            if new_remaining <= 0:
                cursor.execute('UPDATE cards SET remaining_amount = 0, status = "used" WHERE id = ?', (card[0],))
            else:
                cursor.execute('UPDATE cards SET remaining_amount = ? WHERE id = ?', (new_remaining, card[0]))
            
            conn.commit()
            conn.close()
            return card[0], "充值卡"
    
    conn.close()
    return None, "卡项余额不足"
