#!/usr/bin/env bash
# Reproducible deployment of the UK Automotive Blob -> Python -> Azure SQL pipeline.
# Run in Azure Cloud Shell (Bash) signed in as the subscription owner. No secrets are stored here:
# SQL uses Microsoft Entra authentication only and the Function App uses its managed identity.
# These are the commands used on 8 December 2026.
set -euo pipefail

RG=rg-uk-automotive-dev             # existing resource group (UK South)
SA=stukautoseun2026                 # existing storage account with private 'source' and 'reporting' containers
SRV=sql-ukauto-seun2026             # logical SQL server
DB=ukautomotive                     # free-offer serverless database
FN=func-ukauto-seun2026             # Flex Consumption Function App
SQL_REGION=swedencentral            # UK South/UK West/North/West Europe are restricted for this subscription (see docs)
ME=$(az ad signed-in-user show --query id -o tsv)
ME_UPN=$(az ad signed-in-user show --query userPrincipalName -o tsv)

# 1. Azure SQL: Entra-only server + free-offer serverless database that pauses (never bills) when the free limit is used.
az sql server create -g $RG -n $SRV -l $SQL_REGION --enable-ad-only-auth \
  --external-admin-principal-type User --external-admin-name "$ME_UPN" --external-admin-sid "$ME" --minimal-tls-version 1.2
az sql db create -g $RG -s $SRV -n $DB --edition GeneralPurpose --compute-model Serverless --family Gen5 \
  --capacity 1 --min-capacity 0.5 --auto-pause-delay 60 --use-free-limit true \
  --free-limit-exhaustion-behavior AutoPause --backup-storage-redundancy Local --max-size 32GB
az sql server firewall-rule create -g $RG -s $SRV -n AllowAzureServices --start-ip-address 0.0.0.0 --end-ip-address 0.0.0.0

# 2. Function App (Python 3.11, Flex Consumption, UK South) with a system-assigned managed identity.
az provider register -n Microsoft.Web --wait
az functionapp create -g $RG -n $FN --flexconsumption-location uksouth --runtime python --runtime-version 3.11 \
  --storage-account $SA --instance-memory 2048 --disable-app-insights true --assign-identity '[system]'
PID=$(az functionapp identity show -g $RG -n $FN --query principalId -o tsv)

# 3. Least-privilege access for the managed identity.
az role assignment create --assignee-object-id "$PID" --assignee-principal-type ServicePrincipal \
  --role 'Storage Blob Data Contributor' --scope "$(az storage account show -g $RG -n $SA --query id -o tsv)"
python3 runsql.py sql/001_schema.sql
python3 runsql.py -q "IF USER_ID('$FN') IS NULL CREATE USER [$FN] FROM EXTERNAL PROVIDER;
  ALTER ROLE db_datareader ADD MEMBER [$FN]; ALTER ROLE db_datawriter ADD MEMBER [$FN]; GRANT EXECUTE ON SCHEMA::etl TO [$FN];"

# 4. Settings (names only; values are not secrets) and code.
az functionapp config appsettings set -g $RG -n $FN --settings \
  STORAGE_ACCOUNT_URL=https://$SA.blob.core.windows.net SOURCE_CONTAINER=source \
  SQL_SERVER=$SRV.database.windows.net SQL_DATABASE=$DB 'LOAD_SCHEDULE=0 15 */3 * * *'
az functionapp deployment source config-zip -g $RG -n $FN --src infra/function_app.zip --build-remote true

# After the evidence runs the schedule is relaxed to once a day to stay inside the SQL free allowance:
#   az functionapp config appsettings set -g $RG -n $FN --settings 'LOAD_SCHEDULE=0 15 6 * * *'
