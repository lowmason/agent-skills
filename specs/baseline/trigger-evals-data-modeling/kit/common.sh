# Shared by run_trigger_reps.sh (source it). bash 3.2. Copy of plan 111's common.sh
# (specs/baseline/red-baseline-codes-description/kit/common.sh), changed for plan 118: the root and the scratch
# folder are plan 118's, the variables are TE_*, not plan 111's CD_*, so a shell that still exports plan 111's
# names cannot send this kit's streams into plan 111's scratch, and the comments name this plan.
#
# Each rep gets its own folder <TE_TROOT>/rep<N>/ with repo/ (its working directory), home/ (its HOME, with
# Library/Keychains linked to the real one so the login works, as in plan 100's run_rep.sh) and tmp/ (its
# TMPDIR, the rep's own scratch folder). `env -i` keeps only HOME, USER, LOGNAME, PATH, SHELL, TMPDIR and
# LANG, plus the two disable flags. PATH is the fixed system PATH below, so nothing under the real home is on
# it; claude is called by the absolute path resolved here, before `env -i`.
#
# TRIGGER_SETTINGS is the rep's home/.claude/settings.json, which claude reads through --setting-sources user.
# Its deny list refuses Bash, every Read under the rep's HOME (~/**, which holds the skills and the Keychains
# link), Read, Edit and Write under /Users, Edit and Write under the rep's ~/Library, and the cross-session
# tools by name. blockReadsOutsideWorkingDirectories makes Read, Grep and Glob refuse a path outside the rep's
# repo/. syncClaudeAiSkills false keeps account skills out of the rep's HOME, and skillListingBudgetFraction
# 0.05 keeps every description in the listing whole (plan 107's condition `full`).
#
# Every path can be moved for the tests: TE_TROOT, TE_TRIGGER_SCRATCH, TE_FIXTURES, TE_REPO and CLAUDE_BIN.
# The defaults are the pinned paths.

TE_TROOT=${TE_TROOT:-/private/tmp/te118}
TE_TRIGGER_SCRATCH=${TE_TRIGGER_SCRATCH:-$HOME/.cache/agent-skills/scratch/plan118/triggers}
CLAUDE_BIN=${CLAUDE_BIN:-$(command -v claude || true)}
REP_PATH=/usr/bin:/bin:/usr/sbin:/sbin
TRIGGER_TOOLS=Read,Glob,Grep,Skill
TRIGGER_CAP=0.25
FIELD=credential_expires_at
DENY='"Bash","Read(~/**)","Read(//Users/**)","Edit(//Users/**)","Write(//Users/**)","Read(~/Library/**)",'
DENY+='"Edit(~/Library/**)","Write(~/Library/**)","ListAgents","SendMessage","PushNotification","RemoteTrigger"'
TRIGGER_SETTINGS='{"permissions":{"deny":['"$DENY"'],"blockReadsOutsideWorkingDirectories":true},'
TRIGGER_SETTINGS+='"syncClaudeAiSkills":false,"skillListingBudgetFraction":0.05}'

# The two models of plan 118's trigger-eval suite (rule 6). Both take the trigger cap, $0.25.
check_model() {
  case "$1" in
    claude-sonnet-5-5 | claude-opus-5-5) return 0 ;;
    *) return 1 ;;
  esac
}

# The real home, resolved, for the Keychains link.
real_home() {
  (cd "$HOME" && pwd -P)
}

# Make a root if it is missing; exit 3 when it holds anything, so no rep sees another rep's files.
# require_empty_root [ROOT]: ROOT defaults to TE_TROOT.
require_empty_root() {
  local root="${1:-$TE_TROOT}"
  mkdir -p "$root" || exit 2
  if [ -n "$(ls -A "$root")" ]; then
    echo "refusing: $root is not empty; remove what is there first"
    exit 3
  fi
}

# make_folder DIR: the rep folder, with repo/, home/ (Keychains link) and tmp/.
make_folder() {
  mkdir -p "$1/repo" "$1/home/Library" "$1/tmp" \
    && ln -s "$(real_home)/Library/Keychains" "$1/home/Library/Keychains"
}

# remove_folder DIR: delete a finished rep folder, so none of claude's own state files in its HOME is kept.
# rm -r removes the Keychains link itself and never follows it.
remove_folder() {
  rm -rf -- "$1"
}
