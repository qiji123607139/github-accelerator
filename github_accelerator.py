import tkinter as tk
from tkinter import ttk, messagebox
import socket
import subprocess
import os
import threading
import time
from datetime import datetime

class GitHubAccelerator:
    GITHUB_DOMAINS = [
        ("github.com", "140.82.121.4"),
        ("assets.github.com", "185.199.108.153"),
        ("github.global.ssl.fastly.net", "151.101.1.6"),
        ("raw.githubusercontent.com", "185.199.108.133"),
        ("api.github.com", "140.82.121.5"),
    ]

    KNOWN_IPS = [
        "140.82.121.4",
        "140.82.114.4",
        "140.82.112.4",
        "140.82.121.5",
        "140.82.114.5",
        "185.199.108.153",
        "185.199.109.153",
        "185.199.110.153",
        "185.199.111.153",
        "151.101.1.6",
        "151.101.65.6",
        "151.101.129.6",
    ]

    def __init__(self, root):
        self.root = root
        self.root.title("GitHub 访问加速器")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        self.root.configure(bg="#f5f5f5")

        self.hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
        self.backup_path = r"C:\Windows\System32\drivers\etc\hosts.backup_github_accelerator"
        self.is_accelerated = False
        self.found_ips = {}

        self.setup_ui()

    def setup_ui(self):
        title_frame = tk.Frame(self.root, bg="#2c3e50", height=60)
        title_frame.pack(fill="x")
        title_frame.pack_propagate(False)

        tk.Label(
            title_frame,
            text="🐙 GitHub 访问加速器",
            font=("Microsoft YaHei", 18, "bold"),
            fg="white",
            bg="#2c3e50"
        ).place(relx=0.5, rely=0.5, anchor="center")

        main_frame = tk.Frame(self.root, bg="#f5f5f5")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        self.status_text = tk.Text(main_frame, height=8, width=60, font=("Consolas", 10),
                                    state="disabled", bg="#ecf0f1", relief="flat")
        self.status_text.pack(pady=(0, 15))

        button_frame = tk.Frame(main_frame, bg="#f5f5f5")
        button_frame.pack()

        self.scan_btn = tk.Button(
            button_frame, text="🔍 扫描可用 IP", font=("Microsoft YaHei", 11),
            command=self.scan_ips, width=14, height=2,
            bg="#3498db", fg="white", relief="raised", cursor="hand2"
        )
        self.scan_btn.grid(row=0, column=0, padx=8)

        self.apply_btn = tk.Button(
            button_frame, text="⚡ 开启加速", font=("Microsoft YaHei", 11),
            command=self.apply_hosts, width=14, height=2,
            bg="#27ae60", fg="white", relief="raised", cursor="hand2", state="disabled"
        )
        self.apply_btn.grid(row=0, column=1, padx=8)

        self.rollback_btn = tk.Button(
            button_frame, text="↩️ 恢复原状", font=("Microsoft YaHei", 11),
            command=self.rollback_hosts, width=14, height=2,
            bg="#e74c3c", fg="white", relief="raised", cursor="hand2", state="disabled"
        )
        self.rollback_btn.grid(row=0, column=2, padx=8)

        info_frame = tk.Frame(main_frame, bg="#f5f5f5")
        info_frame.pack(pady=(15, 0))

        tk.Label(
            info_frame, text="说明：",
            font=("Microsoft YaHei", 10, "bold"), bg="#f5f5f5", anchor="w"
        ).pack(anchor="w")

        tk.Label(
            info_frame,
            text="• 扫描：自动检测可用的 GitHub IP 地址\n"
                 "• 开启加速：修改 hosts 文件指向快速 IP\n"
                 "• 恢复原状：撤销所有修改\n"
                 "• 需要管理员权限运行本程序",
            font=("Microsoft YaHei", 9), bg="#f5f5f5", anchor="w", justify="left"
        ).pack(anchor="w")

        self.ip_label = tk.Label(
            main_frame, text="",
            font=("Microsoft YaHei", 9), bg="#f5f5f5", fg="#7f8c8d"
        )
        self.ip_label.pack(pady=(10, 0))

        self.progress = ttk.Progressbar(main_frame, mode="determinate", length=400)
        self.progress.pack(pady=(10, 0))
        self.progress["maximum"] = 100

    def log(self, message):
        self.status_text.config(state="normal")
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_text.insert("end", f"[{timestamp}] {message}\n")
        self.status_text.see("end")
        self.status_text.config(state="disabled")
        self.root.update()

    def ping_ip(self, ip):
        try:
            proc = subprocess.run(
                ["ping", "-n", "1", "-w", "500", ip],
                capture_output=True, text=True, timeout=2
            )
            if proc.returncode == 0:
                output = proc.stdout
                for line in output.split("\n"):
                    if "时间" in line or "time" in line.lower():
                        if "ms" in line:
                            try:
                                if "TTL" in line:
                                    time_str = line.split("时间")[1].split("ms")[0].strip()
                                else:
                                    parts = line.split("time")[1].split("ms")
                                    time_str = parts[0].strip()
                                return int(time_str)
                            except:
                                return 999
                        return 999
            return None
        except:
            return None

    def scan_ips(self):
        self.scan_btn.config(state="disabled")
        self.progress["value"] = 0
        self.found_ips = {}
        self.log("开始扫描可用的 GitHub IP...")

        def scan():
            total = len(self.KNOWN_IPS)
            for i, ip in enumerate(self.KNOWN_IPS):
                self.log(f"正在测试: {ip}")
                delay = self.ping_ip(ip)
                if delay is not None:
                    self.found_ips[ip] = delay
                    self.log(f"  ✓ {ip} - 延迟: {delay}ms")
                else:
                    self.log(f"  ✗ {ip} - 超时")
                self.progress["value"] = ((i + 1) / total) * 100
                self.root.update()

            if self.found_ips:
                best_ip = min(self.found_ips.items(), key=lambda x: x[1])
                self.log(f"\n🎉 找到 {len(self.found_ips)} 个可用 IP")
                self.log(f"最佳 IP: {best_ip[0]} (延迟: {best_ip[1]}ms)")
                self.ip_label.config(text=f"已发现 {len(self.found_ips)} 个可用 IP，最佳: {best_ip[0]}")
                self.apply_btn.config(state="normal")
            else:
                self.log("\n❌ 未找到可用的 GitHub IP")
                self.log("可能网络环境不支持加速，请检查网络连接")

            self.scan_btn.config(state="normal")

        threading.Thread(target=scan, daemon=True).start()

    def apply_hosts(self):
        if not self.found_ips:
            messagebox.showwarning("提示", "请先扫描可用 IP")
            return

        try:
            self.log("\n正在应用 hosts 修改...")

            with open(self.hosts_path, "r", encoding="utf-8") as f:
                original_content = f.read()

            with open(self.backup_path, "w", encoding="utf-8") as f:
                f.write(original_content)
            self.log("已备份原 hosts 文件")

            best_ip = min(self.found_ips.items(), key=lambda x: x[1])[0]
            self.log(f"使用最佳 IP: {best_ip}")

            github_section = "\n# GitHub Accelerator - Start\n"
            for domain, _ in self.GITHUB_DOMAINS:
                github_section += f"{best_ip} {domain}\n"
            github_section += "# GitHub Accelerator - End\n"

            if "# GitHub Accelerator - Start" in original_content:
                lines = original_content.split("\n")
                new_lines = []
                skip = False
                for line in lines:
                    if "# GitHub Accelerator - Start" in line:
                        skip = True
                        new_lines.append(github_section)
                    elif "# GitHub Accelerator - End" in line:
                        skip = False
                        continue
                    elif not skip:
                        new_lines.append(line)
                new_content = "\n".join(new_lines)
            else:
                new_content = original_content + "\n" + github_section

            with open(self.hosts_path, "w", encoding="utf-8") as f:
                f.write(new_content)
            self.log("hosts 文件已更新")

            try:
                subprocess.run(["ipconfig", "/flushdns"], capture_output=True, check=True)
                self.log("DNS 缓存已刷新")
            except:
                self.log("DNS 缓存刷新失败（可能需要管理员权限）")

            self.is_accelerated = True
            self.apply_btn.config(state="disabled")
            self.rollback_btn.config(state="normal")
            self.log("\n✅ 加速已开启！请尝试访问 GitHub")

            messagebox.showinfo("成功", f"GitHub 访问加速已开启！\n\n使用的 IP: {best_ip}\n\n请关闭浏览器后重新打开，或等待几分钟后重试。")

        except PermissionError:
            messagebox.showerror("权限错误", "需要管理员权限运行本程序！\n\n请右键点击程序，选择「以管理员身份运行」")
            self.log("❌ 权限不足，无法修改 hosts 文件")
        except Exception as e:
            messagebox.showerror("错误", f"修改 hosts 失败: {str(e)}")
            self.log(f"❌ 错误: {str(e)}")

    def rollback_hosts(self):
        try:
            if not os.path.exists(self.backup_path):
                messagebox.showwarning("提示", "未找到备份文件")
                return

            self.log("\n正在恢复原始 hosts...")

            with open(self.backup_path, "r", encoding="utf-8") as f:
                backup_content = f.read()

            with open(self.hosts_path, "w", encoding="utf-8") as f:
                f.write(backup_content)

            try:
                subprocess.run(["ipconfig", "/flushdns"], capture_output=True, check=True)
            except:
                pass

            self.is_accelerated = False
            self.apply_btn.config(state="normal")
            self.rollback_btn.config(state="disabled")
            self.log("✅ 已恢复到原始状态")

            messagebox.showinfo("成功", "已恢复到原始 hosts 设置")

        except Exception as e:
            messagebox.showerror("错误", f"恢复失败: {str(e)}")

    def on_closing(self):
        if self.is_accelerated:
            if messagebox.askyesno("退出确认", "加速已开启，确定要退出吗？"):
                self.root.destroy()
        else:
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = GitHubAccelerator(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()