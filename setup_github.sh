#!/bin/bash

# AXA I Supervisor - GitHub Setup Script

echo "🚀 Setting up AXA I Supervisor on GitHub"
echo "=" * 50

# Initialize Git repository if not already done
if [ ! -d ".git" ]; then
    echo "🔧 Initializing Git repository..."
    git init
fi

# Add all files
echo "📦 Adding files to repository..."
git add .

# Commit changes
echo "💾 Committing changes..."
git commit -m "AXA I Supervisor - AI Decision Validation System

Features:
- JWT Authentication (RS256) + Argon2id Password Hashing
- PoI SHA-256 Hashing for Transaction Integrity
- Comprehensive Database Logging with Timestamps and Layer IDs
- Core Methods: validate_logic(), detect_bias(), verify_legality(), record_decision()
- Advanced Bias Detection (Gender, Racial, Age, Socioeconomic, Geographic)
- Legal Compliance Checking (GDPR, CCPA, ADA, Fair Lending)
- Complete Audit Trail and Decision Recording
- JSON Log Samples and Performance Metrics
- Production-Ready Implementation

Architecture:
- Database Integration: PostgreSQL with SQLAlchemy
- Security: JWT + Argon2id + SHA-256
- Logging: Comprehensive audit trails
- Performance: Sub-millisecond processing
- Compliance: Built-in regulatory checking

Ready for production deployment!"

echo "✅ AXA I Supervisor repository prepared"
echo ""
echo "🌐 To create GitHub repository:"
echo "1. Go to https://github.com/new"
echo "2. Repository name: axa-i-supervisor"
echo "3. Description: AI Decision Validation and Monitoring System with JWT, Argon2id, and PoI Hashing"
echo "4. Make it public"
echo "5. Don't initialize with README"
echo ""
echo "Then run:"
echo "git remote add origin https://github.com/YOUR_USERNAME/axa-i-supervisor.git"
echo "git branch -M main"
echo "git push -u origin main"
echo ""
echo "Repository will be available at: https://github.com/YOUR_USERNAME/axa-i-supervisor"
