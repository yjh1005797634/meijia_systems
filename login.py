import streamlit as st
import sqlite3
from database import get_db_connection

def check_login():
    """检查登录状态"""
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
        st.session_state.user_id = None
        st.session_state.username = None
        st.session_state.role = None
        st.session_state.name = None
    return st.session_state.logged_in

def login_page():
    """登录页面"""
    st.set_page_config(
        page_title="美甲美睫预约管理系统",
        page_icon="💅",
        layout="centered"
    )
    
    # 页面样式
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
    }
    .stButton>button:hover {
        background-color: #ff7ba8;
    }
    .stTextInput>div>div>input {
        border-radius: 10px;
        border: 2px solid #ffb3d1;
    }
    /* 隐藏Streamlit默认的Deploy按钮 */
    .stDeployButton {
        display: none;
    }
    </style>
    """, unsafe_allow_html=True)
    
    st.title("💅 美甲美睫预约管理系统")
    st.markdown("---")
    
    with st.form("login_form"):
        username = st.text_input("用户名", placeholder="请输入用户名")
        password = st.text_input("密码", type="password", placeholder="请输入密码")
        
        if st.form_submit_button("登录", use_container_width=True):
            if login_user(username, password):
                st.success("✅ 登录成功！")
                st.rerun()
            else:
                st.error("❌ 用户名或密码错误")
    
    # 测试账号信息
    st.markdown("""
    <div style="margin-top: 2rem; padding: 1rem; background-color: #f0f0f0; border-radius: 10px;">
        <h4>测试账号：</h4>
        <ul>
            <li>老板端：admin / 123456</li>
            <li>技师端：tech01 / 123456</li>
            <li>客户端：user01 / 123456</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

def login_user(username, password):
    """用户登录验证"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, username, password, role, name FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()
    
    if user and user[2] == password:
        st.session_state.logged_in = True
        st.session_state.user_id = user[0]
        st.session_state.username = user[1]
        st.session_state.role = user[3]
        st.session_state.name = user[4]
        return True
    return False

def logout():
    """退出登录"""
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.username = None
    st.session_state.role = None
    st.session_state.name = None
    st.rerun()

def get_user_id():
    """获取当前用户ID"""
    return st.session_state.get("user_id")

def get_user_role():
    """获取当前用户角色"""
    return st.session_state.get("role")

def register_user(username, password, name=None, role="customer"):
    """用户注册"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 检查用户名是否已存在
    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    if cursor.fetchone():
        conn.close()
        return False
    
    # 插入新用户
    try:
        if not name:
            name = username
        
        cursor.execute("""
            INSERT INTO users (username, password, role, name)
            VALUES (?, ?, ?, ?)
        """, (username, password, role, name))
        
        user_id = cursor.lastrowid
        
        # 如果是技师，创建技师记录
        if role == "technician":
            cursor.execute("""
                INSERT INTO technicians (user_id, work_start_time, work_end_time, max_appointments_per_day)
                VALUES (?, ?, ?, ?)
            """, (user_id, "09:00", "18:00", 8))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        conn.rollback()
        conn.close()
        return False

def require_role(roles):
    """角色权限验证"""
    if not check_login():
        st.error("请先登录")
        st.stop()
    
    user_role = get_user_role()
    if user_role not in roles:
        st.error("权限不足")
        st.stop()