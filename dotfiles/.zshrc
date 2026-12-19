# .zshrc — Conrado, night-desk edition
# Paleta: âmbar sobre preto. Sem neon. Sem roxo. Sem dourado brilhante.
# Criado 19/12/2026 — Brasil Soberano

# ── PATH ──────────────────────────────────────────────
export PATH="$HOME/.local/bin:/usr/local/bin:$PATH"
export PATH="$HOME/.cargo/bin:$PATH"
export ZSH="$HOME/.oh-my-zsh"

# ── TEMA ──────────────────────────────────────────────
# Prompt minimalista: diretório atual + branch git + status
# Cores: texto âmbar (#d4a017), fundo preto (#0a0a0a)
PROMPT_BASE="%F{208}%~%f"
GIT_BRANCH="%F{244}%B%b%F{208}%f"
PROMPT='${PROMPT_BASE} ${GIT_BRANCH} %(?.%F{208}.%F{160})»%f '

# ── OH MY ZSH ─────────────────────────────────────────
plugins=(
  git
  zsh-autosuggestions
  zsh-syntax-highlighting
  docker
  python
  pip
  rust
  node
  npm
  gh
)

source $ZSH/oh-my-zsh.sh

# ── AUTOSUGGEST ───────────────────────────────────────
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=240'
ZSH_AUTOSUGGEST_STRATEGY=(history completion)

# ── HISTÓRICO ─────────────────────────────────────────
HISTFILE=~/.zsh_history
HISTSIZE=50000
SAVEHIST=50000
setopts HIST_IGNORE_DUPS HIST_IGNORE_SPACE SHARE_HISTORY

# ── ALIASES — SARA ────────────────────────────────────
alias sara='python3 $HOME/brasil-soberano/sara_loader.py'
alias sara-status='curl -s localhost:8080/sara/status | jq'
alias sara-atividade='curl -s localhost:8080/sara/atividade | jq'
alias sara-shield='python3 $HOME/brasil-soberano/sara_block.py'

# ── ALIASES — GITHUB ──────────────────────────────────
alias gs='git status -sb'
alias ga='git add'
alias gc='git commit -m'
alias gp='git push origin main'
alias gl='git log --oneline -10'
alias gd='git diff'
alias gb='git branch -a'

# ── ALIASES — DEV ─────────────────────────────────────
alias py='python3'
alias serve='python3 -m http.server 8000'
alias ports='lsof -i -P -n | grep LISTEN'
alias weather='curl wttr.in/Natal'

# ── ALIASES — TEIA COSMOS ─────────────────────────────
alias teia='ls $HOME/teia-cosmos-juridico/docs'
alias nucleo='open $HOME/nucleo-fisica'

# ── FUNÇÕES ───────────────────────────────────────────
# Abre o repo no browser
repo() { open "https://github.com/conrradojr123-lang/$1"; }

# Commit rápido com mensagem
qc() { git add -A && git commit -m "$1" && git push origin main; }

# Varredura de status dos quatro repos
scan() {
  for r in brasil-soberano teia-cosmos-juridico nucleo-fisica validador-cpf-brasileiro; do
    echo "=== $r ==="
    git -C $HOME/$r status -sb 2>/dev/null || echo "não clonado"
  done
}

# ── AMBIENTE ──────────────────────────────────────────
export EDITOR='nano'
export LANG='pt_BR.UTF-8'
export LC_ALL='pt_BR.UTF-8'

# ── BOAS-VINDAS ───────────────────────────────────────
echo "night-desk online — âmbar sobre preto"
