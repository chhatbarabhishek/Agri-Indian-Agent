# IBM Cloud Deployment Guide

## Overview

This guide covers deploying the platform to IBM Cloud using Code Engine,
IBM Databases for PostgreSQL, and IBM watsonx.ai.

## Prerequisites

- IBM Cloud account
- IBM Cloud CLI installed (`ibmcloud` command)
- Docker installed locally
- IBM Container Registry access

---

## Step 1 — IBM Cloud Setup

```bash
# Login
ibmcloud login --sso

# Target region
ibmcloud target -r us-south -g Default

# Install Code Engine plugin
ibmcloud plugin install code-engine
```

---

## Step 2 — IBM Container Registry

```bash
# Login to registry
ibmcloud cr login

# Create namespace
ibmcloud cr namespace-add agri-platform

# Build and push backend
cd backend
docker build -t us.icr.io/agri-platform/backend:latest .
docker push us.icr.io/agri-platform/backend:latest

# Build and push frontend
cd frontend
docker build -f ../docker/frontend.Dockerfile -t us.icr.io/agri-platform/frontend:latest .
docker push us.icr.io/agri-platform/frontend:latest
```

---

## Step 3 — IBM Databases for PostgreSQL

1. Create instance in IBM Cloud console
2. Note the connection string
3. Add to IBM Secrets Manager or Code Engine secrets

---

## Step 4 — IBM Code Engine

```bash
# Create project
ibmcloud ce project create --name agri-platform

# Create secrets from .env
ibmcloud ce secret create --name agri-secrets \
  --from-env-file .env

# Deploy backend
ibmcloud ce app create \
  --name backend \
  --image us.icr.io/agri-platform/backend:latest \
  --cpu 0.5 --memory 1G \
  --min-scale 1 --max-scale 5 \
  --env-from-secret agri-secrets \
  --port 8000

# Deploy frontend
ibmcloud ce app create \
  --name frontend \
  --image us.icr.io/agri-platform/frontend:latest \
  --cpu 0.25 --memory 512M \
  --min-scale 1
```

---

## Step 5 — watsonx.ai Setup

1. Provision watsonx.ai in IBM Cloud console
2. Create a project
3. Generate API key
4. Set `IBM_WATSONX_APIKEY` and `IBM_WATSONX_PROJECT_ID` in secrets

---

## Step 6 — IBM Cloud Object Storage

```bash
# Create bucket for crop images
ibmcloud cos create-bucket --bucket crop-quality-images --region us-south
```

Set `IBM_COS_*` variables in secrets.

---

## Environment Variables for Production

```env
APP_ENV=production
DEBUG=false
DEMO_MODE=false
DATABASE_URL=<IBM PostgreSQL connection string>
SECRET_KEY=<strong-random-secret>
IBM_WATSONX_APIKEY=<your-key>
IBM_WATSONX_PROJECT_ID=<your-project-id>
IBM_COS_API_KEY=<cos-key>
IBM_COS_INSTANCE_CRN=<crn>
IBM_COS_BUCKET=crop-quality-images
MARKET_DATA_PROVIDER=live   # or demo for initial testing
```

---

## Production Security Checklist

- [ ] `DEBUG=false`
- [ ] `DEMO_MODE=false` (or true for demo deployment)
- [ ] Strong `SECRET_KEY` (32+ chars)
- [ ] Database SSL enabled
- [ ] All secrets in IBM Secrets Manager (not in code)
- [ ] CORS origins restricted to production domain
- [ ] Rate limiting configured
- [ ] Audit logging enabled
