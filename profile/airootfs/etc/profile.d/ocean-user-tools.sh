# Lets npm and AI command-line tools install into your home folder (no sudo).
export NPM_CONFIG_PREFIX="$HOME/.local"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) export PATH="$HOME/.local/bin:$PATH" ;; esac
