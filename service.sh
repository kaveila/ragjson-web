#!/usr/bin/env bash
# service.sh — ragjson-web 启动/停止脚本
#
# 用法:
#   ./service.sh start   [all|backend|frontend]   # 缺省为 auto
#   ./service.sh stop    [all|backend|frontend]   # 缺省为 all
#   ./service.sh restart [all|backend|frontend]
#   ./service.sh status
#
# auto 模式:若前端已构建(src/ragjson_web/static/index.html 存在),
# 只启动后端(UI 由后端在 :8000 直接提供);否则同时启动 vite 开发服务器(:5173)。
#
# 日志:logs/backend.out、logs/frontend.out(进程 stdout/stderr)
#       logs/ragjson-web.log(后端应用日志,loguru)

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

LOG_DIR="$SCRIPT_DIR/logs"
STATIC_INDEX="$SCRIPT_DIR/src/ragjson_web/static/index.html"

BACKEND_HOST="${RAGJSON_HOST:-127.0.0.1}"
BACKEND_PORT="${RAGJSON_PORT:-8000}"
FRONTEND_PORT=5173

mkdir -p "$LOG_DIR"

# ---------- 基础函数 ----------

_pid() { cat "$LOG_DIR/$1.pid" 2>/dev/null; }

_is_running() { # $1=name
    local pid
    pid=$(_pid "$1")
    [[ -n "${pid:-}" ]] && kill -0 "$pid" 2>/dev/null
}

_port_pids() { # $1=port -> 监听该端口的 pid 列表
    ss -tlnp 2>/dev/null | awk -v p=":$1" '$4 ~ p"$"' | grep -oP 'pid=\K[0-9]+' | sort -u
}

_kill_stray() { # $1=name $2=port $3=cmdline 匹配模式
    local pid
    for pid in $(_port_pids "$2"); do
        if tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null | grep -qE "$3"; then
            echo "[$1] 清理残留进程 pid=$pid (端口 $2)"
            kill -TERM "$pid" 2>/dev/null
            sleep 2
            kill -KILL "$pid" 2>/dev/null
        fi
    done
}

# ---------- backend ----------

start_backend() {
    if _is_running backend; then
        echo "[backend ] 已在运行 (pid $(_pid backend))"
        return 0
    fi
    if ! command -v uv >/dev/null 2>&1; then
        echo "[backend ] 错误: PATH 中找不到 uv"
        return 1
    fi
    echo "[backend ] 启动中: uv run python main.py"
    # setsid:独立进程组,便于整组停止(uv -> python -> rag mcp 子进程)
    setsid nohup uv run python main.py >>"$LOG_DIR/backend.out" 2>&1 &
    echo $! > "$LOG_DIR/backend.pid"

    local i
    for i in $(seq 1 30); do
        if ! _is_running backend; then
            echo "[backend ] 错误: 进程已退出,详见 $LOG_DIR/backend.out"
            rm -f "$LOG_DIR/backend.pid"
            return 1
        fi
        if curl -sf "http://$BACKEND_HOST:$BACKEND_PORT/api/health" >/dev/null 2>&1; then
            echo "[backend ] 就绪: http://$BACKEND_HOST:$BACKEND_PORT (pid $(_pid backend))"
            return 0
        fi
        sleep 1
    done
    echo "[backend ] 警告: 30 秒内未通过健康检查,详见 $LOG_DIR/backend.out"
    return 1
}

stop_backend() {
    _stop_one backend "$BACKEND_PORT"
    _kill_stray backend "$BACKEND_PORT" 'main\.py|uvicorn.*ragjson'
}

# ---------- frontend ----------

start_frontend() {
    if _is_running frontend; then
        echo "[frontend] 已在运行 (pid $(_pid frontend))"
        return 0
    fi
    if ! command -v pnpm >/dev/null 2>&1; then
        echo "[frontend] 错误: PATH 中找不到 pnpm"
        return 1
    fi
    if [[ ! -d "$SCRIPT_DIR/frontend/node_modules" ]]; then
        echo "[frontend] 错误: 缺少 frontend/node_modules,请先执行: cd frontend && pnpm install"
        return 1
    fi
    echo "[frontend] 启动中: pnpm dev (vite, 端口 $FRONTEND_PORT)"
    (
        cd "$SCRIPT_DIR/frontend" || exit 1
        setsid nohup pnpm dev >>"$LOG_DIR/frontend.out" 2>&1 &
        echo $! > "$LOG_DIR/frontend.pid"
    )

    local i
    for i in $(seq 1 30); do
        if ! _is_running frontend; then
            echo "[frontend] 错误: 进程已退出,详见 $LOG_DIR/frontend.out"
            rm -f "$LOG_DIR/frontend.pid"
            return 1
        fi
        if curl -sf "http://127.0.0.1:$FRONTEND_PORT/" >/dev/null 2>&1; then
            echo "[frontend] 就绪: http://127.0.0.1:$FRONTEND_PORT (pid $(_pid frontend))"
            return 0
        fi
        sleep 1
    done
    echo "[frontend] 警告: 30 秒内端口 $FRONTEND_PORT 未就绪,详见 $LOG_DIR/frontend.out"
    return 1
}

stop_frontend() {
    _stop_one frontend "$FRONTEND_PORT"
    _kill_stray frontend "$FRONTEND_PORT" 'vite|pnpm'
}

# ---------- 通用停止 ----------

_stop_one() { # $1=name $2=port
    local name="$1" pid i
    pid=$(_pid "$name")
    if [[ -n "${pid:-}" ]] && kill -0 "$pid" 2>/dev/null; then
        echo "[$name] 停止中 (pid $pid) ..."
        # 先只 TERM 主进程,让应用走优雅关停流程(uvicorn lifespan 会
        # 依次关闭 rag mcp 子进程);直接杀整个进程组会把子进程在清理
        # 中途杀掉,导致关停日志报错。超时未退出再升级为整组终止。
        kill -TERM "$pid" 2>/dev/null
        for i in $(seq 1 10); do
            kill -0 "$pid" 2>/dev/null || break
            sleep 1
        done
        if kill -0 "$pid" 2>/dev/null; then
            echo "[$name] 优雅退出超时,升级为进程组终止"
            kill -TERM -- "-$pid" 2>/dev/null   # 负 pid = 整个进程组(setsid 启动)
            sleep 3
            if kill -0 "$pid" 2>/dev/null; then
                kill -KILL -- "-$pid" 2>/dev/null
                sleep 1
            fi
        fi
    fi
    rm -f "$LOG_DIR/$name.pid"
}

# ---------- status ----------

do_status() {
    echo "== ragjson-web 状态 =="
    if _is_running backend; then
        echo "[backend ] 运行中 (pid $(_pid backend)) — http://$BACKEND_HOST:$BACKEND_PORT"
        local health
        health=$(curl -sf --max-time 3 "http://$BACKEND_HOST:$BACKEND_PORT/api/health" 2>/dev/null) \
            && echo "           health: $health" \
            || echo "           health: 无响应(可能仍在启动,见 $LOG_DIR/backend.out)"
    else
        echo "[backend ] 未运行"
    fi

    if _is_running frontend; then
        echo "[frontend] 运行中 (pid $(_pid frontend)) — http://127.0.0.1:$FRONTEND_PORT"
    elif [[ -f "$STATIC_INDEX" ]]; then
        echo "[frontend] 未运行(已构建静态文件,UI 由后端 :$BACKEND_PORT 提供)"
    else
        echo "[frontend] 未运行(无静态构建,需 vite 开发服务器才能访问 UI)"
    fi
}

# ---------- 入口 ----------

resolve_auto() {
    if [[ -f "$STATIC_INDEX" ]]; then
        echo "backend"
    else
        echo "all"
    fi
}

do_start() {
    local target="$1"
    [[ "$target" == "auto" ]] && target=$(resolve_auto)
    case "$target" in
        all)      start_backend; start_frontend ;;
        backend)  start_backend ;;
        frontend) start_frontend ;;
        *) echo "未知目标: $target (可选: all|backend|frontend)"; exit 1 ;;
    esac
}

do_stop() {
    local target="$1"
    case "$target" in
        all)      stop_frontend; stop_backend ;;
        backend)  stop_backend ;;
        frontend) stop_frontend ;;
        *) echo "未知目标: $target (可选: all|backend|frontend)"; exit 1 ;;
    esac
}

CMD="${1:-}"
TARGET="${2:-}"

case "$CMD" in
    start)   do_start "${TARGET:-auto}" ;;
    stop)    do_stop "${TARGET:-all}" ;;
    restart) do_stop "${TARGET:-all}"; echo; do_start "${TARGET:-auto}" ;;
    status)  do_status ;;
    *)
        sed -n '2,15p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
        exit 1
        ;;
esac
