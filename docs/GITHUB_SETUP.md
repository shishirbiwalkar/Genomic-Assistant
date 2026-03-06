# GitHub Setup Guide (Test/Prototype)

## Prerequisites
- Git installed (`git --version`)
- GitHub account and a new empty repo (e.g., `genomic-ai-project`)

## Steps (run in project root)

```bash
cd /Users/shishirbiwalkar/genomic-ai-project

# 1) Initialize repo
git init

# 2) Add everything
git add .

# 3) Commit
git commit -m "Initial commit: QC + variant pipeline + model (test)"

# 4) Add GitHub remote (replace with your repo URL)
git remote add origin https://github.com/<your-username>/genomic-ai-project.git

# 5) Push
git branch -M main
git push -u origin main
```

## Suggested .gitignore (already added)
- Ignores large data outputs, model artifacts, temp files, notebooks checkpoints, Snakemake/Nextflow working dirs.

## Optional: Protect secrets
- Do not commit `.env` or credentials.
- Use GitHub Secrets for tokens if you add CI.

## Optional: CI scaffold (GitHub Actions)
- Create `.github/workflows/ci.yml` later for lint/tests.

## If push fails
- Ensure repo exists on GitHub and you have access.
- Check network/credentials (SSH or HTTPS PAT).
- If using SSH: `git remote set-url origin git@github.com:<user>/<repo>.git`
