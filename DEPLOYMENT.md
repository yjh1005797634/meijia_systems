# Replit部署教程

本教程将指导您如何在Replit平台上部署美甲美睫店预约管理系统。

## 前置准备

1. 注册Replit账号：访问 [https://replit.com](https://replit.com) 并注册账号
2. 准备GitHub账号（可选，用于代码托管）

## 部署步骤

### Step 1: 创建新Repl项目

1. 登录Replit后，点击右上角 **"Create Repl"** 按钮
2. 选择 **"Python"** 模板
3. 项目名称填写：`meijia-system`
4. 点击 **"Create Repl"**

### Step 2: 上传项目文件

**方法一：直接上传文件（推荐）**

1. 在Replit左侧文件栏，点击 **"Upload file"** 按钮
2. 依次上传以下文件：
   - `main.py`
   - `database.py`
   - `login.py`
   - `appointment.py`
   - `customer.py`
   - `card.py`
   - `report.py`
   - `requirements.txt`

**方法二：使用Git（适合有GitHub仓库）**

1. 在Replit中打开Shell（终端）
2. 执行以下命令：
```bash
git clone https://github.com/your-username/meijia-system.git
cd meijia-system
```

### Step 3: 安装依赖

1. 在Replit的Shell中执行：
```bash
pip install -r requirements.txt
```

或者直接安装：
```bash
pip install streamlit pandas
```

### Step 4: 配置启动命令

1. 在Replit左侧找到 **"Secrets"**（密钥）或点击 **"Tools"** → **"Secrets"**
2. 创建 `.replit` 文件（如果不存在），内容如下：
```
run = "streamlit run main.py --server.port=8501 --server.address=0.0.0.0"
```

或者直接在Replit的 **"Run"** 按钮旁边的配置中设置：
- **Run command**: `streamlit run main.py --server.port=8501 --server.address=0.0.0.0`

### Step 5: 运行应用

1. 点击Replit右上角的 **"Run"** 按钮
2. 等待应用启动（首次启动会自动创建数据库）
3. 在Replit右侧会显示应用运行日志
4. 点击Webview标签页，即可看到应用界面

### Step 6: 获取访问链接和二维码

1. **获取公开链接**：
   - Replit会自动生成一个公开URL，格式如：`https://meijia-system.your-username.repl.co`
   - 点击Webview右上角的 **"Open in new tab"** 获取完整URL
   - 复制该URL

2. **生成二维码**：
   - 访问在线二维码生成器：https://www.qrcode-monkey.com 或 https://qr-code-generator.com
   - 输入您的Replit应用URL
   - 下载二维码图片
   - 打印或保存二维码，客户扫码即可访问

## 配置说明

### 端口配置

- Streamlit默认端口：8501
- Replit会自动映射到公开URL
- 如需修改端口，在启动命令中修改 `--server.port=端口号`

### 数据库存储

- SQLite数据库文件 `meijia_system.db` 会保存在Replit文件系统中
- **重要**：Replit免费版在项目休眠时会清空文件，建议：
  1. 定期导出数据（使用系统内的导出功能）
  2. 升级到Replit付费版（数据持久化）
  3. 使用外部数据库（如Supabase、PlanetScale等）

### 环境变量（可选）

如需配置环境变量（如API密钥），在Replit的 **"Secrets"** 中添加：
- Key: `API_KEY`
- Value: `your-api-key`

在代码中使用：
```python
import os
api_key = os.getenv('API_KEY')
```

## 常见问题

### Q1: 应用无法启动？

**解决方案**：
1. 检查 `requirements.txt` 是否已安装
2. 查看Shell中的错误信息
3. 确认 `main.py` 文件存在且无语法错误

### Q2: 数据库文件丢失？

**解决方案**：
1. Replit免费版会在项目休眠时清空文件
2. 建议定期导出数据备份
3. 考虑升级到付费版或使用外部数据库

### Q3: 如何让应用24小时运行？

**解决方案**：
1. Replit免费版有使用限制
2. 升级到Replit付费版（Hacker计划）
3. 或使用UptimeRobot等监控服务定期ping您的应用URL

### Q4: 如何更新代码？

**解决方案**：
1. 直接在Replit编辑器中修改文件
2. 点击 **"Run"** 重新启动应用
3. 或使用Git推送更新

## 部署后检查清单

- [ ] 所有文件已上传
- [ ] 依赖已安装
- [ ] 应用可以正常启动
- [ ] 登录功能正常（测试账号：admin/123456）
- [ ] 数据库自动创建成功
- [ ] 公开URL可以访问
- [ ] 二维码已生成

## 安全建议

1. **修改默认密码**：部署后立即修改admin账号密码
2. **定期备份**：定期导出数据库备份
3. **HTTPS**：Replit自动提供HTTPS，确保使用https://访问
4. **访问控制**：考虑添加IP白名单（需要自定义实现）

## 下一步

部署成功后，您可以：
1. 分享二维码给客户使用
2. 添加更多技师和客户账号
3. 配置项目价格和卡项
4. 开始使用预约管理功能

## 技术支持

如遇到问题，请检查：
- Replit官方文档：https://docs.replit.com
- Streamlit文档：https://docs.streamlit.io
- 项目README.md文件

---

**祝您部署顺利！** 🎉
