#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
XDOJ 进行中未完成题目看板。

环境变量：
- XDOJ_BASE：XDOJ 站点地址
- XDOJ_USER_ID：用户 ID
- XDOJ_COOKIE：登录 Cookie
"""

import json
import os
import sys
import threading
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import requests


BASE = os.environ.get("XDOJ_BASE", "").rstrip("/")
USER_ID = os.environ.get("XDOJ_USER_ID", "")
COOKIE = os.environ.get("XDOJ_COOKIE", "")

CONTEST_LIST_API = f"{BASE}/contest/list.do"
CONTEST_PAGE = f"{BASE}/team/contests.do"
PROBLEMS_API = f"{BASE}/contest/problems.do"


def check_config():
    missing = []

    if not BASE:
        missing.append("XDOJ_BASE")
    if not USER_ID:
        missing.append("XDOJ_USER_ID")
    if not COOKIE:
        missing.append("XDOJ_COOKIE")

    if missing:
        print("缺少环境变量：" + "、".join(missing))
        print("请参考 README.md 配置后再运行。")
        sys.exit(1)


def make_session():
    session = requests.Session()
    session.headers.update({
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/144.0.0.0 Safari/537.36"
        ),
        "Cookie": COOKIE,
        "Referer": CONTEST_PAGE,
        "Origin": BASE,
        "X-Requested-With": "XMLHttpRequest",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Accept-Language": "zh-CN,zh;q=0.9",
    })
    return session


def parse_dt(text):
    if not text:
        return None

    text = str(text).strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass

    return None


def fetch_all_contests(session):
    contests = []
    page = 1

    while page <= 20:
        data = {
            "_search": "false",
            "nd": str(int(datetime.now().timestamp() * 1000)),
            "rows": "100",
            "page": str(page),
            "sidx": "",
            "sord": "asc",
        }

        response = session.post(
            CONTEST_LIST_API,
            data=data,
            timeout=20,
        )
        response.raise_for_status()

        text = response.text.strip()
        if not text.startswith("{"):
            raise RuntimeError("竞赛列表返回内容不是 JSON，Cookie 可能已经失效。")

        obj = response.json()
        rows = obj.get("data") or obj.get("rows") or []
        if not rows:
            break

        contests.extend(rows)

        total_pages = int(obj.get("totalpages") or 1)
        if page >= total_pages:
            break

        page += 1

    return contests


def fetch_problems(session, contest_id):
    problems = []
    seen = set()
    page = 1

    while page <= 20:
        params = {
            "contestId": str(contest_id),
            "userId": USER_ID,
            "page": str(page),
            "rows": "200",
            "_search": "false",
            "nd": str(int(datetime.now().timestamp() * 1000)),
            "sidx": "",
            "sord": "asc",
        }

        response = session.get(
            PROBLEMS_API,
            params=params,
            timeout=20,
        )
        response.raise_for_status()

        text = response.text.strip()
        if not text.startswith("{"):
            break

        obj = response.json()
        rows = obj.get("data") or obj.get("rows") or []
        if not rows:
            break

        new_count = 0
        for item in rows:
            problem_id = str(item.get("id", ""))
            if problem_id in seen:
                continue

            seen.add(problem_id)

            try:
                done = int(item.get("userAcceptCount", 0)) > 0
            except (TypeError, ValueError):
                done = bool(item.get("userAcceptCount"))

            problems.append({
                "id": problem_id,
                "title": item.get("title", ""),
                "done": done,
                "categoryName": item.get("categoryName", ""),
            })
            new_count += 1

        total_pages = int(obj.get("totalpages") or 1)
        if page >= total_pages or new_count == 0:
            break

        page += 1

    return problems


def format_remain(end_dt, now):
    if not end_dt:
        return "无截止时间"

    seconds = int((end_dt - now).total_seconds())
    if seconds <= 0:
        return "已截止"

    days = seconds // 86400
    hours = (seconds % 86400) // 3600
    minutes = (seconds % 3600) // 60

    parts = []
    if days > 0:
        parts.append(f"{days}天")
    if hours > 0:
        parts.append(f"{hours}小时")
    if days == 0 and minutes > 0:
        parts.append(f"{minutes}分钟")

    return "还剩 " + "".join(parts) if parts else "还剩不到1分钟"


def build_todo_data():
    check_config()

    session = make_session()
    contests = fetch_all_contests(session)
    now = datetime.now()

    todo_contests = []

    for contest in contests:
        contest_id = contest.get("id")
        title = contest.get("title") or f"作业{contest_id}"

        start_dt = parse_dt(contest.get("startTime"))
        end_dt = parse_dt(contest.get("endTime"))

        if end_dt and end_dt <= now:
            continue
        if start_dt and start_dt > now:
            continue

        problems = fetch_problems(session, contest_id)
        undone = [item for item in problems if not item["done"]]

        if not undone:
            continue

        todo_contests.append({
            "id": contest_id,
            "title": title,
            "endTime": contest.get("endTime", ""),
            "end_dt": end_dt,
            "remainText": format_remain(end_dt, now),
            "total": len(problems),
            "doneCount": len(problems) - len(undone),
            "undone": undone,
        })

    todo_contests.sort(key=lambda item: item["end_dt"] or datetime.max)

    return {
        "generatedAt": now.strftime("%Y-%m-%d %H:%M:%S"),
        "userId": USER_ID,
        "contests": todo_contests,
    }


def build_text_report(data):
    lines = [
        f"XDOJ 进行中未完成清单（用户：{data['userId']}）",
        f"更新时间：{data['generatedAt']}",
        "=" * 50,
    ]

    if not data["contests"]:
        lines.append("当前进行中的作业已全部完成 🎉")
        return "\n".join(lines)

    for index, contest in enumerate(data["contests"], 1):
        lines.append("")
        lines.append(
            f"{index}. [{contest['id']}] {contest['title']} | "
            f"截止 {contest['endTime']}（{contest['remainText']}）"
        )
        lines.append(
            f"   完成 {contest['doneCount']}/{contest['total']}，"
            f"未完成 {len(contest['undone'])} 题："
        )

        for problem in contest["undone"]:
            lines.append(f"   - [{problem['id']}] {problem['title']}")

    return "\n".join(lines)


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>XDOJ 进行中未完成清单</title>
  <style>
    :root {
      --bg: #f8fafc;
      --card: #ffffff;
      --card2: #f1f5f9;
      --text: #1e293b;
      --muted: #64748b;
      --red: #dc2626;
      --blue: #2563eb;
      --border: #e2e8f0;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      padding: 24px;
      background: var(--bg);
      color: var(--text);
      font-family: "Microsoft YaHei", "Segoe UI", system-ui, sans-serif;
    }

    .wrap {
      max-width: 960px;
      margin: 0 auto;
    }

    header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
      margin-bottom: 20px;
      flex-wrap: wrap;
    }

    h1 {
      margin: 0;
      font-size: 22px;
      color: #0f172a;
    }

    .sub {
      color: var(--muted);
      font-size: 13px;
      margin-top: 4px;
    }

    button {
      background: var(--blue);
      color: #fff;
      border: none;
      padding: 8px 16px;
      border-radius: 8px;
      cursor: pointer;
      font-weight: 600;
      font-size: 14px;
    }

    button:hover { background: #1d4ed8; }
    button:disabled { opacity: .5; cursor: not-allowed; }

    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      margin-bottom: 16px;
      overflow: hidden;
      box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
    }

    .head {
      padding: 14px 16px;
      background: var(--card2);
      border-bottom: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
      align-items: center;
    }

    .title {
      font-size: 16px;
      font-weight: 700;
      color: #0f172a;
    }

    .meta {
      color: var(--muted);
      font-size: 13px;
      margin-top: 4px;
    }

    .pill {
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 700;
      background: #fef2f2;
      color: #b91c1c;
      border: 1px solid #fecaca;
      white-space: nowrap;
    }

    .prob {
      display: flex;
      gap: 10px;
      align-items: center;
      padding: 10px 16px;
      border-bottom: 1px solid #f1f5f9;
      font-size: 14px;
    }

    .prob:last-child { border-bottom: none; }
    .prob:hover { background: #f8fafc; }

    .x {
      color: var(--red);
      font-weight: 900;
      width: 18px;
    }

    .pid {
      color: var(--muted);
      width: 60px;
    }

    .ptitle { flex: 1; }
    .cat { color: var(--muted); font-size: 12px; }

    .empty {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 36px;
      text-align: center;
      color: var(--muted);
    }

    .err {
      background: #fef2f2;
      border: 1px solid #fecaca;
      color: #b91c1c;
      padding: 12px 16px;
      border-radius: 8px;
      margin-bottom: 16px;
    }

    .hidden { display: none; }
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div>
        <h1>进行中未完成清单</h1>
        <div class="sub">
          用户：<span id="uid"></span> · 更新时间：<span id="time">加载中...</span>
        </div>
      </div>
      <button id="btn" onclick="loadData()">刷新</button>
    </header>

    <div id="err" class="err hidden"></div>
    <div id="list"></div>
  </div>

  <script>
    function esc(value) {
      return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
      }[char]));
    }

    async function loadData() {
      const button = document.getElementById("btn");
      const errorBox = document.getElementById("err");

      button.disabled = true;
      button.textContent = "加载中...";
      errorBox.classList.add("hidden");

      try {
        const response = await fetch("/api/data");
        const data = await response.json();

        if (!response.ok || data.error) {
          throw new Error(data.error || `HTTP ${response.status}`);
        }

        document.getElementById("uid").textContent = data.userId;
        document.getElementById("time").textContent = data.generatedAt;

        const box = document.getElementById("list");

        if (!data.contests.length) {
          box.innerHTML = `
            <div class="empty">当前进行中的作业已全部完成 🎉</div>
          `;
          return;
        }

        box.innerHTML = data.contests.map(contest => `
          <div class="card">
            <div class="head">
              <div>
                <div class="title">
                  [${esc(contest.id)}] ${esc(contest.title)}
                </div>
                <div class="meta">
                  截止：${esc(contest.endTime)} ·
                  已完成 ${contest.doneCount}/${contest.total}
                </div>
              </div>
              <div class="pill">
                ${esc(contest.remainText)} ·
                未完成 ${contest.undone.length} 题
              </div>
            </div>
            ${contest.undone.map(problem => `
              <div class="prob">
                <div class="x">✘</div>
                <div class="pid">#${esc(problem.id)}</div>
                <div class="ptitle">${esc(problem.title)}</div>
                <div class="cat">${esc(problem.categoryName || "")}</div>
              </div>
            `).join("")}
          </div>
        `).join("");
      } catch (error) {
        errorBox.textContent =
          "加载失败：" + error.message + "（可能是 Cookie 失效）";
        errorBox.classList.remove("hidden");
      } finally {
        button.disabled = false;
        button.textContent = "刷新";
      }
    }

    loadData();
  </script>
</body>
</html>
"""


class DashboardHandler(BaseHTTPRequestHandler):
    """处理看板页面和数据接口。"""

    def log_message(self, fmt, *args):
        pass

    def send_response_text(self, code, body, content_type):
        if isinstance(body, str):
            body = body.encode("utf-8")

        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path

        if path in ("/", "/index.html"):
            self.send_response_text(
                200,
                HTML_PAGE,
                "text/html; charset=utf-8",
            )
            return

        if path == "/api/data":
            try:
                data = build_todo_data()
                self.send_response_text(
                    200,
                    json.dumps(data, ensure_ascii=False),
                    "application/json; charset=utf-8",
                )
            except Exception as error:
                self.send_response_text(
                    500,
                    json.dumps({"error": str(error)}, ensure_ascii=False),
                    "application/json; charset=utf-8",
                )
            return

        self.send_response_text(
            404,
            "Not Found",
            "text/plain; charset=utf-8",
        )


def run_cli():
    data = build_todo_data()
    print(build_text_report(data))


def run_server():
    check_config()

    httpd = None
    port = 8000

    for candidate_port in range(8000, 8020):
        try:
            httpd = ThreadingHTTPServer(
                ("127.0.0.1", candidate_port),
                DashboardHandler,
            )
            port = candidate_port
            break
        except OSError:
            continue

    if httpd is None:
        print("找不到可用端口。")
        return

    url = f"http://127.0.0.1:{port}"
    print(f"清单看板已启动：{url}")
    print("按 Ctrl+C 停止")

    threading.Timer(0.5, lambda: webbrowser.open(url)).start()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")


def main():
    if "--check" in sys.argv:
        run_cli()
    else:
        run_server()


if __name__ == "__main__":
    main()
