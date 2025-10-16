# FoodConnect - Food Donation Platform

## Overview
FoodConnect is a Flask-based web application that connects food donors, receivers, and volunteers to reduce food waste and help those in need. Built with Python/Flask, PostgreSQL, and real-time WebSocket notifications.

## Recent Changes (October 16, 2025)
- ✅ Complete implementation of FoodConnect MVP
- ✅ User authentication with role-based access (Donor, Receiver, Volunteer, Admin)
- ✅ Donation posting and management system
- ✅ Request/approval workflow
- ✅ Volunteer assignment system
- ✅ Real-time notifications via WebSocket
- ✅ In-app messaging between users
- ✅ Search and filter functionality
- ✅ Admin panel with analytics
- ✅ Image upload for food photos
- ✅ Mobile-responsive Bootstrap design

## Project Architecture

### Backend (Python/Flask)
- **app.py**: Main application with all routes and WebSocket handlers
- **models.py**: SQLAlchemy database models
- **config.py**: Application configuration

### Database Models
- **User**: Stores user accounts with role-based access
- **Donation**: Food donation listings
- **Request**: Food requests from receivers
- **Assignment**: Volunteer delivery tasks
- **Notification**: Real-time notifications
- **Message**: In-app messaging

### Frontend
- **Templates**: Jinja2 templates with Bootstrap 5
- **Static Assets**: CSS and JavaScript for styling and interactivity
- **WebSocket**: Real-time updates using Socket.IO

### Key Features

#### Donor Features
- Post food donations with details (name, type, quantity, expiry, location)
- Upload food images
- Manage donation listings (edit/delete)
- Approve/reject receiver requests
- Assign volunteers to deliveries
- Receive expiry reminders

#### Receiver Features
- Browse available food donations
- Search and filter by name, type, and location
- Request donations from donors
- Track request status (pending/approved/rejected)
- Receive notifications on request updates

#### Volunteer Features
- View assigned delivery tasks
- Accept delivery assignments
- Mark deliveries as completed
- Track delivery history

#### Admin Features
- Manage all users (activate/deactivate)
- Moderate donations
- View platform analytics
- Track impact metrics (meals served, waste reduced)

### Technology Stack
- **Backend**: Flask, Flask-SQLAlchemy, Flask-Login, Flask-SocketIO
- **Database**: PostgreSQL (via DATABASE_URL environment variable)
- **Frontend**: HTML5, Bootstrap 5, JavaScript, Socket.IO
- **Real-time**: WebSocket for notifications and messaging
- **Image Handling**: Pillow for basic image uploads

### Environment Variables (Required)
The application requires these environment variables to be set before startup:

- **`DATABASE_URL`** (Required): PostgreSQL database connection string
  - Format: `postgresql://user:password@host:port/database`
  - Automatically set by Replit's PostgreSQL database tool
  
- **`SESSION_SECRET`** (Required): Secure random key for Flask sessions
  - Must be a cryptographically secure random string
  - Automatically set by Replit environment
  
- Additional database credentials (auto-configured):
  - `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE`

**Note**: The application will fail to start with a clear error message if required environment variables are not configured.

### Demo Accounts
- **Admin**: username: `admin`, password: `admin123`
- **Donor**: username: `donor`, password: `donor123`
- **Receiver**: username: `receiver`, password: `receiver123`
- **Volunteer**: username: `volunteer`, password: `volunteer123`

### Workflow
- **FoodConnect Server**: Runs on port 5000 using `python app.py`

### File Structure
```
├── app.py                 # Main Flask application
├── models.py             # Database models
├── config.py             # Configuration
├── templates/            # HTML templates
│   ├── base.html        # Base template with navigation
│   ├── login.html       # Login page
│   ├── register.html    # Registration page
│   ├── donor_dashboard.html
│   ├── receiver_dashboard.html
│   ├── volunteer_dashboard.html
│   ├── admin_dashboard.html
│   ├── new_donation.html
│   ├── edit_donation.html
│   ├── search.html
│   ├── messages.html
│   ├── chat.html
│   ├── admin_users.html
│   ├── admin_donations.html
│   └── admin_analytics.html
├── static/
│   ├── css/
│   │   └── style.css    # Custom styles
│   ├── js/
│   │   └── notifications.js  # Real-time notifications
│   └── uploads/         # User-uploaded images
└── replit.md           # This documentation
```

## User Preferences
- Stack: Python/Flask backend with Bootstrap frontend
- Features excluded: Email/phone verification, live map integration, advanced image optimization
- Design: Clean, mobile-responsive, user-friendly interface

## Next Phase Enhancements
- Email notification system for critical alerts
- Static map display for donation locations
- Image compression and thumbnails
- Advanced filtering and saved searches
- Individual user impact tracking
- Donation history export
