# Stat Lab NFL
# Author
Daylen Mathews
Boise State University — CS 408 Full Stack Development

Stat Lab NFL is a full-stack Django web application that allows users to explore NFL players, view statistics, compare rankings, and interact with their favorite players.

# Features

Home page
User registration and login
User dashboard
NFL player search and filtering
Individual player profiles and statistics
Favorite players
Player ratings and comments
Player rankings
NFL data updates

# Technologies

Python
Django
Bootstrap 5
SQLite
ESPN sports data
AWS EC2
Nginx
Gunicorn
systemd

# Local Setup

Clone the repository:

git clone https://github.com/Daylenmathews/cs408-full-stack.git
cd cs408-full-stack

On Linux or macOS, run:

./start.sh

The startup script creates a virtual environment, installs dependencies, runs database migrations, imports Seattle Seahawks player data, and starts the Django development server.

Open http://127.0.0.1:8000/ in your browser.

Python 3, a compatible Python virtual environment module, and an internet connection are required.

# Windows Setup

python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py update_nfl --team sea
python manage.py runserver


# Updating NFL Data

Import a team's roster:
python manage.py update_nfl --team sea

Import a team's statistics for a specific season:
python manage.py update_nfl_stats --team sea --season 2026

Import statistics for all 32 NFL teams:
python manage.py update_nfl_stats --all-teams --season 2026

Import previous season statistics:
python manage.py update_nfl_stats --all-teams --season 2025

The application supports all 32 NFL teams, player searches,
multiple seasons, statistical filters, favorites, comments,
ratings, and community rankings.

Statistics are imported from ESPN when available.
Historical statistics are limited by current roster coverage.

# Testing

Run the Django system check and automated tests:

python manage.py check
python manage.py test

# AWS EC2 Deployment

The deployment directory contains the following files:

setup-ec2.sh: Installs server dependencies and configures Nginx and systemd.

deploy.sh: Uploads application files, installs dependencies, applies migrations, and restarts the application.

stat-lab.service: Runs the Django application using Gunicorn and automatically starts it when EC2 boots.

Run the initial setup on the Ubuntu EC2 server:

sudo bash deploy/setup-ec2.sh

Create /etc/stat-lab/environment with the production environment variables:

DJANGO_SECRET_KEY=replace-with-a-secure-secret
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=your-ec2-address,localhost,127.0.0.1

From a configured Linux development environment with SSH, rsync, and curl installed, deploy the application:

bash deploy/deploy.sh -h PUBLIC_IP -i KEY_FILE

Verify the application service:

sudo systemctl status stat-lab.service
sudo systemctl is-enabled stat-lab.service

# Live Application

http://54.187.39.5/

