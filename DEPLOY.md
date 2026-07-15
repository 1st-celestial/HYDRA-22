# Hydra-22 GitHub → Replit Deployment

## Step 1: Create GitHub Repository

1. Go to https://github.com and sign in
2. Click **"New repository"** or go to https://github.com/new
3. Repository name: `Hydra-22`
4. Keep "Public" or make "Private" 
5. **DO NOT** initialize with README (we have our own)
6. Click **Create repository**

## Step 2: Push Code to GitHub

Open **Command Prompt** or **PowerShell** in the `Hyrda-22` folder:

```bash
# Initialize git
git init

# Add all files
git add .

# Commit
git commit -m "Initial Hydra-22 deployment"

# Connect to GitHub (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/Hydra-22.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 3: Import to Replit

1. Go to https://replit.com
2. Sign up/in with GitHub
3. Click **"Create"** → **"Import from GitHub"**
4. Enter: `YOUR_USERNAME/Hydra-22` (or paste the repo URL)
5. Select **Python** as language
6. Click **Import**

## Step 4: Configure Secrets

In Replit, go to **Secrets** tab (lock icon):

## Step 5: Install Dependencies

Replit auto-detects `requirements.txt`. Wait for installation or click **"Install"** if prompted.

## Step 6: Run the Bot

Click **"Run"**. The console should show:
```
[Hydra-22] Starting cloud bot...
[Hydra-22] 🐺 Online as Hydra-22#XXXXX
```

## Step 7: Bot is Active!

- Check Discord - the bot appears online (green dot)
- Mention it in any channel: `@Hydra check gold`
- The bot responds immediately with analysis

## Keeping Bot Alive (Free Tier)

Replit free tier sleeps after 1 hour. Use **UptimeRobot** (free):

1. Go to https://uptimerobot.com
2. Create free account
3. Add **HTTP(s) Monitor**
4. URL: `https://YOUR_REPL_NAME.YOUR_USERNAME.repl.co` (or use Replit's internal URL)
5. Check every 5 minutes

Alternative: Use **replit.nix** with `pkgs.curl` for auto-ping, or upgrade to Replit Pro ($7/month) for always-on.

## Testing

In Discord channel:
```
@hydra check XAUUSD
@hydra what's EUR doing
@hydra analyze gold
```

All return instant market analysis!