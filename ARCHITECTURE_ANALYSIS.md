# 架构分析与扩展性说明

## 📊 当前MVP定位

### 适用场景：**单店或少量门店（1-5家）**

当前设计是**单租户架构**（Single-Tenant），所有数据混在一个SQLite数据库里，没有门店隔离。

**适合场景**：
- ✅ 单个美甲美睫店使用
- ✅ 1-5家门店（每个门店独立部署一套）
- ✅ 日预约量：< 100单
- ✅ 同时在线用户：< 50人

---

## 🔍 技术栈限制分析

### 1. SQLite数据库

**当前限制**：
- ❌ **单文件数据库**，所有门店数据混在一起
- ❌ **并发写入限制**：SQLite在高并发下会锁表，性能急剧下降
- ❌ **无多租户隔离**：无法区分不同门店的数据
- ❌ **扩展性差**：单机数据库，无法分布式部署

**性能指标**：
- 读操作：支持数百并发
- 写操作：**< 100并发写入**就会明显卡顿
- 数据量：理论上支持TB级，但实际**< 10GB**比较稳定

### 2. Streamlit框架

**当前限制**：
- ❌ **单进程应用**：无法利用多核CPU
- ❌ **无负载均衡**：单实例运行
- ❌ **内存限制**：所有数据加载到内存
- ❌ **无水平扩展**：无法多实例部署

**性能指标**：
- 同时在线用户：**< 100人**（推荐 < 50人）
- 响应时间：简单查询 < 1秒，复杂报表可能 > 5秒

### 3. Replit部署

**免费版限制**：
- ❌ **项目休眠**：不活跃时自动停止，数据可能丢失
- ❌ **资源限制**：CPU/内存有限
- ❌ **无持久化存储**：文件可能被清空

**付费版（Hacker计划）**：
- ✅ 24小时运行
- ✅ 数据持久化
- ⚠️ 但仍受单实例限制

---

## 🚀 扩展到多店（成千上万门店）需要什么？

### 必须的大改架构

#### 1. **多租户架构（Multi-Tenant）**

**当前问题**：
```python
# 所有门店的数据混在一起
SELECT * FROM appointments WHERE customer_id = ?
# 无法区分是哪个门店的预约
```

**需要改动**：
```python
# 添加门店ID字段
CREATE TABLE appointments (
    id INTEGER PRIMARY KEY,
    store_id INTEGER NOT NULL,  # 新增：门店ID
    customer_id INTEGER NOT NULL,
    ...
)

# 所有查询都要加门店过滤
SELECT * FROM appointments 
WHERE store_id = ? AND customer_id = ?
```

**改动范围**：
- ✅ 所有数据表添加 `store_id` 字段
- ✅ 所有查询添加门店过滤
- ✅ 登录时绑定门店信息
- ✅ 权限控制增加门店隔离

#### 2. **数据库升级**

**SQLite → PostgreSQL/MySQL**

**原因**：
- SQLite不支持高并发写入（成千上万门店同时操作）
- 无法分布式部署
- 无主从复制、读写分离

**迁移方案**：
```python
# 当前：SQLite
import sqlite3
conn = sqlite3.connect("meijia_system.db")

# 升级后：PostgreSQL
import psycopg2
conn = psycopg2.connect(
    host="数据库地址",
    database="meijia_db",
    user="用户名",
    password="密码"
)
```

**改动范围**：
- ✅ 替换所有数据库连接代码
- ✅ 修改SQL语法（SQLite和PostgreSQL有差异）
- ✅ 添加连接池管理
- ✅ 配置读写分离（主库写，从库读）

#### 3. **应用架构升级**

**Streamlit单实例 → 微服务架构**

**当前架构**：
```
用户 → Streamlit单实例 → SQLite
```

**升级后架构**：
```
用户 → 负载均衡器（Nginx）
     ↓
  [API Gateway]
     ↓
  ┌─────────────┬─────────────┬─────────────┐
  │  预约服务    │  客户服务    │  报表服务    │
  │ (FastAPI)   │ (FastAPI)   │ (FastAPI)   │
  └─────────────┴─────────────┴─────────────┘
     ↓              ↓              ↓
  ┌─────────────────────────────────────┐
  │      PostgreSQL 主从集群            │
  │  (主库写，从库读，支持分库分表)      │
  └─────────────────────────────────────┘
```

**技术栈替换**：
- Streamlit → **FastAPI + React/Vue**（前后端分离）
- 或 Streamlit → **Django/Flask**（传统MVC）
- 添加 **Redis**（缓存、会话管理）
- 添加 **消息队列**（RabbitMQ/Kafka，处理异步任务）

#### 4. **部署架构升级**

**Replit → 云服务器集群**

**需要资源**：
- **应用服务器**：至少2台（负载均衡）
- **数据库服务器**：主从架构，至少2台
- **Redis服务器**：1台（缓存）
- **CDN**：静态资源加速
- **监控系统**：Prometheus + Grafana

**云服务商选择**：
- 阿里云/腾讯云（国内）
- AWS/Azure（国际）
- 自建服务器（成本高，不推荐）

**预估成本**（月）：
- 小型规模（100-500门店）：¥5,000 - ¥20,000
- 中型规模（500-2000门店）：¥20,000 - ¥50,000
- 大型规模（2000+门店）：¥50,000+

---

## 📈 架构演进路径

### 阶段1：当前MVP（单店）
```
技术栈：Streamlit + SQLite + Replit
适用：1-5家门店
成本：免费或¥100/月
```

### 阶段2：小规模多店（10-50家）
```
技术栈：Streamlit + PostgreSQL + 单服务器
改动：
- 添加store_id字段
- 升级到PostgreSQL
- 单机部署（1台服务器）
适用：10-50家门店
成本：¥500-2000/月
```

### 阶段3：中规模多店（50-500家）
```
技术栈：FastAPI + PostgreSQL主从 + 2台服务器
改动：
- 前后端分离
- 数据库主从复制
- 添加Redis缓存
适用：50-500家门店
成本：¥2000-10000/月
```

### 阶段4：大规模多店（500+家）
```
技术栈：微服务 + 数据库集群 + 多服务器
改动：
- 微服务架构
- 数据库分库分表
- 负载均衡
- 监控告警
适用：500+家门店
成本：¥10000+/月
```

---

## 💡 建议方案

### 方案A：单店独立部署（推荐MVP阶段）

**做法**：
- 每个门店独立部署一套系统
- 每个门店有自己的数据库文件
- 使用Replit或单台云服务器

**优点**：
- ✅ 数据隔离，安全
- ✅ 成本低（免费或¥100/月/店）
- ✅ 无需大改代码

**缺点**：
- ❌ 维护成本高（N个门店 = N个部署）
- ❌ 无法统一管理

**适用**：1-10家门店

### 方案B：SaaS多租户架构（推荐规模化）

**做法**：
- 一套系统服务所有门店
- 数据库层面隔离（store_id）
- 统一部署，统一管理

**优点**：
- ✅ 统一维护，成本低
- ✅ 可以统一营销、数据分析
- ✅ 易于扩展

**缺点**：
- ❌ 需要大改代码架构
- ❌ 初期投入大

**适用**：50+家门店

---

## 🔧 如果要扩展到多店，具体改动清单

### 数据库层改动（必须）

1. **添加门店表**
```sql
CREATE TABLE stores (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    address TEXT,
    phone TEXT,
    status TEXT DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

2. **所有表添加store_id**
```sql
-- 预约表
ALTER TABLE appointments ADD COLUMN store_id INTEGER;

-- 客户表（客户可能跨店，需要关联表）
CREATE TABLE store_customers (
    store_id INTEGER,
    customer_id INTEGER,
    PRIMARY KEY (store_id, customer_id)
);

-- 技师表
ALTER TABLE technicians ADD COLUMN store_id INTEGER;

-- 项目表
ALTER TABLE services ADD COLUMN store_id INTEGER;
```

3. **所有查询添加门店过滤**
```python
# 当前
cursor.execute("SELECT * FROM appointments WHERE customer_id = ?", (user_id,))

# 升级后
cursor.execute("""
    SELECT * FROM appointments 
    WHERE store_id = ? AND customer_id = ?
""", (store_id, user_id))
```

### 应用层改动（必须）

1. **登录时绑定门店**
```python
# 当前
st.session_state.user_id = user[0]
st.session_state.role = user[2]

# 升级后
st.session_state.user_id = user[0]
st.session_state.role = user[2]
st.session_state.store_id = user[3]  # 新增
```

2. **所有数据操作添加门店过滤**
```python
# 需要修改的文件：
# - appointment.py（所有函数）
# - customer.py（所有函数）
# - card.py（所有函数）
# - report.py（所有函数）
```

### 部署层改动（必须）

1. **数据库迁移**
   - SQLite → PostgreSQL
   - 数据迁移脚本
   - 连接池配置

2. **应用部署**
   - Streamlit → FastAPI + 前端
   - 或继续用Streamlit但多实例部署
   - 添加Nginx负载均衡

3. **监控和运维**
   - 日志系统
   - 性能监控
   - 告警机制

---

## ⚠️ 总结

### 当前MVP的定位

✅ **适合**：单店或少量门店（1-5家）  
✅ **技术栈够用**：SQLite + Streamlit + Replit  
✅ **成本低**：免费或¥100/月  
✅ **无需大改**：直接可用

### 扩展到多店（50+家）

❌ **必须大改**：
1. 添加多租户架构（store_id）
2. 升级数据库（PostgreSQL）
3. 重构应用架构（微服务）
4. 专业服务器部署

❌ **成本大幅上升**：¥2000+/月  
❌ **开发周期**：2-3个月（如果从当前MVP改）

### 建议

1. **MVP阶段**：先用当前架构，服务1-5家门店
2. **验证商业模式**：确认有50+门店需求
3. **再考虑重构**：投入资源做多租户架构
4. **或找专业团队**：外包给有经验的开发团队

---

**结论**：当前MVP是**单店版本**，如果要服务成千上万门店，**必须大改架构**，这不是小修小补能解决的。
