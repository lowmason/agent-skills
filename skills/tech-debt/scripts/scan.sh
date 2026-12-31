#!/usr/bin/env bash
# Read-only candidate report. Ordinals are private to this exact inventory.
# Usage: scan.sh [ROOT]
set -uo pipefail
export LC_ALL=C
unset CDPATH GREP_OPTIONS RIPGREP_CONFIG_PATH

discover() {
  if (( have_rg )); then
    rg --files --hidden -0 -g '!.git' . || [[ $? == 1 ]]
  else
    find . \( -name .git -o -type d \( -name .venv -o -name venv \
      -o -name site-packages -o -name node_modules \) \) -prune -o -type f -print0
  fi
}

# A final empty record signals success, including for an empty tree. Process
# substitution alone would discard failures of the producer or sort.
inventory() {
  local path
  while IFS= read -r -d '' path; do
    [[ -n "$path" ]] || return 0
    files[total++]="$path"
  done < <(discover | sort -zu && printf '\0')
  return 2
}

# Recursive rg skips binaries. Grep uses bounded batches from find.
# Both tools supply a NUL-terminated
# path before every match. Only the subsequent line record has a numeric prefix.
search() {
  if (( have_rg )); then
    rg --no-config --no-heading --color never --sort path --hidden -g '!.git' -nH -0 -e "$query" .
  else
    grep -InHE --null -e "$query" -- "$@"
  fi
  local status=$?
  (( status <= 1 ))
}

record() {
  rows[$1]="${rows[$1]-}file=$number${2:+ line=$2} count=1"$'\n'
}

# POSIX EREs shared by both search tools and the per-line classifier.
patterns[1]='(random_state|seed)[[:space:]]*=[[:space:]]*42|(PRNGKey|random\.key|manual_seed|default_rng)\(42\)|np\.random\.seed\('
patterns[2]='/Users/|/home/|C:\\\\|read_(parquet|csv)\("/'
patterns[4]='datetime\.now\(|date\.today\(|pd\.Timestamp\("now"|pl\..*\.now\(|join_asof'
patterns[5]='\.join\('
patterns[8]='^[[:space:]]*(import|from)[[:space:]]+(pandas|pymc3?)([^A-Za-z0-9_]|$)'
patterns[9]='type:[[:space:]]*ignore|mypy:[[:space:]]*ignore-errors|:[[:space:]]*Any([^[:alnum:]_]|$)|#[[:space:]]*noqa|cast\(Any'
patterns[10]='raise NotImplementedError|TODO|FIXME|HACK'
patterns[12]="Add your description here|description = \"\"|description = ''"
patterns[13]="([Aa][Pp][Ii]_[Kk][Ee][Yy]|[Pp][Aa][Ss][Ss][Ww][Oo][Rr][Dd]|[Tt][Oo][Kk][Ee][Nn])[[:space:]]*=[[:space:]]*[\"']|[Aa][Ww][Ss]_[Ss][Ee][Cc][Rr][Ee][Tt]"
marimo='^app[[:space:]]*=[[:space:]]*marimo\.App\('
skip_join="os\\.path\\.join|['\"][^'\"]*['\"]\\.join\\(|(^|[^[:alnum:]_])str\\.join|validate[[:space:]]*="
query=$marimo
for pattern in "${patterns[@]}"; do query="$query|$pattern"; done

classify() {
  local category
  for category in "${!patterns[@]}"; do
    case "$category" in
      1) [[ "/$name" == */archive/* ]] && continue ;;
      4|5|8|9|10) [[ "$name" == *.py ]] || continue ;;
      13) [[ "$name" == *.example ]] && continue ;;
    esac
    if [[ $category == 5 && "$line" =~ $skip_join ]]; then continue; fi
    if [[ "$line" =~ ${patterns[$category]} ]]; then record "$category" "$lineno"; fi
  done
  if [[ "$name" == *.py && "$line" =~ $marimo ]]; then notebooks[number]=1; fi
}

matches() {
  local path line lineno name number index low high
  while IFS= read -r -d '' path; do
    [[ -n "$path" ]] || return 0
    IFS= read -r line || return 2
    lineno=${line%%:*}
    [[ "$lineno" =~ ^[1-9][0-9]*$ && "$line" == *:* ]] || return 2
    line=${line#*:}
    # Directory traversal may order a/b before a.txt. Look up each exact path.
    low=0 high=$total
    while (( low < high )); do
      index=$(( (low + high) / 2 ))
      if [[ ${files[index]} < "$path" ]]; then low=$((index + 1))
      else high=$index
      fi
    done
    [[ "${files[low]-}" == "$path" ]] || return 2
    name=${path#./}
    number=${ordinals[low]}
    classify
  done < <(search "$@" && printf '\0')
  return 2
}

tracked() {
  local path
  while IFS= read -r -d '' path; do
    [[ -n "$path" ]] || return 0
    tracked_paths[tracked_count++]="./$path"
  done < <(git ls-files -z | sort -zu && printf '\0')
  return 2
}

# Merge the byte-sorted lists before any filtering. A tracked path may
# be absent from the working tree or hidden by a backend's exclusions.
number_files() {
  local i=0 j=0 number=0 name
  while (( i < total || j < tracked_count )); do
    (( ++number ))
    name=${files[i]-}
    if (( j < tracked_count )) && { (( i == total )) || [[ ${tracked_paths[j]} < "$name" ]]; }; then
      name=${tracked_paths[j]}
    fi
    if [[ "$name" == "${files[i]-}" ]]; then
      ordinals[i++]=$number
      if [[ "$name" =~ (/tests?/|test_).*\.py$ ]]; then tests[test_count++]=$name; fi
    fi
    if (( ! in_git )) || [[ "$name" == "${tracked_paths[j]-}" ]]; then
      (( ++j ))
      shopt -s nocasematch
      if [[ "$name" =~ \.(ckpt|pt|pth|safetensors|pkl|joblib)$ ]]; then record 3; fi
      if [[ "$name" =~ (\.env$|\.env\.|secrets?\.|credentials|\.pem$|\.key$|id_rsa) &&
            ! "$name" =~ \.env\.(example|template) ]]; then record 13; fi
      shopt -u nocasematch
    fi
  done
  shopt -u nocasematch
}

paths() {
  local i name number base t
  shopt -s nocasematch
  for ((i=0; i<total; ++i)); do
    name=${files[i]}
    number=${ordinals[i]}
    if [[ "$name" =~ (_v[0-9]+|_old|_new|_final|_copy|_backup|_bak|/archive/|/scratch/|/deprecated/|/tmp/|\.bak$) ]]; then
      record 6
    fi
    if [[ "$name" =~ readme(\.md|\.rst|\.txt)?$ ]]; then
      if grep '[^[:space:]]' "$name" >/dev/null; then :
      elif [[ $? == 1 ]]; then
        record 11
      else return 2
      fi
    fi
    if [[ -n ${notebooks[number]-} ]]; then
      if [[ "$name" != ./notebooks/* ]]; then record 7; fi
      continue
    fi
    if [[ "$name" =~ (scratch|sandbox|playground|untitled|test_notebook).*\.ipynb$|scratchpad ]]; then
      record 7
    fi
    [[ "$name" == *.py && ! "$name" =~ (/tests?/|test_|conftest|__init__|/archive/|/scratch/) ]] || continue
    base=${name##*/}
    base=${base%.py}
    for ((t=0; t<test_count; ++t)); do
      [[ ${tests[t]} == *"test_$base"* || ${tests[t]} == *"${base}_test"* ]] && continue 2
    done
    record 14
  done
  shopt -u nocasematch
}

section() {
  printf '\n========== %s ==========\n%s' "$1" "${rows[++section_id]-}"
}

# Git can ignore an empty .git directory or a dangling link. Check the
# physical directories it searched, excluding the nearest strict ceiling.
ordinary_non_repo() {
  local dir=$PWD rest=${GIT_CEILING_DIRECTORIES-} ceiling= entry literal=0
  while [[ -n "$rest" ]]; do
    entry=${rest%%:*}
    if [[ "$rest" == *:* ]]; then rest=${rest#*:}; else rest=; fi
    # An empty element tells Git that subsequent paths need no realpath.
    if [[ -z "$entry" ]]; then literal=1; continue; fi
    [[ "$entry" == /* ]] || continue
    if (( ! literal )); then
      # Preserve trailing newlines in directory names.
      entry=$(cd -P -- "$entry" && printf '%s.' "$PWD") || continue
      entry=${entry%.}
    fi
    # Git accepts one trailing separator on a literal ancestor.
    [[ "$entry" != *// ]] || continue
    [[ "$entry" == / ]] || entry=${entry%/}
    if [[ "$PWD" == "${entry%/}/"* && ${#entry} -gt ${#ceiling} ]]; then
      ceiling=$entry
    fi
  done
  while [[ "$dir" != "$ceiling" ]]; do
    [[ ! -e "$dir/.git" && ! -L "$dir/.git" ]] || return 1
    [[ "$dir" != / ]] || break
    dir=${dir%/*}
    dir=${dir:-/}
  done
  return 0
}

# Git also returns 128 for broken metadata. Match the full C-locale
# diagnostic against each physical ancestor, stopping at any .git entry.
at_mount_boundary() {
  local mount=$PWD prefix='fatal: not a git repository (or any parent up to mount point'
  local suffix='Stopping at filesystem boundary (GIT_DISCOVERY_ACROSS_FILESYSTEM not set).'
  while [[ ! -e "$mount/.git" && ! -L "$mount/.git" ]]; do
    [[ "$1" == "$prefix $mount)"$'\n'"$suffix" ]] && return 0
    [[ "$mount" != / ]] || break
    mount=${mount%/*}
    mount=${mount:-/}
  done
  return 1
}

scan() {
  local root=${1-.} git_error
  # Even after --, Bash treats a lone dash as OLDPWD and prints its path.
  [[ "$root" == - ]] && root=./-
  [[ $# -le 1 && -d "$root" ]] && cd -P -- "$root" || return 2
  local have_rg=0 in_git=0 total=0 tracked_count=0 test_count=0 section_id=0 i
  local -a files tracked_paths ordinals notebooks rows tests
  command -v rg >/dev/null && have_rg=1
  if git_error=$(git rev-parse --git-dir 2>&1 >/dev/null); then
    in_git=1
    tracked || return 2
  else
    [[ $? == 128 && ! -e .git && ! -L .git ]] || return 2
    if [[ "$git_error" == 'fatal: not a git repository (or any of the parent directories): .git' ]]; then
      ordinary_non_repo || return 2
    else
      at_mount_boundary "$git_error" || return 2
    fi
  fi
  inventory || return 2
  number_files
  if (( have_rg )); then
    matches || return 2
  else
    for ((i=0; i<total; i+=64)); do
      matches "${files[@]:i:64}" || return 2
    done
  fi
  paths || return 2
  section "Magic seeds (prefer sum(map(ord, 'name')) — see bayesian-workflow)"
  section "Hardcoded absolute / home paths (breaks on every other machine)"
  section "Committed model artifacts (binary checkpoints and pickles; rebuild them, don't commit them)"
  section "as-of / vintage correctness (wall-clock time leaking into a pipeline)"
  section "Polars joins with no cardinality contract (validate=)"
  section "Duplicated v1/v2 scripts & abandoned approaches (DELETE candidates)"
  section "Scratch / scratchpad notebooks beside production code (.ipynb by name, marimo .py outside notebooks/)"
  section "Migration debt: pandas / PyMC imports (the stack is Polars / NumPyro)"
  section "Type-checker-silenced regions (an ignore is a deferred decision)"
  section "Unimplemented placeholders (load-bearing gaps vs throwaway stubs)"
  section "Empty or placeholder READMEs"
  section "Placeholder pyproject descriptions"
  section "Committed secrets / credentials (verify against .gitignore!)"
  section "Source modules with no obvious test (heuristic — confirm manually)"
}

if report=$(scan "$@" 2>/dev/null); then
  printf '%s\n' "$report"
else
  printf 'Scan failed. Check root and search tools.\n' >&2
  exit 2
fi
