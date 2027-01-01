# Keep PATH unique so re-sourced *_profile.sh files don't duplicate entries in nested shells.
typeset -U path PATH

export ZSH="$HOME/.oh-my-zsh"

# https://github.com/ohmyzsh/ohmyzsh/wiki/Themes
ZSH_THEME="robbyrussell"

# https://github.com/ohmyzsh/ohmyzsh/wiki/Settings#omzupdate-mode
zstyle ':omz:update' mode disabled

# https://github.com/ohmyzsh/ohmyzsh/wiki/Settings#disable_untracked_files_dirty
DISABLE_UNTRACKED_FILES_DIRTY="true"

HIST_STAMPS="yyyy-mm-dd"

plugins=(z history-substring-search)

# https://github.com/agkozak/zsh-z#settings
ZSHZ_UNCOMMON=1
ZSHZ_CASE=smart

# https://github.com/zsh-users/zsh-history-substring-search#configuration
HISTORY_SUBSTRING_SEARCH_FUZZY=1
HISTORY_SUBSTRING_SEARCH_ENSURE_UNIQUE=1

source $ZSH/oh-my-zsh.sh

k8s_prompt_info() {
  local context=$(kubectl config current-context 2>/dev/null)
  if [[ -n "$context" ]]; then
    echo " %{$fg[magenta]%}k8s%{$fg[white]%}:%{$fg[cyan]%}$context%{$reset_color%}"
  fi
}

git_prompt_info() {
  local branch=$(git symbolic-ref --short HEAD 2>/dev/null)
  if [[ -n "$branch" ]]; then
    echo " %{$fg[magenta]%}git%{$fg[white]%}:%{$fg[cyan]%}$branch%{$reset_color%}"
  fi
}

PROMPT="%(?:%{$fg_bold[green]%}➜:%{$fg_bold[red]%}➜) %{$fg[yellow]%}%~%{$reset_color%}"
PROMPT+='$(k8s_prompt_info)' # Must use single quote
PROMPT+='$(git_prompt_info)' # Must use single quote
PROMPT+=" "

export LANG=en_US.UTF-8
export LC_ALL=en_US.UTF-8
export LC_CTYPE=en_US.UTF-8

alias ll="ls -lA"

alias cc="claude"
alias ccmax="claude --model fable --effort max"
alias ccfable="claude --model fable"
alias ccopus="claude --model opus"
alias ccsonnet="claude --model sonnet"
alias ccyolo="CLAUDE_CODE_RESUME_HINT_COMMAND=ccyolo blackwall claude --dangerously-skip-permissions"
ccp() { CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 claude --model sonnet --effort high --no-session-persistence --no-chrome -p "$*"; }

alias cx='codex'
alias cxmax='codex --model gpt-6-astra --config model_reasoning_effort=max'
alias cxyolo='blackwall codex --dangerously-bypass-approvals-and-sandbox'
alias cxdaybreak='codex --model gpt-daybreak-blue-latest'

# https://docs.brew.sh/Manpage#environment
export HOMEBREW_NO_ANALYTICS=1
export HOMEBREW_NO_INSECURE_REDIRECT=1
export HOMEBREW_VERIFY_ATTESTATIONS=1

# https://cli.github.com/manual/gh_help_environment
export GH_TELEMETRY=false
export GH_PAGER=cat

source /usr/local/hal-9000/playbooks/roles/hal/files/hal_profile.sh
source /usr/local/hal-9000/playbooks/roles/python/files/py_profile.sh
source /usr/local/hal-9000/playbooks/roles/node/files/node_profile.sh
source /usr/local/hal-9000/playbooks/roles/go/files/go_profile.sh
source /usr/local/hal-9000/playbooks/roles/rust/files/rust_profile.sh
source /usr/local/hal-9000/playbooks/roles/solidity/files/sol_profile.sh
source /usr/local/hal-9000/playbooks/roles/kubernetes/files/k8s_profile.sh
source /usr/local/hal-9000/playbooks/roles/aws/files/aws_profile.sh
source /usr/local/hal-9000/playbooks/roles/gcp/files/gcp_profile.sh
source /usr/local/hal-9000/playbooks/roles/terraform/files/terraform_profile.sh
source /usr/local/hal-9000/playbooks/roles/ai/files/ai_profile.sh
