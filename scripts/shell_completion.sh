# CLI 补全脚本
_shift_fatigue() {
    local cur prev opts
    COMPREPLY=()
    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"

    opts="--mock --workload --shifts --doctors --output --format --help"

    case "${prev}" in
        --format)
            COMPREPLY=$(compgen -W "table json" -- ${cur})
            return 0
            ;;
        --workload|--shifts|--doctors|--output)
            _filedir
            return 0
            ;;
        *)
            ;;
    esac

    COMPREPLY=($(compgen -W "${opts}" -- ${cur}))
    return 0
}

complete -F _shift_fatigue shift-fatigue
complete -F _shift_fatigue python src/cli.py