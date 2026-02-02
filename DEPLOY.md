# Cloud Foundry Deployment Guide

This guide will help you deploy the Aura Chat application to Cloud Foundry.

## Prerequisites

1. Cloud Foundry CLI installed (`cf --version`)
2. Logged into your Cloud Foundry org/space (`cf login`)
3. Node.js and npm installed (for building frontend)
4. Python 3.12 installed (for local testing)

## Deployment Steps

### 1. Build the Frontend

```bash
# Build the frontend and copy to backend/static
chmod +x build.sh
./build.sh
```

Or manually:
```bash
cd frontend
npm install
npm run build
cd ..
mkdir -p backend/static
cp -r frontend/dist/* backend/static/
```

### 2. Set Environment Variables

Set your SAP credentials (replace with your actual values):

```bash
cf set-env aura-chat SAP_CLIENT_ID "your-client-id"
cf set-env aura-chat SAP_CLIENT_SECRET "your-client-secret"
```

Optional - override defaults:
```bash
cf set-env aura-chat OLLAMA_BASE_URL "http://your-ollama-server:11434"
cf set-env aura-chat SAP_API_BASE_URL "https://your-sap-api-url"
cf set-env aura-chat SAP_TOKEN_URL "https://your-sap-token-url"
```

### 3. Deploy to Cloud Foundry

From the project root:

```bash
cf push
```

This will:
- Use the `manifest.yml` configuration
- Deploy from the `backend/` directory
- Start the FastAPI server on the port provided by Cloud Foundry

### 4. Verify Deployment

After deployment, check the app status:

```bash
cf apps
cf logs aura-chat --recent
```

Visit your app URL (shown in `cf apps` output).

## Project Structure for Deployment

```
aura-chat/
├── backend/
│   ├── static/          # Frontend build (created by build.sh)
│   ├── server/
│   │   └── main.py      # FastAPI app (serves API + static files)
│   ├── ai/              # Agent code
│   ├── requirements.txt
│   └── runtime.txt      # Python version
├── frontend/            # Source code (not deployed)
├── manifest.yml         # Cloud Foundry config
├── .cfignore           # Files to exclude
└── build.sh            # Build script
```

## Important Notes

1. **Static Files**: The frontend is built and served from `backend/static/` by the FastAPI app
2. **API Routes**: All `/api/*` routes are handled by FastAPI
3. **SPA Routing**: All other routes serve `index.html` for React Router
4. **Environment Variables**: Set sensitive values via `cf set-env` (not in manifest.yml)
5. **Memory**: Default is 512M, adjust in `manifest.yml` if needed

## Troubleshooting

### Build fails
- Check Node.js version: `node --version` (should be 18+)
- Clear cache: `rm -rf frontend/node_modules frontend/dist`

### Deployment fails
- Check logs: `cf logs aura-chat --recent`
- Verify Python buildpack: `cf buildpacks`
- Check memory: Increase in `manifest.yml` if needed

### App doesn't load
- Check environment variables: `cf env aura-chat`
- Verify static files exist: `ls -la backend/static/`
- Check API endpoints: `curl https://your-app-url/api/chat`

## Updating the App

1. Make your changes
2. Rebuild: `./build.sh`
3. Redeploy: `cf push`

## Scaling

To scale the app:

```bash
cf scale aura-chat -i 2  # 2 instances
cf scale aura-chat -m 1G  # 1GB memory
```

