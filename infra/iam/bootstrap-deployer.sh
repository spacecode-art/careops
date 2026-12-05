#!/usr/bin/env bash
# Creates or updates the careops-deployer role. Run once per account as an admin user,
# never as the deployer itself (a role must not be able to edit its own permissions).
set -euo pipefail

USER_NAME="${1:?usage: $0 <your-iam-user-name>}"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
HERE="$(cd "$(dirname "$0")" && pwd)"

TRUST=$(mktemp)
trap 'rm -f "$TRUST"' EXIT
cat > "$TRUST" <<EOF
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": { "AWS": "arn:aws:iam::${ACCOUNT_ID}:user/${USER_NAME}" },
    "Action": "sts:AssumeRole"
  }]
}
EOF

if aws iam get-role --role-name careops-deployer >/dev/null 2>&1; then
  aws iam update-assume-role-policy --role-name careops-deployer --policy-document "file://$TRUST"
else
  aws iam create-role --role-name careops-deployer \
    --assume-role-policy-document "file://$TRUST" --max-session-duration 3600
fi

aws iam put-role-policy --role-name careops-deployer \
  --policy-name careops-deployer-perms --policy-document "file://$HERE/deployer-policy.json"
echo "careops-deployer is up to date."
