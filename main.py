# -*- coding: utf-8 -*-
"""
IP地址与屏幕截图工具
双击运行后自动获取本机IP地址（内网+公网）并截取当前屏幕截图。
"""

import os
import socket
import threading
from datetime import datetime

import requests
from PIL import ImageGrab, ImageTk, Image
import tkinter as tk
from tkinter import ttk, messagebox, filedialog


# ============================================================
#  数据采集层
# ============================================================

def get_local_ip():
    """获取本机内网 IP 地址"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def get_hostname():
    """获取主机名"""
    try:
        return socket.gethostname()
    except Exception:
        return "未知"


def get_public_ip():
    """获取公网 IP 地址（通过多个 API 轮询）"""
    apis = [
        ("https://api.ipify.org?format=json", "ip"),
        ("https://httpbin.org/ip", "origin"),
        ("https://api.ip.sb/ip", ""),
    ]
    for url, key in apis:
        try:
            resp = requests.get(url, timeout=5)
            if key:
                return resp.json()[key].split(",")[0].strip()
            else:
                return resp.text.strip()
        except Exception:
            continue
    return "获取失败（请检查网络）"


def take_screenshot():
    """截取当前屏幕"""
    try:
        screenshot = ImageGrab.grab()
        return screenshot
    except Exception as e:
        print(f"截图失败: {e}")
        return None


# ============================================================
#  GUI 界面层
# ============================================================

class App:
    def __init__(self, root):
        self.root = root
        self.screenshot = None
        self.screenshot_photo = None

        # ---- 先截图（在窗口显示之前，避免截到自身）----
        self.screenshot = take_screenshot()

        # ---- 获取本机 IP（同步，很快）----
        self.local_ip = get_local_ip()
        self.hostname = get_hostname()
        self.public_ip = "获取中..."
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # ---- 构建界面 ----
        self._setup_style()
        self._build_ui()

        # ---- 异步获取公网 IP ----
        threading.Thread(target=self._fetch_public_ip, daemon=True).start()

    # ----------------------------------------------------------
    #  样式
    # ----------------------------------------------------------
    def _setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        # 主背景
        BG = "#f0f4f8"
        CARD_BG = "#ffffff"
        ACCENT = "#2563eb"
        TEXT = "#1e293b"
        SUBTEXT = "#64748b"

        self.colors = {
            "bg": BG,
            "card": CARD_BG,
            "accent": ACCENT,
            "text": TEXT,
            "subtext": SUBTEXT,
        }

        style.configure("Main.TFrame", background=BG)
        style.configure("Card.TFrame", background=CARD_BG)
        style.configure("Title.TLabel", background=BG, foreground=TEXT,
                        font=("Microsoft YaHei UI", 18, "bold"))
        style.configure("Subtitle.TLabel", background=BG, foreground=SUBTEXT,
                        font=("Microsoft YaHei UI", 10))
        style.configure("CardTitle.TLabel", background=CARD_BG, foreground=ACCENT,
                        font=("Microsoft YaHei UI", 12, "bold"))
        style.configure("InfoLabel.TLabel", background=CARD_BG, foreground=SUBTEXT,
                        font=("Microsoft YaHei UI", 10))
        style.configure("InfoValue.TLabel", background=CARD_BG, foreground=TEXT,
                        font=("Consolas", 13, "bold"))

        # 按钮
        style.configure("Accent.TButton", font=("Microsoft YaHei UI", 10),
                        padding=(16, 8))
        style.configure("Normal.TButton", font=("Microsoft YaHei UI", 10),
                        padding=(16, 8))

    # ----------------------------------------------------------
    #  构建 UI
    # ----------------------------------------------------------
    def _build_ui(self):
        self.root.configure(bg=self.colors["bg"])
        self.root.title("IP地址与屏幕截图工具")
        self.root.geometry("960x680")
        self.root.minsize(800, 580)
        self.root.iconbitmap(default="")

        # 主容器
        main = ttk.Frame(self.root, style="Main.TFrame")
        main.pack(fill="both", expand=True, padx=24, pady=20)

        # ---- 顶部标题 ----
        header = ttk.Frame(main, style="Main.TFrame")
        header.pack(fill="x", pady=(0, 16))

        ttk.Label(header, text="🖥️  IP地址与屏幕截图工具",
                  style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="自动获取本机网络信息并截取当前屏幕",
                  style="Subtitle.TLabel").pack(anchor="w", pady=(2, 0))

        # ---- 信息卡片 ----
        info_card = tk.Frame(main, bg=self.colors["card"], relief="flat",
                             highlightbackground="#e2e8f0", highlightthickness=1,
                             bd=0)
        info_card.pack(fill="x", pady=(0, 16))
        info_inner = ttk.Frame(info_card, style="Card.TFrame")
        info_inner.pack(fill="x", padx=20, pady=16)

        ttk.Label(info_inner, text="📋 网络信息", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 10))

        # 信息行
        self.ip_labels = {}
        rows = [
            ("local_ip",   "本机内网 IP"),
            ("public_ip",  "公网 IP"),
            ("hostname",   "主机名"),
            ("timestamp",  "获取时间"),
        ]
        for key, label in rows:
            row = ttk.Frame(info_inner, style="Card.TFrame")
            row.pack(fill="x", pady=3)
            ttk.Label(row, text=label, style="InfoLabel.TLabel",
                      width=14).pack(side="left")
            val_label = ttk.Label(row, text=getattr(self, key, ""),
                                  style="InfoValue.TLabel")
            val_label.pack(side="left", padx=(8, 0))
            self.ip_labels[key] = val_label

        # ---- 截图卡片 ----
        shot_card = tk.Frame(main, bg=self.colors["card"], relief="flat",
                             highlightbackground="#e2e8f0", highlightthickness=1,
                             bd=0)
        shot_card.pack(fill="both", expand=True, pady=(0, 16))
        shot_inner = ttk.Frame(shot_card, style="Card.TFrame")
        shot_inner.pack(fill="both", expand=True, padx=20, pady=16)

        ttk.Label(shot_inner, text="📸 屏幕截图", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 10))

        self.shot_canvas = tk.Label(shot_inner, bg="#f8fafc", relief="flat")
        self.shot_canvas.pack(fill="both", expand=True)
        self._display_screenshot()

        # ---- 底部按钮 ----
        btn_frame = ttk.Frame(main, style="Main.TFrame")
        btn_frame.pack(fill="x")

        ttk.Button(btn_frame, text="💾 保存截图", style="Accent.TButton",
                   command=self.save_screenshot).pack(side="left", padx=(0, 10))
        ttk.Button(btn_frame, text="📋 复制 IP 信息", style="Normal.TButton",
                   command=self.copy_ip_info).pack(side="left", padx=(0, 10))
        ttk.Button(btn_frame, text="🔄 刷新", style="Normal.TButton",
                   command=self.refresh).pack(side="left")

        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(main, textvariable=self.status_var, style="Subtitle.TLabel").pack(anchor="w", pady=(8, 0))

    # ----------------------------------------------------------
    #  截图显示
    # ----------------------------------------------------------
    def _display_screenshot(self):
        if self.screenshot is None:
            self.shot_canvas.configure(text="截图失败", fg="#ef4444",
                                       font=("Microsoft YaHei UI", 14))
            return

        # 等待窗口渲染后获取实际尺寸再缩放
        self.root.update_idletasks()
        self.root.after(100, self._render_screenshot)

    def _render_screenshot(self):
        if self.screenshot is None:
            return

        canvas_w = max(self.shot_canvas.winfo_width(), 100)
        canvas_h = max(self.shot_canvas.winfo_height(), 100)

        img = self.screenshot.copy()
        img.thumbnail((canvas_w, canvas_h), Image.LANCZOS)
        self.screenshot_photo = ImageTk.PhotoImage(img)
        self.shot_canvas.configure(image=self.screenshot_photo, text="")

    # ----------------------------------------------------------
    #  异步获取公网 IP
    # ----------------------------------------------------------
    def _fetch_public_ip(self):
        ip = get_public_ip()
        self.root.after(0, lambda: self._update_public_ip(ip))

    def _update_public_ip(self, ip):
        self.public_ip = ip
        self.ip_labels["public_ip"].configure(text=ip)
        self.status_var.set("公网 IP 获取完成")

    # ----------------------------------------------------------
    #  按钮功能
    # ----------------------------------------------------------
    def save_screenshot(self):
        if self.screenshot is None:
            messagebox.showwarning("提示", "没有可保存的截图")
            return

        default_name = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        if not os.path.isdir(desktop):
            desktop = os.getcwd()

        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG 图片", "*.png"), ("JPEG 图片", "*.jpg")],
            initialdir=desktop,
            initialfile=default_name,
        )
        if path:
            fmt = "PNG" if path.lower().endswith(".png") else "JPEG"
            self.screenshot.save(path, fmt)
            self.status_var.set(f"已保存: {path}")
            messagebox.showinfo("保存成功", f"截图已保存到:\n{path}")

    def copy_ip_info(self):
        info = (
            f"本机内网 IP: {self.local_ip}\n"
            f"公网 IP:     {self.public_ip}\n"
            f"主机名:      {self.hostname}\n"
            f"获取时间:    {self.timestamp}"
        )
        self.root.clipboard_clear()
        self.root.clipboard_append(info)
        self.status_var.set("IP 信息已复制到剪贴板")

    def refresh(self):
        self.status_var.set("正在刷新...")
        self.root.update()

        # 刷新 IP
        self.local_ip = get_local_ip()
        self.hostname = get_hostname()
        self.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for key in ("local_ip", "hostname", "timestamp"):
            self.ip_labels[key].configure(text=getattr(self, key))

        self.ip_labels["public_ip"].configure(text="获取中...")
        self.public_ip = "获取中..."

        # 刷新截图
        self.screenshot = take_screenshot()
        self._display_screenshot()

        # 异步刷新公网 IP
        threading.Thread(target=self._fetch_public_ip, daemon=True).start()
        self.status_var.set("刷新完成")


# ============================================================
#  入口
# ============================================================

def main():
    root = tk.Tk()
    app = App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
