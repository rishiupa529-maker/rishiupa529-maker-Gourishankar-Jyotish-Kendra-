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

2. **Create PostgreSQL Database on Render**
   - Go to Render Dashboard
   - Click "New" -> "PostgreSQL"
   - Name: `gaurishankar-db`
   - Plan: Free (or paid for production)
   - Region: Oregon (or your preferred region)
   - Click "Create Database"

3. **Deploy Django Application**
   - Go to Render Dashboard
   - Click "New" -> "Web Service"
   - Connect your Git repository
   - Name: `gaurishankar-jyotishkendra`
   - Runtime: Python
   - Build Command: `pip install -r requirements.txt`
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

5. **Add Superuser Credentials**
   - `DJANGO_SUPERUSER_USERNAME` = `avinash`
   - `DJANGO_SUPERUSER_PASSWORD` = `avinash`
   - ⚠️ **Change these to secure values in production!**

6. **Deploy**
   - Click "Create Web Service"
   - Wait for the build to complete
   - Your app will be available at: `https://gaurishankar-jyotishkendra.onrender.com`

### Access Admin Panel
After deployment:
1. Go to `https://gaurishankar-jyotishkendra.onrender.com/admin/`
2. Login with:
   - Username: `avinash`
   - Password: `avinash`
3. ⚠️ **Change the password immediately after first login!**

### Troubleshooting

**Database Connection Error**
- Ensure the PostgreSQL database is running
- Check that `DATABASE_URL` is correctly set in environment variables
- Verify the database region matches the web service region

**Static Files Not Loading**
- The `start.sh` script runs `collectstatic` automatically
- If issues persist, check the build logs

**Migration Errors**
- The `start.sh` script runs migrations automatically
- If errors occur, check the deployment logs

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
