# XDOJ 未完成作业看板

这个工具会读取 XDOJ 中的竞赛和题目完成情况，把还没做完的题目整理成网页或文字清单。

开启通知后，还能在出现新题目或题目即将截止时通过微信提醒。

## 第一步：检查 Python

1. 打开 PowerShell 或终端，输入：

```
python --version
```

2. 如果显示 Python 版本号，并且版本为 3.8 或更高，说明已经安装成功，直接进入第二步。
3. 如果提示“不是内部或外部命令”，或者没有显示版本号，再执行下面的安装步骤：

- - 打开 Python 官网：<https://www.python.org/downloads/>。


- - 下载并安装 Python 3.8 或更高版本。


- - 安装时勾选 `Add Python to PATH`。


- - 安装完成后关闭终端，重新打开，再执行一次 `python --version`。

## 第二步：下载项目

1. 打开项目的 GitHub 仓库。
2. 点击绿色的 `Code` 按钮。
3. 选择 `Download ZIP`。
4. 解压下载的文件。
5. 进入解压后的项目文件夹。

## 第三步：安装依赖

在项目文件夹中打开 PowerShell 或终端，执行：

```
python -m pip install -r requirements.txt
```

如果下载速度较慢，可以执行：

```
python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 第四步：填写 XDOJ 配置

1. 在项目文件夹中找到 `.env.example`。
2. 复制一份，并重命名为 `.env`。
3. 用记事本或 VS Code 打开 `.env`。
4. 按下面的说明填写内容。

```
XDOJ_BASE=https://example.com/xdoj-ssm
XDOJ_USER_ID=你的学号
XDOJ_COOKIE=你的登录Cookie
```

### 获取 `XDOJ_BASE`

1. 用浏览器登录 XDOJ。
2. 查看地址栏中的网址。
3. 只保留网站根路径，不要包含具体接口。

例如地址是：

```
https://example.com/xdoj-ssm/team/contests.do
```

则填写：

```
XDOJ_BASE=https://example.com/xdoj-ssm
```

### 获取 `XDOJ_USER_ID`

1. 登录 XDOJ，进入个人信息页面，查看用户 ID。
2. 如果页面没有直接显示，按 `F12` 打开开发者工具。
3. 点击 `Network`，刷新页面。
4. 在请求地址或请求参数中找到 `userId`，复制它后面的数字。

### 获取 `XDOJ_COOKIE`

1. 登录 XDOJ。
2. 按 `F12` 打开开发者工具。
3. 点击 `Network`，然后刷新页面。
4. 点击任意一个请求。
5. 在 `Request Headers` 中找到 `Cookie`。
6. 复制 `Cookie:` 后面的全部内容。

## 第五步：运行网页看板

在项目文件夹终端中执行：

```
xdoj_monitor.py
```

程序会自动打开浏览器。如果没有自动打开，就在终端中查看显示的地址，例如：

```
http://127.0.0.1:8000
```

然后手动复制到浏览器中。

如果只想在终端查看一次文字报告，执行：

```
xdoj_monitor.py --check
```

## 第六步：开启微信通知

### 1.获取 Server酱 SendKey

1. 打开 Server酱：<https://sct.ftqq.com/>。
2. 使用微信扫码登录。
3. 按页面提示关注服务号。
4. 复制自己的 `SendKey`。

### 2.修改 `.env`

```
XDOJ_NOTIFY_ENABLED=true
XDOJ_NOTIFY_PROVIDER=serverchan
XDOJ_NOTIFY_KEY=你的SendKey
XDOJ_CHECK_INTERVAL=600
XDOJ_DEADLINE_HOURS=24
```

其中：

- `XDOJ_CHECK_INTERVAL=600` 表示每 600 秒检查一次。


- `XDOJ_DEADLINE_HOURS=24` 表示截止前 24 小时提醒。

### 3.先测试一次

```
xdoj_monitor.py --notify --once
```

如果终端显示“检查完成”，并且微信收到消息，说明配置成功。

### 4.持续运行

```
xdoj_monitor.py --notify
```

运行期间不要关闭终端窗口。

## 常见问题

### 提示缺少环境变量

确认 `.env` 文件位于项目根目录，并且已经填写 `XDOJ_BASE`、`XDOJ_USER_ID` 和 `XDOJ_COOKIE`。

### 页面提示 Cookie 失效

重新登录 XDOJ，复制最新的 Cookie，替换 `.env` 中的 `XDOJ_COOKIE`。

### 接口返回 404

检查 `XDOJ_BASE` 是否只填写到网站根路径，不要附加 `/contest/list.do`、`/team/problems.do` 等接口地址。

### 没有收到微信通知

检查 `XDOJ_NOTIFY_ENABLED` 是否为 `true`，`XDOJ_NOTIFY_KEY` 是否正确，并先运行：

```
xdoj_monitor.py --notify --once
```

### 网页无法打开

查看终端中实际显示的端口号，并确认该端口没有被其他程序占用。