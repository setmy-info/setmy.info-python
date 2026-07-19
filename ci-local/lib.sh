# Shared step functions, one per Jenkinsfile stage, derived directly from
# ../Jenkinsfile: same commands, same order, same guaranteed-cleanup pairing
# (pre-integration-test/integration-test/post-integration-test and
# pre-e2e-test/e2e-test/post-e2e-test) as Jenkins' `post { always { ... } }`
# gives for free. Meant to be sourced by the case scripts in this directory
# (feature-branch.sh, devel-branch.sh, release-branch.sh, master-branch.sh),
# not run directly.
#
# POSIX sh only: no bashisms (no `local`, no `[[ ]]`, no arrays, no
# `set -o pipefail`), so this also runs under dash/ash, not just bash.
#
# The caller must set SCRIPT_DIR (its own directory) before sourcing this
# file - lib.sh cannot reliably locate itself once sourced, $0 still refers
# to the caller.
#
# Every step below invokes ".venv/bin/python" explicitly, not bare
# "python" - a plain shell (not an "activated" one) has no reason to
# resolve "python" to this repo's own venv.

ROOT_DIR=$(cd "$SCRIPT_DIR/.." && pwd)
cd "$ROOT_DIR" || exit 1
VENV_PYTHON="$ROOT_DIR/.venv/bin/python"

step() {
  echo ""
  echo "=== $1 ==="
}

stage_inspection() {
  step "Inspection / Pre-build"
  python3 --version || return $?
  test -f README.md || return $?

  step "Inspection / Build tools"
  python3 scripts/bootstrap.py || return $?
}

stage_preparation() {
  step "Preparation"
  "$VENV_PYTHON" scripts/run_workspaces.py clean || return $?
  "$VENV_PYTHON" scripts/run_workspaces.py validate || return $?
}

stage_build() {
  step "Build / Format check"
  "$VENV_PYTHON" scripts/format_check.py || return $?

  step "Build / Lint"
  "$VENV_PYTHON" scripts/lint.py || return $?

  step "Build / Resources (profile: ci)"
  "$VENV_PYTHON" scripts/run_workspaces.py resources -- --profile ci || return $?

  step "Build / Build"
  "$VENV_PYTHON" scripts/run_workspaces.py build || return $?

  step "Build / Tooling self-tests (§7.7)"
  "$VENV_PYTHON" scripts/tooling_test.py || return $?

  step "Build / Unit tests"
  "$VENV_PYTHON" scripts/run_workspaces.py test || return $?

  step "Build / Pre-integration-test"
  "$VENV_PYTHON" scripts/run_workspaces.py pre-integration-test || return $?

  step "Build / Integration tests"
  integration_status=0
  "$VENV_PYTHON" scripts/run_workspaces.py integration-test || integration_status=$?

  # Guaranteed cleanup even if integration-test failed, matching
  # Jenkinsfile's Build-stage `post { always { ... } }`.
  step "Build / Post-integration-test (always)"
  "$VENV_PYTHON" scripts/run_workspaces.py post-integration-test

  return "$integration_status"
}

stage_e2e() {
  step "E2E / Pre-e2e-test"
  "$VENV_PYTHON" scripts/run_workspaces.py pre-e2e-test || return $?

  step "E2E / e2e tests"
  e2e_status=0
  "$VENV_PYTHON" scripts/run_workspaces.py e2e-test || e2e_status=$?

  step "E2E / Post-e2e-test (always)"
  "$VENV_PYTHON" scripts/run_workspaces.py post-e2e-test

  return "$e2e_status"
}

stage_quality() {
  step "Quality / Mutation tests"
  echo 'Put here mutation tests once a Python mutation-testing tool (e.g. mutmut) is wired in'

  step "Quality / Coverage"
  "$VENV_PYTHON" scripts/run_workspaces.py coverage || return $?

  step "Quality / Security"
  "$VENV_PYTHON" scripts/security.py || return $?

  step "Quality / Verify"
  "$VENV_PYTHON" scripts/run_workspaces.py verify || return $?

  step "Quality / Reporting site"
  "$VENV_PYTHON" scripts/sbom.py || return $?
  "$VENV_PYTHON" scripts/run_workspaces.py site || return $?
  "$VENV_PYTHON" scripts/aggregate_site.py || return $?

  step "Quality / Site deploy"
  echo 'Put here site deploy, e.g. publish site/ to an internal reports host'
}

stage_system_acceptance() {
  step "System tests"
  echo 'Put here system tests'

  step "Acceptance tests"
  echo 'Put here acceptance tests'
}

stage_package() {
  step "Package"
  "$VENV_PYTHON" scripts/run_workspaces.py package || return $?
  "$VENV_PYTHON" scripts/run_workspaces.py sign || return $?
}

# $1: "Release" or "Snapshot" (label only, matches the Jenkinsfile stage
# names) - both run the same commands, BRANCH_NAME (set by the caller) is
# what makes scripts/publish.py resolve the right version suffix.
stage_publish() {
  step "Publish / $1"
  echo "Software $1 publish steps"
  "$VENV_PYTHON" scripts/run_workspaces.py install-local || return $?
  "$VENV_PYTHON" scripts/run_workspaces.py publish || return $?
}

# $1: dev | test | prelive | live - matches Jenkinsfile's Deploy/<target>
# parallel stages exactly, including the DEPLOY_TARGET env var name.
stage_deploy() {
  step "Deploy / $1"
  DEPLOY_TARGET="$1" "$VENV_PYTHON" scripts/run_workspaces.py deploy || return $?
}

stage_tag() {
  step "Tag"
  echo 'Put here tagging steps'
}

# $1: pipeline exit status (0 = success)
notify() {
  step "post always"
  echo "Always"

  if [ "$1" -eq 0 ]; then
    echo "Build SUCCESSFUL - put real notification steps here (e.g. an email/Slack action), same role as Jenkinsfile's emailext success post step."
  else
    echo "Build FAILED - put real notification steps here (e.g. an email/Slack action), same role as Jenkinsfile's emailext failure post step."
  fi
}
