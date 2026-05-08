# Deploy to Render (permanent URL)

1. Create a GitHub repository and upload this project.
2. Open [https://dashboard.render.com/blueprint/new](https://dashboard.render.com/blueprint/new).
3. Connect your GitHub repo and select this project.
4. Render will read `render.yaml` automatically.
5. Click **Apply** to deploy.

After deploy, Render gives you a permanent URL like:
`https://domklyuch-kz.onrender.com`

## Important note about data

This project uses SQLite (`site.db`). On free web instances, local disk can reset on restart/redeploy.
For fully persistent production data, move DB to managed Postgres.
