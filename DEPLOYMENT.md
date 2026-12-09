# Deployment Guide

## Deploy to Render

### Prerequisites
- A Render account (https://render.com)
- This project connected to a Git repository

### Steps to Deploy

1. **Push code to Git repository**
   ```bash
   git add .
   git commit -m "Update deployment configuration"
   git push
   ```

2. **Create PostgreSQL Database on Render (IMPORTANT - Do this first!)**
   - Go to Render Dashboard
   - Click "New" -> "PostgreSQL"
   - Name: `gaurishankar-db` (must match render.yaml)
   - Plan: Free (or paid for production)
   - Region: Oregon (or your preferred region)
   - Database Name: `gaurishankar_db` (or leave default)
   - User: `avnadmin` (or leave default)
   - Click "Create Database"
   - ⚠️ **Wait for the database to be fully deployed before proceeding!**

3. **Deploy Django Application using render.yaml**
   - Go to Render Dashboard
   - Click "New" -> "Blueprint"
   - Connect your Git repository
   - Select the repository with this project
   - Render will automatically detect the `render.yaml` file
   - Review the configuration (it should show both web service and database)
   - Click "Create Blueprint"
   - This will deploy both the web service and database together

   **OR manually deploy the web service:**
   - Click "New" -> "Web Service"
   - Connect your Git repository
   - Name: `gaurishankar-jyotishkendra`
   - Runtime: Python
   - Build Command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
   - Start Command: `bash start.sh`
   - Region: Oregon (same as database)

4. **Configure Environment Variables**
   Render will automatically set these from `render.yaml`:
   - `DJANGO_SETTINGS_MODULE` = `Gaurishankar_Jyotishkendra.settings`
   - `DEBUG` = `False`
   - `RENDER` = `true`
   - `SECRET_KEY` = (auto-generated)
   - `CSRF_TRUSTED_ORIGINS` = `https://.onrender.com,http://.onrender.com`
   - `ALLOWED_HOSTS` = `.onrender.com`
   - `DATABASE_URL` = (auto-connected to PostgreSQL database)

   **Important:** If deploying manually (not using Blueprint), you must:
   - In the web service settings, go to "Environment"
   - Add a new environment variable `DATABASE_URL`
   - Set its value to "Connect to database" and select your PostgreSQL database

5. **Add Superuser Credentials**
   - `DJANGO_SUPERUSER_USERNAME` = `avinash`
   - `DJANGO_SUPERUSER_PASSWORD` = `avinash`
   - ⚠️ **Change these to secure values in production!**

6. **Deploy**
   - Click "Create Web Service" (if not using Blueprint)
   - Wait for the build to complete
   - Check the logs to ensure:
     - "DATABASE_URL is set. Using PostgreSQL database."
     - "Database is ready!"
     - "Running migrations..."
     - "Migrations applied successfully"
   - Your app will be available at: `https://gaurishankar-jyotishkendra.onrender.com`

### Access Admin Panel
After deployment:
1. Go to `https://gaurishankar-jyotishkendra.onrender.com/admin/`
2. Login with:
   - Username: `avinash`
   - Password: `avinash`
3. ⚠️ **Change the password immediately after first login!**

### Troubleshooting

**Database Connection Error / Admin Panel 500 Error**
- ✅ Ensure the PostgreSQL database is created first (before web service)
- ✅ Check that `DATABASE_URL` is set in environment variables
- ✅ Verify the database region matches the web service region
- ✅ Check deployment logs for "Using PostgreSQL database from DATABASE_URL"
- ✅ If you see "Using SQLite database for development", DATABASE_URL is not set
- ✅ The startup script now waits up to 2.5 minutes for database to be ready

**Static Files Not Loading**
- The `start.sh` script runs `collectstatic` automatically
- If issues persist, check the build logs

**Migration Errors**
- The `start.sh` script runs migrations automatically
- The script will fail if migrations don't succeed
- Check logs for "Migration failed" errors

**Service Keeps Restarting**
- Check the logs for specific error messages
- Common issues: Database not ready, migration failures, missing environment variables
- The startup script now has better error messages to help debug

## Deploy to Vercel

### Prerequisites
- A Vercel account (https://vercel.com)
- This project connected to a Git repository
- A PostgreSQL database (Vercel Postgres or external)

### Steps to Deploy

1. **Add PostgreSQL Database**
   - Use Vercel Postgres or an external provider (Neon, Supabase, etc.)
   - Get the `DATABASE_URL` connection string

2. **Set Environment Variables in Vercel**
   Go to Vercel Dashboard > Your Project > Settings > Environment Variables:
   - `SECRET_KEY` = Generate a secure random key
   - `DEBUG` = `False`
   - `ALLOWED_HOSTS` = `your-project.vercel.app,.vercel.app`
   - `DATABASE_URL` = Your PostgreSQL connection string
   - `CSRF_TRUSTED_ORIGINS` = `https://your-project.vercel.app,https://.vercel.app`

3. **Deploy**
   ```bash
   vercel
   ```
   Or connect your repository in Vercel dashboard and deploy from there

### Troubleshooting Vercel

**500 Error**
- Check that all environment variables are set
- Verify `DATABASE_URL` is correct
- Check Vercel function logs for specific errors

**Database Migrations**
- Migrations run automatically in `api/index.py`
- If issues occur, check the function logs

## Local Development

### Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env with your local settings
# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

### Using SQLite (Default)
No database configuration needed - uses `db.sqlite3` by default.

### Using MySQL
Set these in `.env`:
```
DB_ENGINE=django.db.backends.mysql
DB_NAME=defaultdb
DB_USER=avnadmin
DB_PASSWORD=your_password
DB_HOST=your-mysql-host.aivencloud.com
DB_PORT=28836
```

## Important Security Notes

1. **Always set DEBUG=False in production**
2. **Generate a strong SECRET_KEY for production**
3. **Change default superuser credentials**
4. **Use environment variables for sensitive data**
5. **Never commit .env files to Git**
6. **Enable SSL/HTTPS in production** (automatic on Render/Vercel)
