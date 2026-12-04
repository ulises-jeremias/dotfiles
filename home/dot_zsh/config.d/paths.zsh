# Keep PATH deduplicated automatically
typeset -U path PATH

# Prepend local user bin directories if present
for _dir in "$HOME/.emacs.d/bin" "$HOME/.local/bin" "$HOME/bin"; do
    [[ -d "$_dir" ]] && path=("$_dir" $path)
done
unset _dir

# Add yarn global bin to PATH if yarn is installed
if (( $+commands[yarn] )); then
    YARN_GLOBAL_BIN="$(yarn global bin 2>/dev/null)"
    [[ -n "$YARN_GLOBAL_BIN" && -d "$YARN_GLOBAL_BIN" ]] && path=("$YARN_GLOBAL_BIN" $path)
fi

# Add fnm directory to PATH and initialize fnm if installed
for _fnm_dir in "$HOME/.local/share/fnm" "$HOME/.fnm"; do
    [[ -d "$_fnm_dir" ]] && path=("$_fnm_dir" $path)
done
unset _fnm_dir

if (( $+commands[fnm] )); then
    eval "$(fnm env)"
fi

# Add pyenv directory to PATH and initialize pyenv if installed
export PYENV_ROOT="$HOME/.pyenv"
[[ -d "$PYENV_ROOT/bin" ]] && path=("$PYENV_ROOT/bin" $path)
if (( $+commands[pyenv] )); then
    eval "$(pyenv init -)"
fi

# Add Go bin directories to PATH if go is installed
if (( $+commands[go] )); then
    _go_bin="$(go env GOBIN 2>/dev/null)"
    _go_path="$(go env GOPATH 2>/dev/null)"
    [[ -n "$_go_bin" ]] && path+=("$_go_bin")
    [[ -n "$_go_path" ]] && path+=("$_go_path/bin")
    unset _go_bin _go_path
fi

# Setup direnv if installed
if (( $+commands[direnv] )); then
    eval "$(direnv hook zsh)"
fi

# Setup rbenv if installed
if (( $+commands[rbenv] )); then
    eval "$(rbenv init - zsh)"
fi

export LD_LIBRARY_PATH PATH GOPATH GOROOT
