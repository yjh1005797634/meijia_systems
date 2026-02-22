"""
数据库初始化模块
负责创建SQLite数据库和所有数据表
优化版：添加缓存装饰器提升性能
"""
import sqlite3
import os
from datetime import datetime
import streamlit as st

DB_NAME = "meijia_system.db"

def init_database():
    """初始化数据库，创建所有必要的表"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # 1. 用户表（老板/技师/客户）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin', 'technician', 'customer')),
            name TEXT,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 2. 技师表（扩展信息）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS technicians (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            work_start_time TEXT DEFAULT '09:00',
            work_end_time TEXT DEFAULT '18:00',
            max_appointments_per_day INTEGER DEFAULT 8,
            status TEXT DEFAULT 'active' CHECK(status IN ('active', 'inactive')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # 3. 客户表（扩展信息）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            customer_id TEXT UNIQUE NOT NULL,  -- 客户唯一标识
            name TEXT,  -- 客户姓名
            remark TEXT,  -- 特征备注
            phone_last4 TEXT,  -- 手机号后四位
            preference TEXT,  -- 消费偏好
            wechat TEXT,
            birthday DATE,
            notes TEXT,
            preferred_style TEXT,
            preferred_color TEXT,
            is_sensitive_skin INTEGER DEFAULT 0,
            nail_length TEXT CHECK(nail_length IN ('短', '中', '长')),
            tags TEXT,
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # 添加客户标识字段到现有表
    cursor.execute('PRAGMA table_info(customers)')
    columns = [column[1] for column in cursor.fetchall()]
    if 'customer_id' not in columns:
        cursor.execute('ALTER TABLE customers ADD COLUMN customer_id TEXT')
    if 'name' not in columns:
        cursor.execute('ALTER TABLE customers ADD COLUMN name TEXT')
    if 'remark' not in columns:
        cursor.execute('ALTER TABLE customers ADD COLUMN remark TEXT')
    if 'phone_last4' not in columns:
        cursor.execute('ALTER TABLE customers ADD COLUMN phone_last4 TEXT')
    if 'preference' not in columns:
        cursor.execute('ALTER TABLE customers ADD COLUMN preference TEXT')
    if 'create_time' not in columns:
        # SQLite不支持在ALTER TABLE中使用CURRENT_TIMESTAMP作为默认值
        # 先添加列，不设置默认值
        cursor.execute('ALTER TABLE customers ADD COLUMN create_time DATETIME')
        # 然后更新现有记录的create_time为当前时间
        cursor.execute('UPDATE customers SET create_time = CURRENT_TIMESTAMP WHERE create_time IS NULL')
    
    # 4. 项目表（美甲/美睫项目及价格）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('美甲', '美睫', '美甲+美睫')),
            price REAL NOT NULL,
            duration INTEGER DEFAULT 60,
            status TEXT DEFAULT 'active' CHECK(status IN ('active', 'inactive')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 5. 预约表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            customer_identifier TEXT,  -- 客户唯一标识（用于线上预约）
            technician_id INTEGER NOT NULL,
            service_id INTEGER NOT NULL,
            appointment_date DATE NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            status TEXT DEFAULT '待到店' CHECK(status IN ('待到店', '已到店', '已取消', '爽约')),
            notes TEXT,
            source TEXT DEFAULT '线下' CHECK(source IN ('线上', '线下')),  -- 数据来源
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES users(id),
            FOREIGN KEY (technician_id) REFERENCES users(id),
            FOREIGN KEY (service_id) REFERENCES services(id)
        )
    ''')
    
    # 添加数据来源字段到现有预约表
    cursor.execute('PRAGMA table_info(appointments)')
    apt_columns = [column[1] for column in cursor.fetchall()]
    if 'source' not in apt_columns:
        cursor.execute('ALTER TABLE appointments ADD COLUMN source TEXT DEFAULT "线下"')
    if 'customer_identifier' not in apt_columns:
        cursor.execute('ALTER TABLE appointments ADD COLUMN customer_identifier TEXT')
    if 'no_show_remark' not in apt_columns:
        cursor.execute('ALTER TABLE appointments ADD COLUMN no_show_remark TEXT')
    
    # 6. 卡项表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            card_type TEXT NOT NULL CHECK(card_type IN ('次卡', '月卡', '季卡', '充值卡')),
            total_count INTEGER,
            remaining_count INTEGER,
            total_amount REAL,
            remaining_amount REAL,
            start_date DATE NOT NULL,
            end_date DATE,
            status TEXT DEFAULT 'active' CHECK(status IN ('active', 'expired', 'used')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES users(id)
        )
    ''')
    
    # 7. 消费记录表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            customer_identifier TEXT,  -- 客户唯一标识（用于线上交易）
            service_id INTEGER,
            technician_id INTEGER,
            amount REAL NOT NULL,
            payment_method TEXT CHECK(payment_method IN ('现金', '微信', '支付宝', '次卡', '月卡', '季卡', '充值卡')),
            card_id INTEGER,
            source TEXT DEFAULT '线下' CHECK(source IN ('线上', '线下')),  -- 数据来源
            transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            notes TEXT,
            FOREIGN KEY (customer_id) REFERENCES users(id),
            FOREIGN KEY (service_id) REFERENCES services(id),
            FOREIGN KEY (technician_id) REFERENCES users(id),
            FOREIGN KEY (card_id) REFERENCES cards(id)
        )
    ''')
    
    # 添加数据来源字段到现有交易表
    cursor.execute('PRAGMA table_info(transactions)')
    trans_columns = [column[1] for column in cursor.fetchall()]
    if 'source' not in trans_columns:
        cursor.execute('ALTER TABLE transactions ADD COLUMN source TEXT DEFAULT "线下"')
    if 'customer_identifier' not in trans_columns:
        cursor.execute('ALTER TABLE transactions ADD COLUMN customer_identifier TEXT')
    
    conn.commit()
    
    # 初始化默认数据
    init_default_data(cursor, conn)
    
    conn.close()
    print("数据库初始化完成！")

def init_default_data(cursor, conn):
    """初始化默认数据：默认用户、项目等"""
    
    # 检查是否已有数据
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] > 0:
        return
    
    # 1. 创建默认用户
    default_users = [
        ('admin', '123456', 'admin', '老板', '13800000000'),
        ('tech01', '123456', 'technician', '技师01', '13800000001'),
        ('user01', '123456', 'customer', '客户01', '13800000002'),
    ]
    
    for username, password, role, name, phone in default_users:
        cursor.execute('''
            INSERT INTO users (username, password, role, name, phone)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, password, role, name, phone))
    
    # 获取刚插入的用户ID
    cursor.execute("SELECT id FROM users WHERE username = 'tech01'")
    tech_id = cursor.fetchone()[0]
    
    cursor.execute("SELECT id FROM users WHERE username = 'user01'")
    customer_id = cursor.fetchone()[0]
    
    # 2. 创建技师信息
    cursor.execute('''
        INSERT INTO technicians (user_id, work_start_time, work_end_time, max_appointments_per_day)
        VALUES (?, ?, ?, ?)
    ''', (tech_id, '09:00', '18:00', 8))
    
    # 3. 创建客户信息
    cursor.execute('''
        INSERT INTO customers (user_id, customer_id, name, tags)
        VALUES (?, ?, ?, ?)
    ''', (customer_id, 'user01', '客户01', '新客'))
    
    # 4. 创建默认项目
    default_services = [
        ('基础美甲', '美甲', 88.0, 60),
        ('法式美甲', '美甲', 128.0, 60),
        ('延长美甲', '美甲', 188.0, 90),
        ('自然款美睫', '美睫', 168.0, 60),
        ('浓密款美睫', '美睫', 228.0, 90),
        ('美甲+美睫套餐', '美甲+美睫', 288.0, 120),
    ]
    
    for name, service_type, price, duration in default_services:
        cursor.execute('''
            INSERT INTO services (name, type, price, duration)
            VALUES (?, ?, ?, ?)
        ''', (name, service_type, price, duration))
    
    conn.commit()

def get_db_connection():
    """获取数据库连接，允许跨线程使用"""
    return sqlite3.connect(DB_NAME, check_same_thread=False)
