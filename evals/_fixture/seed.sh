# Shared by every case's setup.sh: lays the fixture project into the run's workspace.
# Sourced, never run. The workspace is the current directory when a case's setup.sh starts.
#
#   lay_fixture <case dir>   the fixture project, then the case's overlay/ on top
#   lay_overlay <case dir>   the case's overlay/ alone, for a workspace with no plan set
#   replace_line <file> <exact old line> <new line>
#   insert_after <file> <exact line> <text to put after it, which may hold newlines>
#   delete_line <file> <exact line>
#   commit_all               one commit holding everything, so a skill that reads git has a commit
#
# Each edit names one exact line and fails the setup when that line is not there exactly once,
# so a fixture change that moves a line breaks the case loudly instead of seeding the wrong state.

fixture_root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

lay_fixture() {
  cp -R "$fixture_root/project/." .
  lay_overlay "$1"
}

lay_overlay() {
  if [ -d "$1/overlay" ]; then cp -R "$1/overlay/." .; fi
  return 0
}

_edit() {
  local mode="$1" file="$2"
  OLD="$3" NEW="${4:-}" INSERT="${5:-}" MODE="$mode" awk '
    BEGIN { n = 0 }
    $0 == ENVIRON["OLD"] {
      n++
      if (ENVIRON["MODE"] == "replace") { print ENVIRON["NEW"]; next }
      if (ENVIRON["MODE"] == "delete") { next }
      print
      print ENVIRON["INSERT"]
      next
    }
    { print }
    END { if (n != 1) exit 3 }
  ' "$file" > "$file.new" || {
    rm -f "$file.new"
    echo "seed: expected exactly one line in $file: $3" >&2
    return 1
  }
  mv "$file.new" "$file"
}

replace_line() { _edit replace "$1" "$2" "$3"; }
delete_line() { _edit delete "$1" "$2"; }
insert_after() { _edit insert "$1" "$2" "" "$3"; }

commit_all() {
  git init -q -b main 2> /dev/null || git init -q
  git -c core.autocrlf=false add -A
  git -c user.name=fixture -c user.email=fixture@example.invalid commit -q --allow-empty -m "fixture"
}

lay_code() {        # the fixture's src/ and tests/ alone: a project with code and no plan set
  cp -R "$fixture_root/project/src" "$fixture_root/project/tests" .
}
