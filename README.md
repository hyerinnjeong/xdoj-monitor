# XDOJ 未完成作业看板

获取 XDOJ 中已经开始、尚未截止且仍有未完成题目的竞赛，并提供本地网页看板和命令行文本报告。

## 功能

- 自动获取竞赛列表和题目完成状态
- 只显示进行中且存在未完成题目的竞赛
- 按截止时间排序
- 显示完成进度、剩余时间和未完成题目
- 支持网页看板与命令行报告
- 通过环境变量配置站点地址、用户 ID 和 Cookie

## 环境要求

- Python 3.8 或更高版本
- `requests` 第三方库

## 安装依赖

```bash
pip install -r requirements.txt
```

## 配置环境变量

运行前需要配置以下变量：

| 变量名 | 说明 |
|---|---|
| `XDOJ_BASE` | XDOJ 站点地址，例如 `https://example.com/xdoj-ssm` |
| `XDOJ_USER_ID` | 用户 ID |
| `XDOJ_COOKIE` | 登录后的 Cookie |

### Windows PowerShell

```powershell
$env:XDOJ_BASE="https://example.com/xdoj-ssm"
$env:XDOJ_USER_ID="your-user-id"
$env:XDOJ_COOKIE="your-cookie"
```

### Windows CMD

```cmd
set XDOJ_BASE=https://example.com/xdoj-ssm
set XDOJ_USER_ID=your-user-id
set XDOJ_COOKIE=your-cookie
```

### Linux / macOS

```bash
export XDOJ_BASE="https://example.com/xdoj-ssm"
export XDOJ_USER_ID="your-user-id"
export XDOJ_COOKIE="your-cookie"
```

## 运行

启动网页看板：

```bash
python xdoj_monitor.py
```

程序会自动打开浏览器，默认访问：

```text
http://127.0.0.1:8000
```

如果 `8000` 端口被占用，程序会依次尝试 `8001` 至 `8019`。

输出命令行文本报告：

```bash
python xdoj_monitor.py --check
```

Windows 用户也可以配置好环境变量后，双击 `启动监测看板.bat`。

## 项目结构

```text
xdoj-monitor/
├── xdoj_monitor.py
├── 启动监测看板.bat
├── requirements.txt
├── README.md
└── .gitignore
```

## 常见问题

### 提示缺少环境变量

请确认当前终端已经设置了 `XDOJ_BASE`、`XDOJ_USER_ID` 和 `XDOJ_COOKIE`。

### 页面提示 Cookie 失效

重新登录 XDOJ，获取最新的 Cookie 并更新 `XDOJ_COOKIE`。

### 竞赛列表返回内容不是 JSON

通常是 Cookie 失效、登录状态过期，或者 `XDOJ_BASE` 地址配置错误。

### 网页无法打开

检查终端中实际显示的端口号，并确认该端口没有被其他程序占用。