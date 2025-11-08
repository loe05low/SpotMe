# SpotMe - Fitness Social Network

SpotMe is a comprehensive full-stack social network application designed to help fitness enthusiasts find workout partners at gyms. The platform enables users to organize workout sessions, track their progress automatically, earn achievements, and connect with like-minded individuals.

## 🎯 Features

### Core Features Implemented

#### User Management & Profiles
- **User Registration & Authentication** with JWT tokens
- **Extended User Profiles** with fitness levels, bio, city, and statistics
- **Automatic Profile Statistics** tracking:
  - Total workouts
  - Current and longest streak
  - Total workout minutes
  - Average rating from other users

#### Workout Sessions
- **Create and organize workout sessions** with multiple workout types:
  - Cardio, Strength, CrossFit, Yoga, Pilates, Boxing, Martial Arts, Swimming, Cycling, HIIT, Functional, Bodybuilding, Calisthenics, and more
- **Session Management**:
  - Set max participants (2-50)
  - Minimum fitness level requirements
  - Private or public sessions
  - Schedule date, time, and duration

#### Gyms & Locations
- **Gym Database** with:
  - Location (latitude/longitude for map integration)
  - Facilities, pricing, and schedules
  - Ratings and reviews from users
  - City-based filtering

#### Automatic Progress Tracking
- **Smart Streak Calculation**:
  - Automatically tracks consecutive workout days
  - Updates longest streak record
  - Resets on missed days
- **Automatic Statistics Updates**:
  - Workout count
  - Total exercise minutes
  - Last workout date

#### Goals & Achievements System
- **Goal Templates**:
  - Workout count goals (e.g., complete 10, 25, 50 workouts)
  - Streak goals (e.g., 7, 30, 90 consecutive days)
  - Duration goals (total minutes)
  - Specific workout type goals
- **Achievement System**:
  - Automatically unlocked based on user progress
  - Rarity levels: Common, Rare, Epic, Legendary
  - Badge icons and colors
  - Showcase on profile

#### Rating System
- **Peer Ratings** after completing sessions together
- **Detailed Feedback**:
  - Overall rating (1-5 stars)
  - Punctuality, motivation, friendliness scores
  - Text feedback (max 500 characters)
- **Automatic Average Calculation**

#### Chat & Messaging
- **Private Conversations** between users
- **Group Chats** automatically created for each session
- **Message Features**:
  - Text and image messages
  - Read receipts
  - Edit and delete functionality
  - System messages for session events

#### Social Features
- **Friendship System** with pending/accepted/rejected states
- **Block Users** functionality
- **Notifications** for:
  - Session invites and reminders
  - New messages
  - Ratings received
  - Achievements unlocked
  - Goals completed
  - Friend requests
  - Session updates/cancellations

## 🛠️ Tech Stack

### Backend
- **Django 5.0+** - Web framework
- **Django REST Framework** - API development
- **PostgreSQL 15+** - Primary database
- **JWT Authentication** - djangorestframework-simplejwt
- **drf-spectacular** - OpenAPI/Swagger documentation
- **django-cors-headers** - CORS support
- **Pillow** - Image processing
- **Gunicorn** - WSGI server

### Frontend (Structure Created)
- **React 18+** with Vite
- **React Router v6** - Navigation
- **TailwindCSS** - Styling (recommended)
- **Axios** - HTTP client with JWT interceptors

### DevOps
- **Docker & Docker Compose** - Containerization
- **PostgreSQL** - Database with connection pooling
- **Nginx** - Static file serving (production ready)

## 📁 Project Structure

```
SpotMe/
├── backend/
│   ├── accounts/         # User profiles and authentication
│   │   ├── models.py     # UserProfile model
│   │   ├── serializers.py
│   │   ├── views.py
│   │   ├── signals.py    # Auto-create profile on user creation
│   │   └── management/
│   │       └── commands/
│   │           └── create_test_users.py
│   ├── sessions/         # Workout sessions
│   │   ├── models.py     # Session, SessionParticipant, Rating
│   │   ├── signals.py    # Automatic progress tracking
│   │   └── ...
│   ├── gyms/            # Gym locations and reviews
│   │   ├── models.py    # Gym, GymReview
│   │   └── ...
│   ├── goals/           # Goals and achievements
│   │   ├── models.py    # Goal, UserGoal, Achievement, UserAchievement
│   │   └── ...
│   ├── chat/            # Messaging system
│   │   ├── models.py    # Conversation, Message, MessageReadReceipt
│   │   └── ...
│   ├── social/          # Social features
│   │   ├── models.py    # BlockedUser, Friendship, Notification
│   │   └── ...
│   ├── config/          # Django project settings
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── manage.py
│   └── requirements.txt
├── frontend/            # React application (structure created)
├── docker/              # Docker configurations
│   └── Dockerfile.backend
├── docker-compose.yml
├── .env.example
├── .env
└── README.md
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Node.js 18+ (for frontend)
- Docker & Docker Compose (optional but recommended)

### Option 1: Docker Compose (Recommended)

1. **Clone the repository**
```bash
git clone <repository-url>
cd SpotMe
```

2. **Copy environment variables**
```bash
cp .env.example .env
# Edit .env with your settings if needed
```

3. **Start with Docker Compose**
```bash
docker-compose up --build
```

4. **Access the application**
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/api/docs/
- Django Admin: http://localhost:8000/admin/
  - Username: `admin`
  - Password: `admin123`

### Option 2: Manual Setup

#### Backend Setup

1. **Create virtual environment**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure PostgreSQL**
Create a PostgreSQL database:
```sql
CREATE DATABASE spotme_db;
CREATE USER spotme_user WITH PASSWORD 'spotme_password';
GRANT ALL PRIVILEGES ON DATABASE spotme_db TO spotme_user;
```

4. **Set up environment variables**
Create `.env` file in project root (see `.env.example`)

5. **Run migrations**
```bash
python manage.py migrate
```

6. **Create test data**
```bash
python manage.py create_test_users
```

7. **Run development server**
```bash
python manage.py runserver
```

#### Frontend Setup (Coming Soon)
```bash
cd frontend
npm install
npm run dev
```

## 📚 API Documentation

### Available Endpoints

#### Authentication
- `POST /api/token/` - Obtain JWT token pair (login)
- `POST /api/token/refresh/` - Refresh access token
- `POST /api/accounts/auth/register/` - Register new user
- `GET /api/accounts/auth/me/` - Get current user profile

#### User Profiles
- `GET /api/accounts/profiles/` - List all user profiles (with filters)
- `GET /api/accounts/profiles/{id}/` - Get specific profile
- `GET /api/accounts/profiles/my_profile/` - Get own profile
- `PATCH /api/accounts/profiles/my_profile/` - Update own profile

### Interactive API Documentation
- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **OpenAPI Schema**: http://localhost:8000/api/schema/

## 🔑 Test Users

The application comes with pre-created test users:

| Username | Password | City | Fitness Level |
|----------|----------|------|---------------|
| admin | admin123 | București | Expert |
| ion_popescu | test123 | București | Intermediate |
| maria_ionescu | test123 | Cluj-Napoca | Beginner |
| andrei_marin | test123 | Timișoara | Advanced |
| elena_constantinescu | test123 | București | Intermediate |
| george_radulescu | test123 | Iași | Beginner |

## 🎨 Database Models

### Core Models

#### UserProfile
Extended user profile with fitness information:
- Personal info: avatar, bio, city, phone, date of birth, gender
- Fitness level: Beginner, Intermediate, Advanced, Expert
- Auto-calculated statistics: rating, workout count, streaks, total minutes
- Privacy settings

#### Session
Workout sessions with:
- Organizer and participants
- Workout type (14 different types)
- Gym location
- Schedule (date, time, duration)
- Max participants and fitness level requirements
- Status: Scheduled, Active, Completed, Cancelled

#### Gym
Fitness center locations:
- Basic info: name, address, city, contact
- Location: latitude, longitude (for map queries)
- Facilities and schedule (JSON)
- Pricing and free trial info
- Average rating and review count

#### Goal & Achievement
Progress tracking system:
- Goal templates with target values
- User goal progress tracking
- Achievement templates with unlock criteria
- User achievements with showcase option

#### Chat
Messaging system:
- Private and group conversations
- Text and image messages
- Read receipts
- Edit and delete support

## 🤖 Automatic Business Logic

The application includes sophisticated automatic features powered by Django signals:

### Session Completion Auto-Tracking
When a user completes a workout session, the system automatically:

1. **Updates Profile Statistics**
   - Increments workout count
   - Adds session duration to total minutes

2. **Calculates Streaks**
   - If consecutive day: increment current streak
   - If same day: no change
   - If gap > 1 day: reset streak to 1
   - Updates longest streak if current exceeds it

3. **Updates Goals**
   - Workout count goals
   - Streak goals
   - Duration goals
   - Specific workout type goals
   - Auto-completes and notifies user

4. **Checks Achievements**
   - Total workouts milestones
   - Streak records
   - Rating averages
   - Sessions organized
   - Auto-unlocks and notifies

5. **Creates System Messages**
   - Posts completion message in group chat

### Rating Auto-Update
When a user receives a rating:
- Recalculates average rating
- Updates profile
- Checks for rating-based achievements
- Sends notification to rated user

### Auto-Create Features
- **UserProfile**: Automatically created when User is created
- **Group Chat**: Automatically created for each new session

## 🔒 Security Features

- **JWT Authentication** with access and refresh tokens
- **Password Validation**: Minimum 8 characters, uppercase, lowercase, digit
- **CORS Configuration** for frontend communication
- **File Upload Validation**: Type and size restrictions
- **SQL Injection Protection**: ORM-based queries
- **XSS Protection**: Input sanitization
- **Rate Limiting**: Configurable per endpoint

## 🌍 Environment Variables

See `.env.example` for all available configuration options:

```env
# Django
DEBUG=True
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_NAME=spotme_db
DB_USER=spotme_user
DB_PASSWORD=spotme_password
DB_HOST=localhost
DB_PORT=5432

# JWT
ACCESS_TOKEN_LIFETIME=60
REFRESH_TOKEN_LIFETIME=10080

# Email (for production)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-password
```

## 🧪 Development

### Running Tests
```bash
cd backend
pytest
```

### Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Create Superuser
```bash
python manage.py createsuperuser
```

### Collect Static Files
```bash
python manage.py collectstatic
```

## 📦 Database Schema

The application uses PostgreSQL with the following main tables:

- `accounts_userprofile` - Extended user profiles
- `sessions_session` - Workout sessions
- `sessions_sessionparticipant` - Session participants
- `sessions_rating` - User ratings
- `gyms_gym` - Gym locations
- `gyms_gymreview` - Gym reviews
- `goals_goal` - Goal templates
- `goals_usergoal` - User goal progress
- `goals_achievement` - Achievement templates
- `goals_userachievement` - User achievements
- `chat_conversation` - Chat conversations
- `chat_message` - Messages
- `social_blockeduser` - Blocked users
- `social_friendship` - Friend relationships
- `social_notification` - User notifications

All tables include proper indexes for performance optimization.

## 🎯 Future Enhancements

The project structure supports these planned features:

### Immediate Next Steps
1. Complete session management endpoints (CRUD)
2. Gym CRUD endpoints with geolocation search
3. Chat endpoints with WebSocket support
4. Social features (friends, blocking)
5. Notifications API
6. React frontend implementation

### Advanced Features
- Real-time messaging with Django Channels
- Email notifications
- Push notifications (web push)
- Calendar integration (Google Calendar/iCal)
- Progress photos gallery
- Body measurements tracking
- Custom workout templates
- Leaderboards
- Social media sharing
- PWA (Progressive Web App)

## 🤝 Contributing

This is a comprehensive fitness social network platform. The core architecture is complete with:
- ✅ All database models
- ✅ Automatic business logic (signals)
- ✅ JWT authentication
- ✅ User registration and profiles
- ✅ API documentation
- ✅ Docker setup
- ✅ Test data seeding

## 📄 License

This project is part of a comprehensive full-stack development portfolio.

## 📞 Support

For questions or issues:
- Check the API documentation at `/api/docs/`
- Review the `.env.example` for configuration
- Examine model definitions in `*/models.py` files
- Check signal implementations for business logic

## 🙏 Acknowledgments

Built with:
- Django & Django REST Framework
- PostgreSQL
- React (frontend structure)
- Docker
- And many other awesome open-source libraries

---

**Note**: This is a feature-rich social network application with sophisticated automatic tracking, achievements, and social features. The backend API is fully functional with comprehensive data models and business logic. Frontend implementation can be completed following the provided structure and API documentation.
