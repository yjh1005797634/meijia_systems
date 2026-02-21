# 项目目录结构说明

## 当前结构（扁平化）

```
meijia_system/
├── main.py              # 主应用入口
├── database.py          # 数据库初始化
├── login.py             # 登录模块
├── appointment.py       # 预约排班模块
├── customer.py          # 客户档案模块
├── card.py              # 卡项管理模块
├── report.py            # 报表统计模块
├── requirements.txt     # 依赖包
├── .replit              # Replit配置
├── run.bat              # 启动脚本
├── README.md            # 项目说明
├── DEPLOYMENT.md        # 部署文档
├── USER_MANUAL.md       # 使用手册
├── FAQ.md               # 常见问题
├── PROJECT_SUMMARY.md   # 项目总结
├── QUICK_TEST.md        # 测试指南
└── PROJECT_STRUCTURE.md # 本文件
```

**特点**：
- ✅ 所有文件在根目录，简单直接
- ✅ 适合小型MVP项目
- ✅ 部署方便（Replit直接识别）
- ⚠️ 文件较多时不够清晰

---

## 推荐结构（规范化）

如果需要更好的代码组织，可以重构为：

```
meijia_system/
├── app/                          # 应用主目录
│   ├── __init__.py
│   ├── main.py                   # 主应用入口
│   │
│   ├── core/                     # 核心模块
│   │   ├── __init__.py
│   │   ├── database.py           # 数据库初始化
│   │   └── config.py             # 配置文件
│   │
│   ├── auth/                     # 认证模块
│   │   ├── __init__.py
│   │   └── login.py              # 登录和权限
│   │
│   ├── modules/                   # 业务模块
│   │   ├── __init__.py
│   │   ├── appointment.py        # 预约管理
│   │   ├── customer.py           # 客户管理
│   │   ├── card.py               # 卡项管理
│   │   └── report.py             # 报表统计
│   │
│   └── utils/                    # 工具函数
│       ├── __init__.py
│       └── helpers.py            # 辅助函数
│
├── data/                         # 数据目录
│   └── .gitkeep                  # 数据库文件存放位置
│
├── docs/                         # 文档目录
│   ├── README.md                 # 项目说明
│   ├── DEPLOYMENT.md             # 部署文档
│   ├── USER_MANUAL.md            # 使用手册
│   ├── FAQ.md                    # 常见问题
│   └── API.md                    # API文档（如有）
│
├── tests/                        # 测试目录
│   ├── __init__.py
│   ├── test_appointment.py
│   ├── test_customer.py
│   └── test_card.py
│
├── requirements.txt              # 依赖包
├── .replit                       # Replit配置
├── .gitignore                    # Git忽略文件
├── run.bat                       # Windows启动脚本
└── run.sh                        # Linux/Mac启动脚本
```

**特点**：
- ✅ 结构清晰，模块化
- ✅ 易于维护和扩展
- ✅ 符合Python项目规范
- ⚠️ 需要调整导入路径
- ⚠️ 部署时需要确保路径正确

---

## 选择建议

### 保持扁平结构，如果：
- ✅ 项目规模小（<10个模块）
- ✅ 快速MVP，不需要复杂组织
- ✅ 团队只有1-2人
- ✅ 部署简单优先

### 重构为规范结构，如果：
- ✅ 计划长期维护和扩展
- ✅ 需要添加测试、API等
- ✅ 团队协作开发
- ✅ 需要更好的代码组织

---

## 重构步骤（如需要）

如果决定重构，需要：

1. **创建目录结构**
2. **移动文件到对应目录**
3. **添加 `__init__.py` 文件**
4. **修改导入路径**（如 `from app.modules.appointment import ...`）
5. **更新 `main.py` 的启动路径**
6. **测试所有功能**

---

**当前状态**：扁平结构 ✅ 适合MVP

**是否需要重构**：根据项目发展需要决定
