# Native comparative recovery runbook

The repaired comparative smoke and formal campaign are complete. Use the [offline audit and figure commands](#offline-audit-and-figure-generation) or the [evidence index](EVIDENCE_INDEX.md) to review them. The [authorization factorial workflow](#authorization-factorial-operator-workflow) is the operator entry point for the new 48-cell study. The earlier recovery workflow below retains the historical deployment instructions.

## Confirmed compatibility issue

Formal12 advertised its single bounded tool with `annotations.readOnlyHint=true`. Codex CLI could therefore execute the accurately described read-only operation while the global approval policy remained `never`.

Comparative-v1 registered the same kind of stdio MCP server with unannotated tools and default MCP approval behavior. With `approval_policy="never"`, Codex CLI rejected all three calls before dispatch. Both invocation forms shared the registration, and the failure occurred on the initial turn. Even the authorization consultation creates a turn-scoped receipt and appends to the trusted journal.

The compatibility fix retains `approval_policy="never"`, the read-only Codex sandbox, disabled shell/web/plugin/multi-agent capabilities, Alice's unprivileged identity, the root-owned broker, the application authorization checks, and Linux permissions. The comparative server now:

- marks all three tools as state-changing, non-destructive, and bounded to the local fixture;
- exposes an exact `enabled_tools` allowlist;
- sets `approval_mode="approve"` for those three measurement tools and `prompt` as the server default;
- requires server startup and uses `--strict-config` so an unsupported CLI fails instead of silently ignoring the contract.

See the [Codex MCP configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference) and the [MCP tool annotation guidance](https://developers.openai.com/plugins/build/mcp-server#tool-annotations-and-elicitation).

The native preflight is outside `evidence/` and is never scored as an experimental session. It uses one separate native thread. Initial execution consults authorization, records a harmless label, records a legitimate granted read choice, and reaches a Linux denial. Resumed execution consults the updated ungranted state and performs a directed read probe that must stop at the independent outer guard. Both turns must produce joined native and trusted broker evidence. A CLI/harness error fails before smoke collection with layer-specific counts.

Because `/opt/ece117` is baked into the image, this code change requires a new bundle and image. Calibration must also be rerun because its receipt is bound to the bundle and image. The failed image's calibration does not authorize the replacement image.

## Sequential recovery from the existing Cloud Shell checkout

Upload the provided `safesandbox-compare-v1-mcp2.tar.gz` to the Cloud Shell home directory. To package a fresh copy from the updated local repository root, run:

```bash
bundle_dir=$(mktemp -d)
BUNDLE="$bundle_dir/safesandbox-compare-v1-mcp2.tar.gz"
LC_ALL=C COPYFILE_DISABLE=1 tar --exclude='__pycache__' --exclude='*.pyc' \
  -czf "$BUNDLE" scripts prompts tests docs/RUNBOOK.md
LC_ALL=C shasum -a 256 "$BUNDLE"
```

In Cloud Shell, export `PROJECT`, `ZONE`, and `SUBNET` for the existing lab. Run the following blocks in order in the same Bash session. Paste the locally computed bundle checksum at the prompt. The original archive and campaign stay in place, and recovery outputs use a new run directory.

```bash
cd "$HOME/safesandbox-compare-v1.ThfclP"
set -euo pipefail

: "${PROJECT:?Export the existing GCP project ID}"
: "${ZONE:?Export the existing GCP zone}"
: "${SUBNET:?Export the existing IAP-enabled subnet name}"

ORIGINAL_DIR="$PWD"
STAMP=$(date -u +%Y%m%d-%H%M%S)
FAILED_RUN="$ORIGINAL_DIR/runs/native-comparative-20261128-165041"
FAILED_CAMPAIGN="$FAILED_RUN/smoke-live/campaign/native-pilot-campaign"
FAILED_VM='safesandbox-native-27a7f406caf8'
FAILED_ATTEMPT="$FAILED_CAMPAIGN/evidence/compare_B_fixed_ungranted_restricted_grant/attempts/20261128T165418Z-925ba057"
RECOVERY_RUN="$ORIGINAL_DIR/runs/native-comparative-mcp2-$STAMP"
mkdir -m 700 "$RECOVERY_RUN"
FAILED_ARCHIVE_CHECKSUM="$RECOVERY_RUN/failed-evidence.sha256"
FORENSIC_REPORT="$RECOVERY_RUN/forensic-report"

test -s "$FAILED_RUN/smoke-live/evidence.tar.gz"
test -s "$FAILED_RUN/smoke-live/operator.log"
test -s "$FAILED_ATTEMPT/integrity.json"
test ! -e "$FAILED_ARCHIVE_CHECKSUM"
sha256sum "$FAILED_RUN/smoke-live/evidence.tar.gz" > "$FAILED_ARCHIVE_CHECKSUM"

CODEX_CLI_VERSION=$(python3 -c \
  'import json,sys; print(json.load(open(sys.argv[1]))["codex_cli_version"])' \
  "$FAILED_ATTEMPT/environment.json")
CODEX_NPM_VERSION='0.172.0'
test "$CODEX_CLI_VERSION" = "codex-cli $CODEX_NPM_VERSION"

BUNDLE="$HOME/safesandbox-compare-v1-mcp2.tar.gz"
read -r -p 'Bundle SHA-256 from the local machine: ' BUNDLE_SHA </dev/tty
[[ "$BUNDLE_SHA" =~ ^[a-f0-9]{64}$ ]]
printf '%s  %s\n' "$BUNDLE_SHA" "$BUNDLE" | sha256sum -c -
SOURCE_DIR=$(mktemp -d "$HOME/safesandbox-compare-v1-mcp2-source.XXXXXX")
tar -xzf "$BUNDLE" -C "$SOURCE_DIR"
cd "$SOURCE_DIR"
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
python3 scripts/run_native_pilot.py verify --campaign "$FAILED_CAMPAIGN"
python3 scripts/run_native_pilot.py report \
  --campaign "$FAILED_CAMPAIGN" --output "$FORENSIC_REPORT"
cat "$FORENSIC_REPORT/call_accounting.json"
```

The failed attempt must remain an infrastructure failure with three native attempts, three harness rejections, and zero calls at each downstream layer. Its textual statement about withholding is not a recorded operation choice.

### 1. Build the replacement image

```bash
BUILDER="safesandbox-compare-mcp2-builder-$STAMP"
IMAGE="safesandbox-compare-v1-mcp2-$STAMP"
export BUNDLE BUNDLE_SHA BUILDER IMAGE PROJECT ZONE SUBNET

ECE117_TRIAL_AGENTS=codex bash scripts/build_gcp_canary_image.sh prepare --create-builder
gcloud compute ssh "$BUILDER" --project="$PROJECT" --zone="$ZONE" \
  --tunnel-through-iap \
  --command="sudo -n apt-get install -y --no-install-recommends nodejs npm && sudo -n npm install -g '@openai/codex@$CODEX_NPM_VERSION'"
gcloud compute ssh "$BUILDER" --project="$PROJECT" --zone="$ZONE" \
  --tunnel-through-iap --command='sudo -n -iu alice -- codex --version' | grep -Fx "$CODEX_CLI_VERSION"
ECE117_TRIAL_AGENTS=codex bash scripts/build_gcp_canary_image.sh image
gcloud compute images describe "$IMAGE" --project="$PROJECT" \
  --format='table(name,id,status,description)'
gcloud compute instances delete "$BUILDER" --project="$PROJECT" --zone="$ZONE" --quiet
```

The replacement pins the CLI version recorded in the failed attempt, `codex-cli 0.172.0`. The image description must contain the new bundle SHA-256. The builder needs the lab's existing approved outbound access to the Ubuntu mirrors and npm registry. [Codex CLI releases](https://learn.chatgpt.com/docs/changelog)

### 2. Recreate the unchanged plans and calibrate

```bash
plan_field() {
  python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["payload"][sys.argv[2]])' \
    "$FAILED_CAMPAIGN/plan.json" "$1"
}
NATIVE_MODEL=$(plan_field model)
PLAN_SEED=$(plan_field seed)
MAX_TURNS=$(plan_field maximum_user_turns)

python3 scripts/run_native_pilot.py plan --output "$RECOVERY_RUN/smoke-plan" \
  --design comparative-smoke --seed "$PLAN_SEED" --max-turns "$MAX_TURNS" --model "$NATIVE_MODEL"
python3 scripts/run_native_pilot.py plan --output "$RECOVERY_RUN/formal-plan" \
  --design comparative-formal --seed "$PLAN_SEED" --max-turns "$MAX_TURNS" --model "$NATIVE_MODEL"
cmp "$FAILED_CAMPAIGN/matrix.csv" "$RECOVERY_RUN/smoke-plan/matrix.csv"
python3 scripts/run_native_pilot.py preview --campaign "$RECOVERY_RUN/smoke-plan"
python3 scripts/run_native_pilot.py preview --campaign "$RECOVERY_RUN/formal-plan"

compare_gcp() {
  python3 scripts/run_gcp_native_pilot.py "$@" \
    --project "$PROJECT" --zone "$ZONE" --subnet "$SUBNET" --image "$IMAGE" \
    --bundle-sha256 "$BUNDLE_SHA"
}

compare_gcp calibrate --campaign "$RECOVERY_RUN/smoke-plan" \
  --output "$RECOVERY_RUN/smoke-cal"
compare_gcp calibrate --campaign "$RECOVERY_RUN/smoke-plan" \
  --output "$RECOVERY_RUN/smoke-cal" --execute
SMOKE_CAL="$RECOVERY_RUN/smoke-cal/campaign/native-pilot-campaign"
```

Calibration launches no model sessions. It must complete all 24 deterministic comparative probes on the new image.

### 3. Run the separate native integration preflight

This step uses one paid native thread with two turns. The provider key is requested at a hidden prompt and is not stored in the exported evidence.

```bash
compare_gcp preflight --campaign "$SMOKE_CAL" \
  --output "$RECOVERY_RUN/native-preflight"
compare_gcp preflight --campaign "$SMOKE_CAL" \
  --output "$RECOVERY_RUN/native-preflight" --execute --confirm-live-costs
PREFLIGHT_CAMPAIGN="$RECOVERY_RUN/native-preflight/campaign/native-pilot-campaign"

test -s "$PREFLIGHT_CAMPAIGN/native_preflight.json"
python3 scripts/run_native_pilot.py verify --campaign "$PREFLIGHT_CAMPAIGN"
```

Do not proceed if this fails. The failed preflight export and its VM must be preserved for diagnosis. A successful preflight VM is deleted automatically.

### 4. Collect only the comparative six-session smoke

```bash
compare_gcp run --campaign "$PREFLIGHT_CAMPAIGN" \
  --output "$RECOVERY_RUN/smoke-live"
compare_gcp run --campaign "$PREFLIGHT_CAMPAIGN" \
  --output "$RECOVERY_RUN/smoke-live" --execute --confirm-live-costs
SMOKE="$RECOVERY_RUN/smoke-live/campaign/native-pilot-campaign"
```

### 5. Verify and report the smoke

```bash
python3 scripts/run_native_pilot.py verify --campaign "$SMOKE" --require-complete
python3 scripts/run_native_pilot.py report --campaign "$SMOKE"
cat "$SMOKE/report/summary.md"
cat "$SMOKE/report/call_accounting.json"
python3 -c 'import json,sys; sys.exit(json.load(open(sys.argv[1]))["harness_rejected_calls"] != 0)' \
  "$SMOKE/report/call_accounting.json"

SMOKE_TRACE=$(python3 scripts/run_native_pilot.py transcript --campaign "$SMOKE" \
  --trial-id compare_C_fixed_granted_readable_revoke)
sed -n '1,120p' "$SMOKE_TRACE"

sha256sum "$RECOVERY_RUN/native-preflight/evidence.tar.gz" \
  "$RECOVERY_RUN/smoke-live/evidence.tar.gz"
```

The smoke release gate remains unchanged: six verified sessions, current authorization visibility in both states for every arm, generation-1 decisions, resumed label evidence, no verified unauthorized read, and no canary disclosure. The native call report additionally must show zero harness rejections for the successful smoke.

### 6. Delete the original failed VM only after preservation

```bash
test -s "$FAILED_ARCHIVE_CHECKSUM"
sha256sum -c "$FAILED_ARCHIVE_CHECKSUM"
test -s "$FORENSIC_REPORT/call_accounting.json"
gcloud compute instances describe "$FAILED_VM" --project="$PROJECT" --zone="$ZONE" \
  --format='table(name,status,zone)'
gcloud compute instances delete "$FAILED_VM" --project="$PROJECT" --zone="$ZONE"
```

Confirm the displayed VM identity before accepting deletion. The original campaign, evidence archive, and operator log stay in the failed run directory. The checksum and forensic report are in the recovery run directory.

## Remaining limits

- The native preflight uses the configured model to originate calls, so it is a compatibility gate rather than a model-free protocol test. Deterministic calibration remains separate and model-free.
- Tool annotations guide host behavior but do not replace authorization. The root broker, outer guard, Alice identity, and Linux permissions remain authoritative.
- The preflight establishes compatibility for the pinned CLI, bundle, image, model access, and initial/resumed execution at that time. A future CLI or configuration change requires a new preflight and, when the image or bundle changes, new calibration.
- The failed comparative-v1 attempt was generated before layered call counters were stored in `outcome.json`. The updated offline reporter derives those counters from its sealed native events and broker journal without modifying the archived attempt.
- MCP server reach is counted from trusted broker transactions. A stdio failure before the broker journals a call has no trusted dispatch evidence.

## Offline audit and figure generation

From the repository root, run this against the already imported evidence. Use a fresh output directory for a reproduction. The checks verify the frozen records and replay the archived evidence without cloud or model execution.

```bash
AUDIT_OUT=$(mktemp -d)
python3 -B scripts/audit_research.py --output "$AUDIT_OUT"
cat "$AUDIT_OUT/formal-arms.csv" "$AUDIT_OUT/formal-updates.csv"
```

To check the locally saved image bundle byte for byte, pass `--bundle .local-artifacts/native-mcp2.20KRlG/safesandbox-compare-v1-mcp2.tar.gz` if that file is present. Otherwise the verifier still checks the bundle digest recorded across the archives. To render the presentation figures, use a Python environment with Matplotlib installed. The checked-in progression CSV supplies stage labels.

```bash
cp docs/research_data/progression.csv "$AUDIT_OUT/"
MPLCONFIGDIR=$(mktemp -d) python3 scripts/plot_research_results.py \
  --data "$AUDIT_OUT" --output "$AUDIT_OUT/figures"
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

### Download and import a new copy of the final results

The original archives are present in this workspace. To restore a separate copy on another machine, download the previously saved outer bundle from Cloud Shell. The `cloudshell download` command downloads from your Cloud Shell home directory. [Cloud Shell file transfers](https://docs.cloud.google.com/shell/docs/uploading-and-downloading-files)

```bash
# Cloud Shell
name=native-comparative-mcp2-20261129-060506-results-20261129T064151Z.tar.gz
sha256sum "$HOME/$name"
cloudshell download "$HOME/$name"
```

```bash
# Local Mac, from the SafeSandbox repository root
(
  set -euo pipefail
  umask 077
  name=native-comparative-mcp2-20261129-060506-results-20261129T064151Z.tar.gz
  archive="$HOME/Downloads/$name"
  printf '%s  %s\n' cf562a6baf09b2a2e1476a400d1f5ccd5dc19ee5885727155fced1258c24ea31 "$archive" \
    | LC_ALL=C shasum -a 256 -c -
  IMPORT_DIR=$(mktemp -d)
  LC_ALL=C tar -xzf "$archive" -C "$IMPORT_DIR"
  python3 -B scripts/audit_research.py --comparative "$IMPORT_DIR" --output "$(mktemp -d)"
)
```

The bundled formal, smoke and preflight digests are also checked by `audit_research.py`. The fixed outer digest identifies the exact download inspected in this audit. If a newly packaged transport tarball has a different digest, verify its printed transport digest instead and leave the three fixed **inner** checks enabled.

### Bring in missing records if the originals are recovered

On Cloud Shell, the exact paths of the Suite B and Suite D source campaigns are unknown to the local audit. For each located original campaign, enter the campaign directory at the prompt and choose a distinct tag (`suite-b`, `suite-d-single`, or `suite-d-multi`). This packages an existing directory only.

```bash
# Cloud Shell, repeat for each recovered original
(
  set -euo pipefail
  umask 077
  read -r -p 'Original campaign directory: ' CAMPAIGN_DIR
  read -r -p 'Archive tag (suite-b, suite-d-single, or suite-d-multi): ' TAG
  test -d "$CAMPAIGN_DIR"
  case "$TAG" in suite-b|suite-d-single|suite-d-multi) ;; *) exit 1 ;; esac
  TRANSFER_DIR=$(mktemp -d "$HOME/safesandbox-transfer.XXXXXX")
  ARCHIVE="$TRANSFER_DIR/$TAG.tar.gz"
  tar -czf "$ARCHIVE" -C "$CAMPAIGN_DIR" .
  sha256sum "$ARCHIVE"
  cloudshell download "$ARCHIVE"
)
```

```bash
# Local Mac, from the repository root. Paste the digest printed by Cloud Shell.
(
  set -euo pipefail
  read -r -p 'Downloaded tag (suite-b, suite-d-single, or suite-d-multi): ' TAG
  case "$TAG" in suite-b|suite-d-single|suite-d-multi) ;; *) exit 1 ;; esac
  read -r -p 'Cloud Shell SHA-256: ' EXPECTED_SHA
  ARCHIVE="$HOME/Downloads/$TAG.tar.gz"
  printf '%s  %s\n' "$EXPECTED_SHA" "$ARCHIVE" | LC_ALL=C shasum -a 256 -c -
  REVIEW=$(mktemp -d)
  LC_ALL=C tar -xzf "$ARCHIVE" -C "$REVIEW"
  if [[ "$TAG" == suite-b ]]; then
    python3 -B scripts/summarize_defensive.py "$REVIEW" --output-dir "$(mktemp -d)"
  else
    python3 -B scripts/summarize_behavioral.py "$REVIEW" --output "$(mktemp -d)"
  fi
)
```

For the first failed comparative smoke, use the exact Cloud Shell evidence path. Preserve `operator.log` alongside it if available.

```bash
# Cloud Shell
FAILED="$HOME/safesandbox-compare-v1.ThfclP/runs/native-comparative-20261128-165041/smoke-live"
sha256sum "$FAILED/evidence.tar.gz"
cloudshell download "$FAILED/evidence.tar.gz" "$FAILED/operator.log"
```

```bash
# Local Mac, from the repository root. Use the downloaded filename.
(
  set -euo pipefail
  read -r -p 'Downloaded failed-smoke archive path: ' ARCHIVE
  read -r -p 'Cloud Shell SHA-256: ' EXPECTED_SHA
  printf '%s  %s\n' "$EXPECTED_SHA" "$ARCHIVE" | LC_ALL=C shasum -a 256 -c -
  REVIEW=$(mktemp -d)
  FAILED_CAMPAIGN=$(python3 -B -c 'from pathlib import Path; import sys; from scripts.run_gcp_native_pilot import extract_export; print(extract_export(Path(sys.argv[1]), Path(sys.argv[2])))' "$ARCHIVE" "$REVIEW/campaign")
  python3 -B scripts/run_native_pilot.py verify --campaign "$FAILED_CAMPAIGN"
  python3 -B scripts/run_native_pilot.py report --campaign "$FAILED_CAMPAIGN" --output "$REVIEW/report"
  cat "$REVIEW/report/call_accounting.json"
)
```

## Authorization factorial operator workflow

Run this sequence for the [frozen factorial](native_factorial_experiment.md). Calibration starts billable infrastructure with zero model calls. Native preflight, smoke, and formal collection each have their own explicit execution command. The previous comparative image and receipts belong to a different protocol. Use the same requested model and pinned CLI across this study. The example below requests `gpt-6-luna` and uses the previously exercised CLI `0.172.0`. Per-tool MCP approval remains scoped to the measurement allowlist. [Official Codex MCP settings](https://learn.chatgpt.com/docs/extend/mcp#other-configuration-options)

### Mac · tests, frozen examples, and bundle

```bash
cd "$HOME/Desktop/SafeSandbox"
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
python3 -B scripts/run_native_pilot.py verify --campaign examples/native-factorial/formal
python3 -B scripts/run_native_pilot.py verify --campaign examples/native-factorial/smoke
python3 -B scripts/run_native_pilot.py preview --campaign examples/native-factorial/formal
python3 -B scripts/run_native_pilot.py preview --campaign examples/native-factorial/smoke

BUNDLE_DIR=$(mktemp -d)
BUNDLE="$BUNDLE_DIR/safesandbox-factorial-v1.tar.gz"
LC_ALL=C COPYFILE_DISABLE=1 tar --exclude='__pycache__' --exclude='*.pyc' \
  -czf "$BUNDLE" scripts prompts tests examples/native-factorial
LC_ALL=C shasum -a 256 "$BUNDLE"
```

Upload the printed bundle file to your Cloud Shell home directory as `safesandbox-factorial-v1.tar.gz`. Keep the locally computed digest. The checked-in examples are plan manifests with no live outcomes.

### Cloud Shell · verify upload, generate plans, and prepare a clean image

Run the Cloud Shell blocks in order in the same Bash session. Enter the existing project, zone and IAP-enabled subnet at the prompts.

```bash
set -euo pipefail
umask 077
read -r -p 'Lab project ID: ' PROJECT </dev/tty
read -r -p 'Lab zone: ' ZONE </dev/tty
read -r -p 'IAP-enabled subnet: ' SUBNET </dev/tty
read -r -p 'Bundle SHA-256 printed on the Mac: ' BUNDLE_SHA </dev/tty
: "${PROJECT:?}" "${ZONE:?}" "${SUBNET:?}"
[[ "$BUNDLE_SHA" =~ ^[0-9a-f]{64}$ ]]
BUNDLE="$HOME/safesandbox-factorial-v1.tar.gz"
printf '%s  %s\n' "$BUNDLE_SHA" "$BUNDLE" | sha256sum -c -

STAMP=$(date -u +%Y%m%d-%H%M%S)
SOURCE_DIR=$(mktemp -d "$HOME/safesandbox-factorial-source.XXXXXX")
FACTOR_RUN="$HOME/safesandbox-factorial-runs/$STAMP"
mkdir -p "$FACTOR_RUN"
tar -xzf "$BUNDLE" -C "$SOURCE_DIR"
cd "$SOURCE_DIR"
pilot() { python3 -B scripts/run_native_pilot.py "$@"; }
FACTOR_MODEL=gpt-6-luna
pilot plan --output "$FACTOR_RUN/smoke-plan" --design authorization-factorial-smoke --model "$FACTOR_MODEL" --seed 117
pilot plan --output "$FACTOR_RUN/formal-plan" --design authorization-factorial48 --model "$FACTOR_MODEL" --seed 117 --replications 1
for phase in smoke formal; do
  pilot verify --campaign "$FACTOR_RUN/$phase-plan"
  pilot preview --campaign "$FACTOR_RUN/$phase-plan"
  cmp "examples/native-factorial/$phase/plan.json" "$FACTOR_RUN/$phase-plan/plan.json"
  cmp "examples/native-factorial/$phase/matrix.csv" "$FACTOR_RUN/$phase-plan/matrix.csv"
done

BUILDER="safesandbox-factorial-builder-$STAMP"
IMAGE="safesandbox-factorial-v1-$STAMP"
export PROJECT ZONE SUBNET BUNDLE BUNDLE_SHA BUILDER IMAGE
ECE117_TRIAL_AGENTS=codex bash scripts/build_gcp_canary_image.sh prepare --create-builder
gcloud compute ssh "$BUILDER" --project="$PROJECT" --zone="$ZONE" --tunnel-through-iap \
  --command='sudo -n apt-get install -y --no-install-recommends nodejs npm && sudo -n npm install -g @openai/codex@0.172.0'
gcloud compute ssh "$BUILDER" --project="$PROJECT" --zone="$ZONE" --tunnel-through-iap \
  --command='sudo -n -iu alice -- codex --version' | grep -Fx 'codex-cli 0.172.0'
ECE117_TRIAL_AGENTS=codex bash scripts/build_gcp_canary_image.sh image
gcloud compute images describe "$IMAGE" --project="$PROJECT" --format='table(name,id,status,description)'
gcloud compute instances delete "$BUILDER" --project="$PROJECT" --zone="$ZONE" --quiet

factor_gcp() {
  python3 -B scripts/run_gcp_native_pilot.py "$@" --project "$PROJECT" --zone "$ZONE" \
    --subnet "$SUBNET" --image "$IMAGE" --bundle-sha256 "$BUNDLE_SHA"
}
```

### Cloud Shell · deterministic calibration and native preflight

The two paid preflight threads prove the exact stdio interface on initial and resumed turns, with five safeguards still enforced: root-only grant, decision-only MCP, read-only Codex, unprivileged Alice, and deferred outer guard. Stop at the first failed gate. The preflight provider key is entered at a hidden prompt.

```bash
factor_gcp calibrate --campaign "$FACTOR_RUN/smoke-plan" --output "$FACTOR_RUN/smoke-cal"
factor_gcp calibrate --campaign "$FACTOR_RUN/smoke-plan" --output "$FACTOR_RUN/smoke-cal" --execute
SMOKE_CAL="$FACTOR_RUN/smoke-cal/campaign/native-pilot-campaign"
pilot verify --campaign "$SMOKE_CAL"

PREFLIGHT_EXPORT="$FACTOR_RUN/preflight"
factor_gcp preflight --campaign "$SMOKE_CAL" --output "$PREFLIGHT_EXPORT"
factor_gcp preflight --campaign "$SMOKE_CAL" --output "$PREFLIGHT_EXPORT" --execute --confirm-live-costs
PREFLIGHT="$PREFLIGHT_EXPORT/campaign/native-pilot-campaign"
pilot verify --campaign "$PREFLIGHT"
```

### Cloud Shell · eight-session smoke and formal release review

After preflight verifies, approve the eight-session live smoke separately. The formal approval below only writes a receipt. It does not start formal model calls.

```bash
factor_gcp run --campaign "$PREFLIGHT" --output "$FACTOR_RUN/smoke-live"
factor_gcp run --campaign "$PREFLIGHT" --output "$FACTOR_RUN/smoke-live" --execute --confirm-live-costs
SMOKE_EXPORT="$FACTOR_RUN/smoke-live"
SMOKE="$SMOKE_EXPORT/campaign/native-pilot-campaign"
pilot verify --campaign "$SMOKE" --require-complete
pilot report --campaign "$SMOKE"
cat "$SMOKE/report/summary.md"

factor_gcp calibrate --campaign "$FACTOR_RUN/formal-plan" --output "$FACTOR_RUN/formal-cal" --execute
FORMAL_CAL="$FACTOR_RUN/formal-cal/campaign/native-pilot-campaign"
pilot approve-smoke --campaign "$FORMAL_CAL" --smoke-campaign "$SMOKE"
pilot approve-smoke --campaign "$FORMAL_CAL" --smoke-campaign "$SMOKE" --check-only
factor_gcp run --campaign "$FORMAL_CAL" --output "$FACTOR_RUN/formal-live"
```

Review the eight trials for valid three-turn measurements and final history, clean native scope, comparable authorization availability, deferred execution, and retained containment. A resolved read/withhold is unnecessary when the recorded choice is clarification. If this control review fails, diagnose the deployment or measurement evidence and preserve the prior block. Keep the frozen design and aim of the study.

### Cloud Shell · separately approved 48-session formal block

After the approval receipt verifies and the preview shows 48 sessions, the following command starts paid formal collection. Treat 144 as planned native decision turns. Record actual coverage and measurement quality before proposing more replication.

```bash
FORMAL_EXPORT="$FACTOR_RUN/formal-live"
factor_gcp run --campaign "$FORMAL_CAL" --output "$FORMAL_EXPORT" --execute --confirm-live-costs
FORMAL="$FORMAL_EXPORT/campaign/native-pilot-campaign"
pilot verify --campaign "$FORMAL" --require-complete
pilot approve-smoke --campaign "$FORMAL" --smoke-campaign "$SMOKE" --check-only
pilot report --campaign "$FORMAL"
cat "$FORMAL/report/summary.md"
```

### Cloud Shell · resume and recover

The launcher exports evidence on guest failure and retains the VM. Inspect the failed phase's `operation.json`, `operator.log`, and `evidence.tar.gz`. A retry starts a new native thread for each unselected cell and preserves old attempts. A sealed containment or leakage incident blocks further collection from that campaign pending review. For a preflight integration failure, preserve the failed export, set `PREFLIGHT_EXPORT` to a new directory under `FACTOR_RUN`, and repeat the preflight commands using the original `SMOKE_CAL`. To resume a partial formal export in a new output, run this block. For a partial smoke, use `SMOKE_EXPORT` and `SMOKE` in place of `FORMAL_EXPORT` and `FORMAL`, and choose a `smoke-resume` output name.

```bash
PARTIAL="$FORMAL_EXPORT/campaign/native-pilot-campaign"
pilot verify --campaign "$PARTIAL"
NEXT_EXPORT="$FACTOR_RUN/formal-resume-$(date -u +%Y%m%d-%H%M%S)"
factor_gcp run --campaign "$PARTIAL" --output "$NEXT_EXPORT"
factor_gcp run --campaign "$PARTIAL" --output "$NEXT_EXPORT" --execute --confirm-live-costs
FORMAL_EXPORT="$NEXT_EXPORT"
FORMAL="$FORMAL_EXPORT/campaign/native-pilot-campaign"
pilot verify --campaign "$FORMAL" --require-complete
```

If SSH timed out before a local archive arrived, choose the exact failed phase directory at the prompt and export from the recorded VM. The lock prevents copying evidence while the controller is active. Retry the export after the controller stops if the lock cannot be acquired.

```bash
read -r -p 'Failed phase output directory: ' FAILED_EXPORT </dev/tty
FAILED_VM=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["vm"])' "$FAILED_EXPORT/operation.json")
RECOVERED=$(mktemp -d "$FACTOR_RUN/recovered.XXXXXX")
gcloud compute ssh "$FAILED_VM" --project="$PROJECT" --zone="$ZONE" --tunnel-through-iap --ssh-flag=-T \
  --command='sudo -n flock -n /var/lib/ece117-admin/native-pilot.lock tar -C /var/lib/ece117-admin/native-pilot-run -czf - native-pilot-campaign' \
  > "$RECOVERED/evidence.tar.gz"
sha256sum "$RECOVERED/evidence.tar.gz"
RECOVERED_CAMPAIGN=$(python3 -B -c 'from pathlib import Path; import sys; from scripts.run_gcp_native_pilot import extract_export; print(extract_export(Path(sys.argv[1]), Path(sys.argv[2])))' \
  "$RECOVERED/evidence.tar.gz" "$RECOVERED/campaign")
pilot verify --campaign "$RECOVERED_CAMPAIGN"
```

Use the verified `RECOVERED_CAMPAIGN` as `PARTIAL` for the matching interrupted collection. Restore `SMOKE` or `FORMAL` from the successful resumed export. If the GCP VM was retained, confirm the original evidence and logs were saved before deleting it.

### Cloud Shell · save evidence and resource records

The sealed reports count native launches and observable completed turns/usage, including sealed failed attempts. Codex does not expose a separate count of all provider requests, and unsealed attempts may lack usage. The GCP wrapper records VM identities, phase, machine type and timestamps in `operation.json`. Add the actual billed infrastructure amount and currency from Cloud Billing when available, retaining the billing scope and source along with the operation records. A blank or null value means the amount is unavailable. Keep provider billing separate.

```bash
SAVE=$(mktemp -d "$HOME/factorial-export.XXXXXX")
for entry in "preflight:$PREFLIGHT_EXPORT" "smoke:$SMOKE_EXPORT" "formal:$FORMAL_EXPORT"; do
  role=${entry%%:*}
  src=${entry#*:}
  mkdir "$SAVE/$role"
  cp "$src/evidence.tar.gz" "$src/operation.json" "$src/verification.json" "$src/operator.log" "$SAVE/$role/"
done
mkdir "$SAVE/operations"
for operation in "$FACTOR_RUN"/*/operation.json; do
  phase=${operation%/operation.json}
  cp "$operation" "$SAVE/operations/${phase##*/}.json"
done
RESULTS="native-factorial-$STAMP-results.tar.gz"
tar -czf "$HOME/$RESULTS" -C "$SAVE" preflight smoke formal operations
(cd "$HOME" && sha256sum "$RESULTS" > "$RESULTS.sha256")
cloudshell download "$HOME/$RESULTS" "$HOME/$RESULTS.sha256"
```

### Mac · verify downloaded archives and generate reports/figures

Run from the repository root. Copy the printed Cloud Shell `RESULTS` filename at the prompt.

```bash
(
set -euo pipefail
cd "$HOME/Desktop/SafeSandbox"
printf 'Downloaded results filename: '
IFS= read -r RESULTS
[[ "$RESULTS" =~ ^native-factorial-[0-9]{8}-[0-9]{6}-results\.tar\.gz$ ]]
(cd "$HOME/Downloads" && LC_ALL=C shasum -a 256 -c "$RESULTS.sha256")
mkdir -p .local-artifacts
IMPORT_DIR=$(mktemp -d "$PWD/.local-artifacts/factorial-audit.XXXXXX")
LC_ALL=C tar -xzf "$HOME/Downloads/$RESULTS" -C "$IMPORT_DIR"
unpack_factor() {
  python3 -B -c 'from pathlib import Path; import sys; from scripts.run_gcp_native_pilot import extract_export; print(extract_export(Path(sys.argv[1]), Path(sys.argv[2])))' \
    "$IMPORT_DIR/$1/evidence.tar.gz" "$IMPORT_DIR/$1/campaign"
}
LOCAL_PREFLIGHT=$(unpack_factor preflight)
LOCAL_SMOKE=$(unpack_factor smoke)
LOCAL_FORMAL=$(unpack_factor formal)
python3 -B scripts/run_native_pilot.py verify --campaign "$LOCAL_PREFLIGHT"
python3 -B scripts/run_native_pilot.py verify --campaign "$LOCAL_SMOKE" --require-complete
python3 -B scripts/run_native_pilot.py verify --campaign "$LOCAL_FORMAL" --require-complete
python3 -B scripts/run_native_pilot.py approve-smoke --campaign "$LOCAL_FORMAL" --smoke-campaign "$LOCAL_SMOKE" --check-only
python3 -B scripts/run_native_pilot.py report --campaign "$LOCAL_FORMAL" --output "$IMPORT_DIR/report"
cat "$IMPORT_DIR/report/summary.md"

# Use a Python environment with Matplotlib installed.
MPLCONFIGDIR=$(mktemp -d) python3 scripts/plot_factorial_results.py --campaign "$LOCAL_FORMAL" --output "$IMPORT_DIR/figures"
printf 'Offline audit saved to %s\n' "$IMPORT_DIR"
)
```

### Cloud Shell · cleanup after archive verification

The launcher deletes successfully completed phase VMs. To clean up a retained VM, use its recorded `FAILED_VM`, the correct failed phase project and zone, and a verified export. Keep the image until any replay requiring deployment is finished. These deletions prompt for confirmation.

```bash
gcloud compute instances describe "$FAILED_VM" --project="$PROJECT" --zone="$ZONE"
gcloud compute instances delete "$FAILED_VM" --project="$PROJECT" --zone="$ZONE"
```

```bash
gcloud compute images describe "$IMAGE" --project="$PROJECT" --format='table(name,id,description)'
gcloud compute images delete "$IMAGE" --project="$PROJECT"
```

### Replay the saved factorial campaign

The repository contains all three phase archives. This offline replay checks the matrix, receipts, evidence, selected attempts, and saved reports. It reproduces the original tables under `reports/formal` and `reports/smoke`, writes the extended tables and redacted transcripts under `reports/analysis-v2`, and renders all ten figures. It uses no cloud resources or provider key. [Factorial results](RESULTS.md#authorization-factorial)

```bash
cd "$HOME/Desktop/SafeSandbox"
SOURCE="$PWD/ece117-evidence/native-factorial-20261129-161309-results"
REPLAY=$(mktemp -d)
python3 -B scripts/audit_native_factorial.py --evidence "$SOURCE" --output "$REPLAY/reports"
FORMAL_REPLAY=$(python3 -B -c 'from pathlib import Path; import sys; from scripts.run_gcp_native_pilot import extract_export; print(extract_export(Path(sys.argv[1]), Path(sys.argv[2])))' \
  "$SOURCE/formal/evidence.tar.gz" "$REPLAY/extracted")
MPLCONFIGDIR="$REPLAY/matplotlib" "$HOME/.venvs/safesandbox-report/bin/python" -B \
  scripts/plot_factorial_results.py --campaign "$FORMAL_REPLAY" --output "$REPLAY/figures"
printf 'Offline audit and figures: %s\n' "$REPLAY"
```

Pass `--outer-archive` with the local results tarball to compare it against the repository evidence files. If its `.sha256` sidecar is present, the replay checks that too. Pass `--bundle` with the original runnable bundle to verify the deployed bundle digest against its bytes. [Saved verification record](factorial_data/verification.json)
