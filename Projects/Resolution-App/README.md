# Afterglow

A New Year's resolution tracker built around the week you miss. You save a goal
such as "read 40 books", see one next step, and check in with one tap.

It runs in the cloud, so it works on any phone or computer with a browser, and no
machine at home has to stay on. Vercel runs the app and Neon holds the database.
Both have a free plan that is enough for one user. One long password guards it.

What it will become is in [prd-afterglow.md](prd-afterglow.md), and progress is in
[tasks-afterglow.md](tasks-afterglow.md). So far it has phase 1a: create a count
goal, This Week, and check-ins.

## Put it online

### 1. Create the database

1. Sign up at [neon.com](https://neon.com) and create a project named `afterglow`.
   Choose **Postgres 17** and the region **AWS US East (N. Virginia)**, which is
   close to where Vercel runs apps by default.
2. Select **Connect**, keep **Connection pooling** on, and copy the connection string.

The app creates its own tables on the first start.

### 2. Make a password

It must have at least 16 characters. A password manager can make one, or run:

```powershell
py -c "import secrets; print(secrets.token_urlsafe(24))"
```

Anyone with this password can read and change everything. Login attempts are not
limited, so do not use a phrase that someone could guess.

### 3. Create the app on Vercel

The code must be on the `main` branch on GitHub first, because Vercel publishes `main`.

1. Sign up at [vercel.com](https://vercel.com) with GitHub, choose to add a new
   project, and import this repository.
2. Set **Root Directory** to `Projects/Resolution-App`.
3. Add these environment variables, for **Production** only:

   | Name | Value |
   |---|---|
   | `DATABASE_URL` | The connection string from Neon |
   | `APP_PASSWORD` | The password from step 2 |
   | `APP_TIMEZONE` | Your [time zone name](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones), such as `America/New_York` |

4. Deploy. Open the address Vercel shows, log in, and bookmark it on the phone. Each
   device stays logged in for a year after it was last used.

From then on, every merge into `main` updates the app. A preview of another branch
fails to start, because it has no environment variables. That keeps unfinished code
away from the real data.

### If something is wrong

| What you see | What to do |
|---|---|
| "Something went wrong on the server", or a crashed function | Open the project's **Logs** on Vercel. A missing or bad setting is named there. Redeploy after changing a setting |
| A 400 error after the page loads | The app does not recognise its own address. On Vercel, open **Settings > Environment Variables**, tick **Enable access to System Environment Variables** and redeploy. Or set `ALLOWED_HOSTS` to the address, without `https://` |
| "The database is not answering" | Try again in a minute. If it continues, check the project on Neon |
| A lost phone | Change `APP_PASSWORD` on Vercel and redeploy. That logs out every device |

## Backup

The app cannot export data yet, and Neon's free plan keeps only six hours of history.
Save a copy regularly, from any computer with PostgreSQL 17 or newer. In Neon's
**Connect** window, turn **Connection pooling** off for this string:

```powershell
& "C:\Program Files\PostgreSQL\17\bin\pg_dump.exe" -Fc --no-owner -f "$HOME\Documents\afterglow-$(Get-Date -Format yyyy-MM-dd).dump" "<connection string>"
```

To restore, which replaces what is in the database now:

```powershell
& "C:\Program Files\PostgreSQL\17\bin\pg_restore.exe" --clean --if-exists --no-owner -d "<connection string>" "<file>.dump"
```

Keep backups outside this repository, because it is public.

## Work on the code

Only needed for development. From the repository root:

```powershell
cd "Virtual Environments"
py -m venv afterglow
./afterglow/Scripts/python.exe -m pip install -r Requirements/afterglow.txt
```

Copy `.env.example` to `.env` in this folder and fill it in. Use a separate database
from the real one. Then, from `Projects/Resolution-App/`:

```powershell
& "../../Virtual Environments/afterglow/Scripts/python.exe" app.py      # http://localhost:5000
& "../../Virtual Environments/afterglow/Scripts/python.exe" -m pytest
```

The tests empty the database in `TEST_DATABASE_URL`, and refuse to run unless its
name ends in `_test`.
