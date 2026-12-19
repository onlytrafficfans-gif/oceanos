# Ocean Terminal setup for zsh. Every tool is optional: missing ones are skipped.
[[ -o interactive ]] || return

HISTFILE=~/.zsh_history; HISTSIZE=50000; SAVEHIST=50000
setopt share_history hist_ignore_all_dups hist_reduce_blanks inc_append_history
setopt auto_cd auto_pushd pushd_ignore_dups interactive_comments
bindkey -e
bindkey '^[[A' history-beginning-search-backward
bindkey '^[[B' history-beginning-search-forward
bindkey '^[[1;5C' forward-word
bindkey '^[[1;5D' backward-word

autoload -Uz compinit && compinit -d ~/.cache/zcompdump
zstyle ':completion:*' menu select
zstyle ':completion:*' matcher-list 'm:{a-z}={A-Z}'
zstyle ':completion:*' list-colors "${(s.:.)LS_COLORS}"

_ocean_src() { [[ -r $1 ]] && source $1; }
_ocean_src /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh
_ocean_src /usr/share/fzf/key-bindings.zsh
_ocean_src /usr/share/fzf/completion.zsh
(( $+commands[zoxide] )) && eval "$(zoxide init zsh)"
if (( $+commands[starship] )); then
  export STARSHIP_CONFIG=${STARSHIP_CONFIG:-$HOME/.config/starship.toml}
  [[ -r $STARSHIP_CONFIG ]] || export STARSHIP_CONFIG=/usr/share/ocean/terminal/starship.toml
  eval "$(starship init zsh)"
fi
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#4b6b78'

if (( $+commands[eza] )); then
  alias ls='eza --icons --group-directories-first'
  alias ll='eza -l --icons --git --group-directories-first'
  alias la='eza -la --icons --git --group-directories-first'
  alias tree='eza --tree --icons'
fi
(( $+commands[bat] )) && alias cat='bat --paging=never --style=plain'
(( $+commands[btop] )) && alias top='btop'
alias grep='grep --color=auto'
alias update='sudo pacman -Syu'

ocean-help() {
  print -P "%F{6}%BOcean Terminal%b%f"
  print "  Ctrl+Shift+D / E   split right / split down     Ctrl+Shift+Z  zoom a split"
  print "  Ctrl+Shift+T       new tab                      Ctrl+Shift+\`  drop-down terminal"
  print "  Ctrl+R             search your history (fzf)    Ctrl+T        find a file (fzf)"
  print "  z <name>           jump to a folder you've used  ll / la / tree  better listings"
  print "  btop               live system monitor          fastfetch     system summary"
  print "  Typing shows grey suggestions from history: press → to accept."
}

# Welcome banner once per Ocean Terminal window (not in nested shells or scripts)
if [[ $TERM_PROGRAM == ghostty && $SHLVL -le 1 ]] && (( $+commands[fastfetch] )); then
  fastfetch
  print -P "%F{8}Type %F{6}ocean-help%F{8} for tips.%f"
fi

# Must be last
_ocean_src /usr/share/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
unfunction _ocean_src
