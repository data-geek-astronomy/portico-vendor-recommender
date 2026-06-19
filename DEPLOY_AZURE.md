# Deploy to Azure App Service — Step-by-Step

## Prerequisites
- Azure CLI installed: `brew install azure-cli` (Mac) or https://aka.ms/installazurecliwindows
- Python 3.11+
- An Azure subscription

---

## Step 1 — Log in and set your subscription

```bash
az login
az account set --subscription "YOUR_SUBSCRIPTION_ID"
```

---

## Step 2 — Create resource group and App Service plan

```bash
# Set variables (change these to match your org)
RG="portico-rg"
LOCATION="eastus"
PLAN="portico-plan"
APP_NAME="portico-vendor-recommender"   # must be globally unique

az group create --name $RG --location $LOCATION

az appservice plan create \
  --name $PLAN \
  --resource-group $RG \
  --sku B1 \
  --is-linux

az webapp create \
  --resource-group $RG \
  --plan $PLAN \
  --name $APP_NAME \
  --runtime "PYTHON|3.11"
```

---

## Step 3 — Configure startup command and app settings

```bash
az webapp config set \
  --resource-group $RG \
  --name $APP_NAME \
  --startup-file "gunicorn --bind=0.0.0.0:8000 --timeout 120 --workers 2 app:app"

# Environment variables (add your real values)
az webapp config appsettings set \
  --resource-group $RG \
  --name $APP_NAME \
  --settings \
    USE_AZURE_SQL=false \
    SCM_DO_BUILD_DURING_DEPLOYMENT=true \
    PYTHON_ENABLE_GUNICORN_MULTIWORKERS=true
```

> **To use Azure SQL instead of CSV files**, set `USE_AZURE_SQL=true` and add:
> `AZURE_SQL_SERVER`, `AZURE_SQL_DATABASE`, `AZURE_SQL_USER`, `AZURE_SQL_PASSWORD`

---

## Step 4 — Deploy the code

```bash
cd /path/to/vendor_recommender

# Zip and deploy
zip -r deploy.zip . -x "*.git*" "*.env" "__pycache__/*" "*.pyc"

az webapp deployment source config-zip \
  --resource-group $RG \
  --name $APP_NAME \
  --src deploy.zip
```

Your app will be live at: **https://<APP_NAME>.azurewebsites.net**

---

## Step 5 (Optional) — Azure SQL setup

```bash
SQL_SERVER="portico-sql-server"
SQL_DB="portico-vendor-db"
SQL_ADMIN="portico_admin"
SQL_PASS="YourSecurePassword123!"

az sql server create \
  --name $SQL_SERVER \
  --resource-group $RG \
  --location $LOCATION \
  --admin-user $SQL_ADMIN \
  --admin-password $SQL_PASS

az sql db create \
  --resource-group $RG \
  --server $SQL_SERVER \
  --name $SQL_DB \
  --edition Basic \
  --capacity 5

# Allow Azure services to connect
az sql server firewall-rule create \
  --resource-group $RG \
  --server $SQL_SERVER \
  --name AllowAzureServices \
  --start-ip-address 0.0.0.0 \
  --end-ip-address 0.0.0.0
```

Then run `scripts/schema.sql` in Azure Data Studio or the Azure Portal Query editor,
and load the CSV files from `data/` using the portal's Import Data wizard or BCP.

---

## Verify deployment

```bash
az webapp browse --resource-group $RG --name $APP_NAME
# or
curl https://<APP_NAME>.azurewebsites.net/health
# → {"status":"ok","version":"1.0.0"}
```

---

## Costs (estimated)

| Resource          | SKU    | Est. Monthly Cost |
|-------------------|--------|-------------------|
| App Service       | B1     | ~$13/mo           |
| Azure SQL (opt.)  | Basic  | ~$5/mo            |
| **Total**         |        | **~$18/mo**       |
