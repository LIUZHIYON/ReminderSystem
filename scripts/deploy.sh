#!/bin/bash
# 部署脚本 - 将项目同步到板子 (192.168.55.22)
# 用法: bash scripts/deploy.sh

BOARD_IP="192.168.1.39"
BOARD_USER="cat"
BOARD_PASS="temppwd"
REMOTE_DIR="/home/cat/reminder_system"

echo "========================================"
echo "  提醒系统 - 部署到板子"
echo "  目标: ${BOARD_USER}@${BOARD_IP}:${REMOTE_DIR}"
echo "========================================"

# 检查 sshpass
if ! command -v sshpass &>/dev/null; then
    echo "⚠️  sshpass 未安装，尝试用 ssh-copy-id 方式..."
    USE_SSHPASS=0
else
    USE_SSHPASS=1
fi

run_ssh() {
    if [ "$USE_SSHPASS" -eq 1 ]; then
        sshpass -p "${BOARD_PASS}" ssh -o StrictHostKeyChecking=no "${BOARD_USER}@${BOARD_IP}" "$@"
    else
        ssh -o StrictHostKeyChecking=no "${BOARD_USER}@${BOARD_IP}" "$@"
    fi
}

run_scp() {
    if [ "$USE_SSHPASS" -eq 1 ]; then
        sshpass -p "${BOARD_PASS}" scp -o StrictHostKeyChecking=no -r "$@"
    else
        scp -o StrictHostKeyChecking=no -r "$@"
    fi
}

# 1. 同步代码文件
echo ""
echo "[1/4] 同步 Python 代码..."
run_scp app/*.py "${BOARD_USER}@${BOARD_IP}:${REMOTE_DIR}/app/"
run_scp run.py "${BOARD_USER}@${BOARD_IP}:${REMOTE_DIR}/"

# 2. 同步模板和静态文件
echo "[2/4] 同步前端文件..."
run_ssh "mkdir -p ${REMOTE_DIR}/app/templates ${REMOTE_DIR}/app/static"
run_scp app/templates/index.html "${BOARD_USER}@${BOARD_IP}:${REMOTE_DIR}/app/templates/"
run_scp app/static/style.css "${BOARD_USER}@${BOARD_IP}:${REMOTE_DIR}/app/static/"

# 3. 确保目录存在
echo "[3/4] 创建必要目录..."
run_ssh "mkdir -p ${REMOTE_DIR}/data ${REMOTE_DIR}/audio ${REMOTE_DIR}/logs"

# 4. 重启服务
echo "[4/4] 重启提醒服务..."
run_ssh "pkill -f 'python.*run.py' 2>/dev/null; sleep 1; cd ${REMOTE_DIR} && nohup python3 run.py > logs/app.log 2>&1 &"

echo ""
echo "✅ 部署完成！"
echo "访问: http://${BOARD_IP}:5000"
echo ""
echo "查看日志: ssh cat@${BOARD_IP} 'tail -f ${REMOTE_DIR}/logs/app.log'"
echo "音频诊断: 在浏览器中点击「🔧 诊断」按钮"
