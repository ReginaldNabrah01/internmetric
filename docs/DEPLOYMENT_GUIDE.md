# GitHub & Public Web Deployment Guide — InternMetric

This guide explains how to publish **InternMetric** (AI-Based Employability Assessment and Internship Recommendation System for Academic City University) to **GitHub** and host it live on **Render.com** (free HTTPS web link) so any Academic City University undergraduate can open it directly in their browser.

---

## Step 1: Push Your Project to GitHub

1. Create a free empty repository on [github.com](https://github.com) named **`internmetric`** (leave it empty — no README or `.gitignore`, since this folder already has both).
2. Open PowerShell inside `FinalYearProject/` and run:
   ```powershell
   git remote add origin https://github.com/<YOUR-USERNAME>/internmetric.git
   git push -u origin main
   ```
   *(Your `.gitignore` automatically excludes `.venv/`, `__pycache__/`, local SQLite DB files, and large raw datasets.)*

---

## Step 2: Deploy Live for Students (Free HTTPS URL on Render.com)

Because this repository already includes **`render.yaml`** and **`requirements.txt`**, deployment takes under 3 minutes:

1. Go to [render.com](https://render.com) and sign in with your GitHub account.
2. Click **New +** → **Blueprint** (or **Web Service**).
3. Select your **`internmetric`** GitHub repository and click **Connect**.
4. Render automatically detects **`render.yaml`** with:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python app.py`
   - **Environment Variable:** `HOST=0.0.0.0` (Render automatically injects `PORT`)
5. Click **Apply / Create Web Service**.
6. Once the build finishes (~2 minutes), Render provides a live public HTTPS URL such as:
   ```text
   https://internmetric.onrender.com
   ```
7. Share that URL directly with your supervisor, defense panel, or Academic City University students — **zero Python or GitHub setup required**.

> **Note on Free Tier:** On Render's free tier, the server sleeps after 15 minutes of inactivity and wakes up in ~30 seconds on the first visit. Open the link 2 minutes before your Phase 1 defense demo so it is warm and instant.
