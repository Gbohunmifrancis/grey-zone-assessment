# GitHub Setup Instructions

Your project has been successfully initialized with Git! Follow these steps to push it to GitHub.

## Step 1: Create a New Repository on GitHub

1. Go to [GitHub](https://github.com)
2. Click the **"+"** icon in the top right corner
3. Select **"New repository"**
4. Fill in the repository details:
   - **Repository name**: `crypto-portfolio-api` (or your preferred name)
   - **Description**: "Django REST API for managing cryptocurrency portfolios with live price tracking"
   - **Visibility**: Choose Public or Private
   - ⚠️ **DO NOT** initialize with README, .gitignore, or license (we already have these)
5. Click **"Create repository"**

## Step 2: Link Your Local Repository to GitHub

After creating the repository, GitHub will show you commands. Use these:

### Option 1: Using HTTPS (Recommended for beginners)
```powershell
git remote add origin https://github.com/YOUR_USERNAME/crypto-portfolio-api.git
git push -u origin main
```

### Option 2: Using SSH (If you have SSH keys set up)
```powershell
git remote add origin git@github.com:YOUR_USERNAME/crypto-portfolio-api.git
git push -u origin main
```

**Replace `YOUR_USERNAME` with your actual GitHub username!**

## Step 3: Push Your Code

Run this command in PowerShell (in your project directory):

```powershell
git push -u origin main
```

You may be prompted to:
- Enter your GitHub username
- Enter your GitHub password (or Personal Access Token)

### If using Personal Access Token (Recommended):
1. Go to GitHub → Settings → Developer settings → Personal access tokens
2. Generate new token with `repo` scope
3. Copy the token
4. Use it as your password when pushing

## Step 4: Verify on GitHub

1. Refresh your GitHub repository page
2. You should see all your files uploaded
3. The README.md will display as the repository homepage

## Quick Commands Summary

```powershell
# Add remote repository (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/crypto-portfolio-api.git

# Push to GitHub
git push -u origin main

# Future updates (after making changes)
git add .
git commit -m "Your commit message"
git push
```

## Current Git Status

✅ Repository initialized
✅ All files committed
✅ Branch renamed to 'main'
✅ Ready to push to GitHub

## Troubleshooting

### Authentication Failed
- Make sure you're using a Personal Access Token instead of your password
- GitHub deprecated password authentication in 2021

### Remote Already Exists
If you get an error that remote 'origin' already exists:
```powershell
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/crypto-portfolio-api.git
```

### Permission Denied
- Verify your GitHub username
- Check your Personal Access Token has the correct permissions
- Make sure you own the repository or have write access

## Next Steps After Pushing

1. Add a nice repository banner/logo
2. Add topics/tags to your repository for discoverability
3. Enable GitHub Actions for CI/CD (optional)
4. Add a LICENSE file
5. Create a CONTRIBUTING.md if you want others to contribute

---

**Note**: Remember to never commit sensitive information like SECRET_KEY, API keys, or passwords. 
The current SECRET_KEY in settings.py is for development only. Generate a new one for production!
