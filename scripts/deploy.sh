#!/usr/bin/env bash
# Manual deploy from this machine (CI does the same on push to main).
# Build → sync dist/ to S3 → invalidate CloudFront.
set -euo pipefail
cd "$(dirname "$0")/.."

BUCKET=$(scripts/tf.sh output -raw bucket)
DIST=$(scripts/tf.sh output -raw distribution_id)

npm run build
aws s3 sync dist/ "s3://${BUCKET}/" --delete
aws cloudfront create-invalidation --distribution-id "$DIST" --paths '/*' --query 'Invalidation.Id' --output text
