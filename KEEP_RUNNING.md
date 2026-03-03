# 持续运行说明

## Web监控服务
- 服务脚本: `/root/.openclaw/workspace/super_monitor.py`
- 端口: 5000
- 访问: http://localhost:5000 (通过SSH隧道)

## SSH隧道命令
```bash
ssh -o ServerAliveInterval=60 -L 5000:127.0.0.1:5000 root@118.145.226.73
```

## 持续回测系统
- 脚本: `/root/.openclaw/workspace/continuous_runner.py`
- 状态: 运行中
- 当前迭代: 78次
- 目标: 达成夏普比率>=1.5, 回撤<=15%, 收益>=10%, 胜率>=55%

## 如果Web服务无法访问
1. 检查SSH隧道: `ssh -L 5000:127.0.0.1:5000 root@118.145.226.73`
2. 检查服务状态: `curl http://localhost:5000`
3. 重启服务: `cd /root/.openclaw/workspace && python super_monitor.py`

---
创建时间: 2026-03-01 12:30
