# Let's Pack Now live dashboard

GitHub Actions reads Meta ad numbers about every hour and publishes `site/` to GitHub Pages.
The page is public: ad spend and lead counts only, no names or phone numbers.

## One-time setup (you do these; never paste the token in a chat or a file)
1. developers.facebook.com: create a Business app under the Let's Pack Now business, add Marketing API.
2. business.facebook.com > Settings > Users > System users: add one, give it view access to the
   Let's Pack Now ad account and the app, then generate a token with only `ads_read`.
3. GitHub repo > Settings > Secrets and variables > Actions > New secret: `META_ACCESS_TOKEN`.
4. GitHub repo > Settings > Pages > Source: GitHub Actions.
5. Actions tab > Update dashboard > Run workflow.

## What it covers (version 1)
Host lead form campaigns: any campaign whose name contains `LPN | Hiring | Leads`.
To record follow-up, type the all-time count into `hosts.contacted` in `site/app.json`.

Version 2: app promotion campaign and in-app steps, after AppsFlyer is connected.
