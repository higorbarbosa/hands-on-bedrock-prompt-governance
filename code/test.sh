#!/bin/bash
set -eu
export AWS_PAGER=""
for c in missing inside outside; do
  echo "$c"
  aws lambda invoke --region us-east-1 --function-name PromptPilot163 --payload "fileb://tests/$c.json" reply.json --query StatusCode
  python3 -c 'import json; result=json.load(open("reply.json")); print(result["version"],result["answer"])'
done
