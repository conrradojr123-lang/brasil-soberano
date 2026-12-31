#!/data/data/com.termux/files/usr/bin/bash
# ============================================================
# TERMUX BOOTSTRAP - Sara Shield v5.1
# Um comando so: instala, clona, sobe o sara_block e abre o Safari
# Uso: bash termux_bootstrap.sh
# ============================================================

set -e

echo "[1/8] Atualizando pacotes..."
pkg update -y && pkg upgrade -y

echo "[2/8] Instalando dependencias..."
pkg install -y python git openssh clang libffi openssl termux-api

echo "[3/8] Criando ambiente virtual..."
python -m venv ~/sara-venv
source ~/sara-venv/bin/activate

echo "[4/8] Instalando dependencias Python..."
pip install --upgrade pip
pip install fastapi uvicorn python-multipart

echo "[5/8] Clonando brasil-soberano..."
mkdir -p ~/sara-shield && cd ~/sara-shield
if [ -d "brasil-soberano" ]; then
    cd brasil-soberano && git pull
else
    git clone https://github.com/conrradojr123-lang/brasil-soberano.git
    cd brasil-soberano
fi

echo "[6/8] Configurando variaveis de ambiente..."
if [ ! -f ".env" ]; then
    cp deploy/env.template .env
    echo ""
    echo "!!! ACAO NECESSARIA !!!"
    echo "Edite o arquivo .env e defina:"
    echo "  SARA_SECRET=<gere com: openssl rand -hex 32>"
    echo "  SARA_ACCESS_CODES=<seus codigos binarios>"
    echo "  SARA_ALLOWED_IPS=<opcional>"
    echo ""
    read -p "Pressione ENTER apos editar o .env..."
fi

echo "[7/8] Subindo Uvicorn..."
export $(grep -v '^#' .env | xargs)
nohup uvicorn sara_block:app --host 0.0.0.0 --port 8000 --workers 2 > sara_block.log 2>&1 &
echo $! > sara_block.pid

sleep 3

LOCAL_IP=$(ip -4 addr show wlan0 2>/dev/null | grep -oP '(?<=inet\s)\d+\.\d+\.\d+\.\d+' | head -1)
if [ -z "$LOCAL_IP" ]; then
    LOCAL_IP=$(ip -4 addr show | grep -oP '(?<=inet\s)\d+\.\d+\.\d+\.\d+' | grep -v 127.0.0.1 | head -1)
fi
DASHBOARD_URL="http://$LOCAL_IP:8000/painel/sara_dashboard.html"
STATUS_URL="http://$LOCAL_IP:8000/sara/status"

echo "[8/8] Abrindo painel no Safari do iPhone..."
termux-open-url "$DASHBOARD_URL" 2>/dev/null || termux-open-url "http://localhost:8000/sara/status"

echo ""
echo "============================================================"
echo " SARA BLOCK NO AR"
echo " PID: $(cat sara_block.pid)"
echo " Porta: 8000"
echo " IP local: $LOCAL_IP"
echo " Painel: $DASHBOARD_URL"
echo " Status: $STATUS_URL"
echo " Log: ~/sara-shield/brasil-soberano/sara_block.log"
echo "============================================================"
echo ""
echo "Para parar: kill $(cat sara_block.pid)"
echo "Para reiniciar: bash termux_bootstrap.sh"
echo "Obs: instale o app Termux:API na Play Store pro termux-open-url funcionar"