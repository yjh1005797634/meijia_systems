"""
报表统计模块
处理营收统计、技师业绩、复购率等报表
"""
import streamlit as st
import sqlite3
from datetime import datetime, timedelta, date
from database import get_db_connection
from login import get_user_role, require_role
import pandas as pd

def report_page():
    """报表统计主页面"""
    require_role(['admin'])
    
    st.title("📊 报表统计")
    st.markdown("---")
    
    tab1, tab2, tab3 = st.tabs(["营收统计", "技师业绩", "复购率分析"])
    with tab1:
        revenue_report()
    with tab2:
        technician_performance()
    with tab3:
        repurchase_rate()

def revenue_report():
    """营收统计报表"""
    st.subheader("营收统计")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 时间筛选
    col1, col2 = st.columns(2)
    with col1:
        period = st.selectbox("统计周期", options=["日", "周", "月"])
    with col2:
        if period == "日":
            selected_date = st.date_input("选择日期", value=date.today())
            date_start = selected_date
            date_end = selected_date
        elif period == "周":
            selected_date = st.date_input("选择日期（该周）", value=date.today())
            # 计算该周的开始和结束日期（周一到周日）
            days_since_monday = selected_date.weekday()
            date_start = selected_date - timedelta(days=days_since_monday)
            date_end = date_start + timedelta(days=6)
        else:  # 月
            selected_date = st.date_input("选择日期（该月）", value=date.today())
            date_start = date.replace(selected_date.year, selected_date.month, 1)
            if selected_date.month == 12:
                date_end = date.replace(selected_date.year + 1, 1, 1) - timedelta(days=1)
            else:
                date_end = date.replace(selected_date.year, selected_date.month + 1, 1) - timedelta(days=1)
    
    # 查询数据
    query = '''
        SELECT s.type, t.amount, t.payment_method, t.transaction_date
        FROM transactions t
        LEFT JOIN services s ON t.service_id = s.id
        WHERE DATE(t.transaction_date) >= ? AND DATE(t.transaction_date) <= ?
    '''
    
    cursor.execute(query, (date_start, date_end))
    transactions = cursor.fetchall()
    
    conn.close()
    
    if not transactions:
        st.info("该时间段内无交易记录")
        return
    
    # 分类统计
    nail_revenue = 0  # 美甲营收
    lash_revenue = 0  # 美睫营收
    combo_revenue = 0  # 美甲+美睫营收
    recharge_amount = 0  # 充值金额
    
    for trans in transactions:
        service_type = trans[0] if trans[0] else "其他"
        amount = trans[1]
        payment_method = trans[2]
        
        if payment_method in ["次卡", "月卡", "季卡", "充值卡"]:
            if payment_method == "充值卡":
                recharge_amount += amount
        else:
            if service_type == "美甲":
                nail_revenue += amount
            elif service_type == "美睫":
                lash_revenue += amount
            elif service_type == "美甲+美睫":
                combo_revenue += amount
    
    total_revenue = nail_revenue + lash_revenue + combo_revenue
    
    # 显示指标
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("美甲营收", f"¥{nail_revenue:.2f}")
    with col2:
        st.metric("美睫营收", f"¥{lash_revenue:.2f}")
    with col3:
        st.metric("套餐营收", f"¥{combo_revenue:.2f}")
    with col4:
        st.metric("总营收", f"¥{total_revenue:.2f}")
    
    if recharge_amount > 0:
        st.metric("充值金额", f"¥{recharge_amount:.2f}")
    
    # 生成柱状图
    if total_revenue > 0:
        chart_data = pd.DataFrame({
            '类型': ['美甲', '美睫', '套餐'],
            '金额': [nail_revenue, lash_revenue, combo_revenue]
        })
        st.bar_chart(chart_data.set_index('类型'))
    
    # 详细数据表
    st.subheader("详细数据")
    df = pd.DataFrame(transactions, columns=['项目类型', '金额', '支付方式', '交易时间'])
    st.dataframe(df, use_container_width=True)
    
    # 导出Excel
    if st.button("导出Excel", key="export_revenue"):
        excel_file = df.to_csv(index=False).encode('utf-8-sig')
        st.download_button(
            label="下载CSV文件",
            data=excel_file,
            file_name=f"营收统计_{date_start}_{date_end}.csv",
            mime="text/csv",
            key="download_revenue"
        )

def technician_performance():
    """技师业绩报表"""
    st.subheader("技师业绩")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 时间筛选
    col1, col2 = st.columns(2)
    with col1:
        date_start = st.date_input("开始日期", value=date.today() - timedelta(days=30))
    with col2:
        date_end = st.date_input("结束日期", value=date.today())
    
    # 查询技师业绩
    query = '''
        SELECT u.name, 
               COUNT(DISTINCT a.id) as appointment_count,
               COUNT(DISTINCT t.id) as transaction_count,
               COALESCE(SUM(t.amount), 0) as total_revenue
        FROM users u
        LEFT JOIN appointments a ON u.id = a.technician_id 
            AND DATE(a.appointment_date) >= ? AND DATE(a.appointment_date) <= ?
            AND a.status != '已取消'
        LEFT JOIN transactions t ON u.id = t.technician_id
            AND DATE(t.transaction_date) >= ? AND DATE(t.transaction_date) <= ?
        WHERE u.role = 'technician'
        GROUP BY u.id, u.name
        ORDER BY total_revenue DESC
    '''
    
    cursor.execute(query, (date_start, date_end, date_start, date_end))
    performances = cursor.fetchall()
    
    conn.close()
    
    if not performances:
        st.info("该时间段内无业绩数据")
        return
    
    # 显示排名表
    df = pd.DataFrame(performances, columns=['技师姓名', '接单量', '交易次数', '营收'])
    df['排名'] = range(1, len(df) + 1)
    df = df[['排名', '技师姓名', '接单量', '交易次数', '营收']]
    
    st.dataframe(df, use_container_width=True)
    
    # 可视化
    if len(df) > 0:
        st.subheader("业绩对比")
        chart_df = df[['技师姓名', '营收']].set_index('技师姓名')
        st.bar_chart(chart_df)
    
    # 导出Excel
    if st.button("导出Excel", key="export_technician"):
        excel_file = df.to_csv(index=False).encode('utf-8-sig')
        st.download_button(
            label="下载CSV文件",
            data=excel_file,
            file_name=f"技师业绩_{date_start}_{date_end}.csv",
            mime="text/csv",
            key="download_technician"
        )

def repurchase_rate():
    """复购率分析"""
    st.subheader("复购率分析")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 计算近30天复购率
    thirty_days_ago = date.today() - timedelta(days=30)
    
    # 总客户数
    cursor.execute("SELECT COUNT(DISTINCT id) FROM users WHERE role = 'customer'")
    total_customers = cursor.fetchone()[0]
    
    # 近30天有消费的客户
    cursor.execute('''
        SELECT COUNT(DISTINCT customer_id)
        FROM transactions
        WHERE DATE(transaction_date) >= ?
    ''', (thirty_days_ago,))
    active_customers = cursor.fetchone()[0]
    
    # 近30天复购客户（消费2次及以上）
    cursor.execute('''
        SELECT customer_id, COUNT(*) as purchase_count
        FROM transactions
        WHERE DATE(transaction_date) >= ?
        GROUP BY customer_id
        HAVING COUNT(*) >= 2
    ''', (thirty_days_ago,))
    repurchase_customers = len(cursor.fetchall())
    
    # 计算复购率
    if total_customers > 0:
        repurchase_rate = (repurchase_customers / total_customers) * 100
    else:
        repurchase_rate = 0
    
    # 显示指标
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("总客户数", total_customers)
    with col2:
        st.metric("近30天活跃客户", active_customers)
    with col3:
        st.metric("复购客户数", repurchase_customers)
    with col4:
        st.metric("复购率", f"{repurchase_rate:.2f}%")
    
    # 复购客户详情
    st.subheader("复购客户详情")
    cursor.execute('''
        SELECT u.name, u.phone, COUNT(t.id) as purchase_count, SUM(t.amount) as total_amount
        FROM transactions t
        JOIN users u ON t.customer_id = u.id
        WHERE DATE(t.transaction_date) >= ?
        GROUP BY u.id, u.name, u.phone
        HAVING COUNT(t.id) >= 2
        ORDER BY purchase_count DESC
    ''', (thirty_days_ago,))
    
    repurchase_details = cursor.fetchall()
    conn.close()
    
    if repurchase_details:
        df = pd.DataFrame(repurchase_details, columns=['客户姓名', '电话', '消费次数', '消费金额'])
        st.dataframe(df, use_container_width=True)
    else:
        st.info("近30天内无复购客户")
    
    # 时间趋势分析
    st.subheader("复购趋势（近7天）")
    seven_days_ago = date.today() - timedelta(days=7)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    daily_repurchase = []
    for i in range(7):
        check_date = seven_days_ago + timedelta(days=i)
        cursor.execute('''
            SELECT COUNT(DISTINCT customer_id)
            FROM transactions
            WHERE DATE(transaction_date) = ?
            AND customer_id IN (
                SELECT customer_id FROM transactions
                WHERE DATE(transaction_date) < ?
                GROUP BY customer_id
            )
        ''', (check_date, check_date))
        count = cursor.fetchone()[0]
        daily_repurchase.append({
            '日期': check_date.strftime("%m-%d"),
            '复购客户数': count
        })
    
    conn.close()
    
    if daily_repurchase:
        trend_df = pd.DataFrame(daily_repurchase)
        st.line_chart(trend_df.set_index('日期'))
