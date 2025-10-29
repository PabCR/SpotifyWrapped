#!/bin/bash

# Spotify Wrapped Deployment Script
# This script handles deployment to Vercel with automatic database migrations

set -e  # Exit on any error

echo "🚀 Starting Spotify Wrapped deployment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if we're in the right directory
if [ ! -f "manage.py" ]; then
    print_error "manage.py not found. Please run this script from the project root."
    exit 1
fi

# Check if Vercel CLI is installed
if ! command -v vercel &> /dev/null; then
    print_warning "Vercel CLI not found. Installing..."
    npm install -g vercel
fi

# Check if user is logged into Vercel
if ! vercel whoami &> /dev/null; then
    print_warning "Not logged into Vercel. Please log in:"
    vercel login
fi

print_status "Pulling environment variables from Vercel..."
vercel env pull .env.production

# Check if DATABASE_URL exists in environment
if ! grep -q "DATABASE_URL=" .env.production; then
    print_error "DATABASE_URL not found in environment variables."
    print_error "Please ensure your Neon database is configured in Vercel dashboard."
    exit 1
fi

print_success "Environment variables pulled successfully."

# Run database migrations
print_status "Running database migrations..."
export $(cat .env.production | grep -v '^#' | xargs)
python manage.py migrate

if [ $? -eq 0 ]; then
    print_success "Database migrations completed successfully!"
else
    print_error "Database migrations failed!"
    exit 1
fi

# Collect static files
print_status "Collecting static files..."
python manage.py collectstatic --noinput

if [ $? -eq 0 ]; then
    print_success "Static files collected successfully!"
else
    print_warning "Static file collection failed, but continuing..."
fi

# Commit and push changes
print_status "Committing changes..."
git add -A
git commit -m "Deploy: $(date '+%Y-%m-%d %H:%M:%S')" || print_warning "No changes to commit"

print_status "Pushing to GitHub..."
git push origin feature/updates-and-improvements

if [ $? -eq 0 ]; then
    print_success "Code pushed to GitHub successfully!"
else
    print_error "Failed to push to GitHub!"
    exit 1
fi

# Deploy to Vercel
print_status "Deploying to Vercel..."
vercel --prod

if [ $? -eq 0 ]; then
    print_success "Deployment completed successfully!"
    print_status "Your app should be live at: https://spotify-wrapped-drab.vercel.app"
    print_status "Test the OAuth flow to ensure everything works correctly."
else
    print_error "Vercel deployment failed!"
    exit 1
fi

# Clean up
print_status "Cleaning up..."
rm -f .env.production

print_success "🎉 Deployment completed successfully!"
print_status "Next steps:"
print_status "1. Test the login flow at your Vercel URL"
print_status "2. Verify user data is saved to the database"
print_status "3. Check that all features work as expected"

echo ""
print_status "Deployment script completed at $(date)"
