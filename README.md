# GitHub 访问加速器

通过修改系统 Hosts 文件，加速访问 GitHub 网站和仓库。

## 功能特性

- 🔍 **自动扫描** - 检测可用的 GitHub IP 地址
- ⚡ **一键加速** - 自动选择延迟最低的 IP
- ↩️ **安全回滚** - 一键恢复原始 hosts 设置

## 使用方法

### 环境要求

- Windows 系统
- Python 3.x

### 运行程序

**方式一：双击运行**
```
双击 "启动加速器.bat" 即可自动以管理员权限启动
```

**方式二：命令行运行**
```bash
python github_accelerator.py
```

> ⚠️ 需要管理员权限运行

### 操作步骤

1. 点击 **🔍 扫描可用 IP** - 程序会自动测试多个 GitHub IP 的延迟
2. 等待扫描完成，选择延迟最低的 IP
3. 点击 **⚡ 开启加速** - 自动修改 hosts 文件
4. 打开浏览器访问 GitHub 测试效果

### 恢复原状

点击 **↩️ 恢复原状** 即可撤销所有修改。

## 修改的域名

- `github.com` - 主站
- `assets.github.com` - 静态资源
- `github.global.ssl.fastly.net` - CDN
- `raw.githubusercontent.com` - 原始文件下载
- `api.github.com` - API 接口

## 工作原理

1. 向已知的 GitHub IP 发送 ICMP ping 请求
2. 选择响应延迟最低的 IP
3. 在系统 hosts 文件中添加域名映射
4. 刷新 DNS 缓存使修改立即生效

## 项目结构

```
├── github_accelerator.py   # 主程序
├── 启动加速器.bat          # 一键启动脚本（自动管理员权限）
├── README.md               # 本文件
└── .gitignore              # Git 忽略规则
```

## 注意事项

- 本工具需要管理员权限才能修改 hosts 文件
- 部分杀毒软件可能会拦截 hosts 文件修改
- 如果加速效果不明显，可能是当前网络环境本身较稳定

## License

MIT License