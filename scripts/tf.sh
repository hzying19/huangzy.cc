#!/usr/bin/env bash
# Run terraform in infra/ with the Cloudflare token set.
#   scripts/tf.sh plan | apply | output ...
# Cloudflare API token (Zone:DNS:Edit on the zone): a file outside the repo, chmod 600.
# Default ~/.config/huangzy-site/cloudflare-token, or set CLOUDFLARE_TOKEN_FILE.
set -euo pipefail
cd "$(dirname "$0")/../infra"

TOKEN_FILE="${CLOUDFLARE_TOKEN_FILE:-$HOME/.config/huangzy-site/cloudflare-token}"
[[ -r "$TOKEN_FILE" ]] || { echo "Cloudflare token not found: ${TOKEN_FILE}" >&2; exit 1; }
export CLOUDFLARE_API_TOKEN="$(cat "$TOKEN_FILE")"
export AWS_REGION=ap-northeast-1

for f in backend.hcl terraform.tfvars; do
  [[ -f $f ]] || { echo "infra/${f} is missing (see ${f}.example)" >&2; exit 1; }
done
# plan/apply need the Lambda jar (reproducible build, so an unchanged jar means no change).
if [[ "${1:-}" == "plan" || "${1:-}" == "apply" ]]; then
  JAVA_HOME="${JAVA_HOME_21:-$(/usr/libexec/java_home -v 21 2>/dev/null || echo "${JAVA_HOME:-}")}" \
    mvn -B -q -f ../lambda/visits/pom.xml package -DskipTests
fi

[[ -d .terraform ]] || terraform init -backend-config=backend.hcl -input=false
exec terraform "$@"
