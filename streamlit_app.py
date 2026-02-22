"""
Streamlit 应用主文件
优化加载速度和渲染体验
"""
import streamlit as st
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath('.'))

# 配置页面设置（放在最开始，减少重渲染）
st.set_page_config(
    page_title="美甲美睫预约管理系统",
    page_icon="💅",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 预加载提示（提升用户体验）
placeholder = st.empty()
placeholder.info("系统加载中，请稍候...")

def main():
    """主应用函数"""
    try:
        # 清除预加载提示
        placeholder.empty()
        
        # 直接执行 main.py 的内容
        with open('main.py', 'r', encoding='utf-8') as f:
            main_code = f.read()
        
        # 执行 main.py 的代码
        exec(main_code, globals())
        
    except Exception as e:
        st.error(f"系统启动时发生错误: {str(e)}")
        st.exception(e)

if __name__ == "__main__":
    main()