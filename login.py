"""
登录模块
处理用户登录、权限验证和会话管理
"""
import streamlit as st
import sqlite3
from database import get_db_connection

def check_login():
    """检查用户是否已登录"""
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
        st.session_state.user_id = None
        st.session_state.username = None
        st.session_state.role = None
        st.session_state.name = None
    
    return st.session_state.logged_in

def login_page():
    """显示登录页面"""
    st.set_page_config(
        page_title="美甲美睫预约管理系统",
        page_icon="💅",
        layout="centered"
    )
    
    # 自定义CSS样式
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
        username = st.text_input("👤 用户名", placeholder="请输入用户名")
        password = st.text_input("🔒 密码", type="password", placeholder="请输入密码")
        submit = st.form_submit_button("登录", use_container_width=True)
        
        if submit:
            if authenticate(username, password):
                st.success("✅ 登录成功！")
                st.rerun()
            else:
                st.error("❌ 用户名或密码错误！")
    
    # 显示测试账号提示
    st.markdown("---")
    st.info("""
    **测试账号：**
    - 老板端：admin / 123456
    - 技师端：tech01 / 123456
    - 客户端：user01 / 123456
    """)

def authenticate(username, password):
    """验证用户登录"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, username, role, name FROM users
        WHERE username = ? AND password = ?
    ''', (username, password))
    
    user = cursor.fetchone()
    conn.close()
    
    if user:
        st.session_state.logged_in = True
        st.session_state.user_id = user[0]
        st.session_state.username = user[1]
        st.session_state.role = user[2]
        st.session_state.name = user[3] if user[3] else user[1]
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

def require_role(allowed_roles):
    """权限装饰器：检查用户角色"""
    if not check_login():
        login_page()
        st.stop()
    
    if st.session_state.role not in allowed_roles:
        st.error(f"❌ 权限不足！您当前角色：{st.session_state.role}")
        st.info("请使用具有相应权限的账号登录")
        if st.button("返回登录"):
            logout()
        st.stop()
    
    return True

def get_user_role():
    """获取当前用户角色"""
    if check_login():
        return st.session_state.role
    return None

def get_user_id():
    """获取当前用户ID"""
    if check_login():
        return st.session_state.user_id
    return None

def generate_verification_code():
    """生成6位数字验证码"""
    import random
    return str(random.randint(100000, 999999))

def send_verification_code(phone):
    """发送验证码（模拟）"""
    code = generate_verification_code()
    # 模拟发送验证码，实际项目中需要对接短信API
    print(f"向{phone}发送验证码：{code}")
    return code

def register_user(username, password, name=None, role='customer'):
    """用户注册（直接设置用户名和密码）"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 检查用户名是否已存在
    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    if cursor.fetchone():
        conn.close()
        return False
    
    # 插入新用户
    try:
        # 如果没有提供姓名，使用用户名
        if not name:
            name = username
        
        cursor.execute('''
            INSERT INTO users (username, password, role, name)
            VALUES (?, ?, ?, ?)
        ''', (username, password, role, name))
        user_id = cursor.lastrowid
        
        # 如果是技师，创建技师记录
        if role == 'technician':
            cursor.execute('''
                INSERT INTO technicians (user_id, status)
                VALUES (?, ?)
            ''', (user_id, 'active'))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        conn.rollback()
        conn.close()
        return False

def login(username, password):
    """登录函数"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, username, role, name FROM users
        WHERE username = ? AND password = ?
    ''', (username, password))
    
    user = cursor.fetchone()
    conn.close()
    
    if user:
        st.session_state.logged_in = True
        st.session_state.user_id = user[0]
        st.session_state.username = user[1]
        st.session_state.role = user[2]
        st.session_state.name = user[3] if user[3] else user[1]
        return True
    
    return False