# AWS incident lab | Phase 1
Use Python 3.10 or newer. No external packages. From the extracted directory in PowerShell run

    py -m unittest discover -s application -v
    py application/app.py

Open http://127.0.0.1:8000/products and confirm the currency is GBP.
Stop with Ctrl+C. Set a whitespace-only value to reproduce a bad deployment configuration.

    $env:SHOP_CURRENCY = " "
    py application/app.py

Refresh products. Match the 500 response request_id to the JSON log on stdout.
Check http://127.0.0.1:8000/health still returns ok. This checks process liveness only.
Stop with Ctrl+C and restore the default.

    Remove-Item Env:SHOP_CURRENCY
    py application/app.py

Refresh products and confirm recovery. Stop with Ctrl+C.
The built-in WSGI server is local only. Use a production WSGI server in the container in Phase 2.
Before deployment disable or redact raw access logs, which may contain query strings.
Only allowlisted structured fields should reach the model.

## Planned AWS workflow
GitHub Actions runs tests, builds an image, scans it with Trivy and pushes passing images to ECR for ECS Fargate.
Terraform manages infrastructure. CloudWatch Logs counts status 500 events using a metric filter.
An alarm transition triggers EventBridge and Lambda. Lambda gathers recent evidence, requests a Bedrock assessment,
writes a report to S3 and sends an SNS notification for human review.

## GitHub setup on Windows
Create an empty repository named aws-ai-devops at https://github.com/new. Leave the README, license and gitignore options unchecked. Run these commands in the extracted folder using PowerShell. Paste the HTTPS repository URL when prompted.

    git init -b main
    git add .gitignore README.md application
    git status
    git commit -m "Add shop API, JSON request logs and incident tests"
    $repo = Read-Host "Paste your GitHub HTTPS repository URL"
    git remote add origin $repo
    git push -u origin main
    git switch -c develop
    git push -u origin develop
    git branch -vv

Check both branches track origin. Use develop as the starting point for Phase 2.
