#!/bin/bash
echo "🚀 Phoenix Memory System - Background Agent Setup"
cd /workspace/phoenix-memory
if [ -f requirements.txt ]; then pip install -r requirements.txt; fi
mkdir -p modules logs tests docs
git config --global user.email "gmalone@oneteamtech.com"
git config --global user.name "Phoenix Agent"
echo "✅ Environment ready!"