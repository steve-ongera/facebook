# Facebook Django Social Media Platform

A comprehensive Django-based social media platform with features similar to Facebook, including user profiles, friend connections, posts, messaging, groups, and pages.

## Features

### 👤 User Management
- **User Profiles**: Comprehensive user profiles with bio, profile picture, cover photo, and personal information
- **Friend System**: Send, accept, and decline friend requests with friendship management
- **Authentication**: Built on Django's robust authentication system

### 📝 Content Management
- **Posts**: Create text and image posts with privacy controls (Public, Friends, Only Me)
- **Comments**: Nested commenting system with reply functionality
- **Likes**: Like posts and comments with duplicate prevention
- **Media**: Photo uploads and album management

### 💬 Communication
- **Direct Messaging**: Private messaging system between users
- **Conversations**: Group conversations with multiple participants
- **Notifications**: Real-time notifications for friend requests, likes, comments, and mentions

### 🌐 Community Features
- **Groups**: Create and join groups with privacy settings (Public, Closed, Secret)
- **Pages**: Business/brand pages with followers and admin management
- **Group Posts**: Share content within specific groups

## Database Schema

### Core Models

#### User Profile
```python
Profile - Extended user information
├── user (OneToOne with Django User)
├── bio, profile_picture, cover_photo
├── personal_info (birth_date, location, work, education)
└── relationship_status
```

#### Social Connections
```python
FriendRequest - Friend request management
├── from_user, to_user
└── status (pending, accepted, declined)

Friendship - Established friendships
├── user1, user2
└── created_at
```

#### Content Models
```python
Post - User posts
├── author, content, image
├── privacy (public, friends, only_me)
└── timestamps

Comment - Post comments
├── post, author, content
├── parent (for nested replies)
└── timestamps

Like - Post/comment likes
├── user
├── post OR comment
└── created_at
```

#### Communication
```python
Message - Direct messages
├── sender, recipient, content
├── is_read
└── created_at

Conversation - Group conversations
├── participants (ManyToMany)
├── last_message
└── updated_at

Notification - System notifications
├── recipient, sender
├── notification_type, message
├── related objects (post, comment)
└── is_read
```

#### Community Features
```python
Group - User groups
├── name, description, admin
├── members (ManyToMany)
├── privacy (public, closed, secret)
└── cover_photo

Page - Business/brand pages
├── name, description, admin
├── followers (ManyToMany)
├── contact_info (website, phone, email)
└── profile_picture, cover_photo

GroupPost - Group-specific posts
├── group, author, content
├── image
└── created_at
```

#### Media Management
```python
Photo - User photos
├── user, image, caption
└── created_at

Album - Photo albums
├── user, title, description
├── photos (ManyToMany)
├── cover_photo, privacy
└── created_at
```

## Installation

### Prerequisites
- Python 3.8+
- Django 4.0+
- Pillow (for image handling)
- Database (SQLite for development, PostgreSQL for production)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd social-media-platform
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install django pillow
   # Add other dependencies as needed
   ```

4. **Configure settings**
   ```python
   # settings.py
   INSTALLED_APPS = [
       'django.contrib.admin',
       'django.contrib.auth',
       'django.contrib.contenttypes',
       'django.contrib.sessions',
       'django.contrib.messages',
       'django.contrib.staticfiles',
       'your_app_name',  # Replace with your app name
   ]

   # Media files configuration
   MEDIA_URL = '/media/'
   MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

   # Static files
   STATIC_URL = '/static/'
   STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
   ```

5. **Database setup**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run development server**
   ```bash
   python manage.py runserver
   ```

## Usage

### Key Features Implementation

#### Friend System
- Send friend requests to other users
- Accept or decline incoming requests
- View friends list and manage friendships

#### Posts and Interactions
- Create posts with text and images
- Set privacy levels (Public, Friends, Only Me)
- Comment on posts (with nested replies)
- Like posts and comments

#### Messaging
- Send direct messages to friends
- Group conversations with multiple participants
- Real-time notifications for new messages

#### Groups and Pages
- Create and join interest-based groups
- Admin group management and moderation
- Follow business/brand pages
- Share content within groups

#### Media Management
- Upload and organize photos in albums
- Set album privacy settings
- Use photos as profile pictures or cover photos

## File Structure

```
project/
├── models.py          # Database models (provided)
├── views.py           # View logic
├── urls.py            # URL routing
├── forms.py           # Django forms
├── templates/         # HTML templates
├── static/           # CSS, JS, images
├── media/            # User uploaded files
│   ├── profile_pics/
│   ├── cover_photos/
│   ├── post_images/
│   ├── user_photos/
│   └── group_covers/
└── migrations/       # Database migrations
```

## API Endpoints (Suggested)

### User Management
- `GET /profile/<user_id>/` - View user profile
- `POST /profile/edit/` - Edit own profile
- `POST /friends/request/<user_id>/` - Send friend request
- `POST /friends/accept/<request_id>/` - Accept friend request

### Content
- `GET /posts/` - View feed
- `POST /posts/create/` - Create new post
- `POST /posts/<post_id>/like/` - Like/unlike post
- `POST /posts/<post_id>/comment/` - Add comment

### Messaging
- `GET /messages/` - View conversations
- `POST /messages/send/` - Send message
- `GET /messages/<conversation_id>/` - View conversation

### Groups & Pages
- `GET /groups/` - List groups
- `POST /groups/create/` - Create group
- `POST /groups/<group_id>/join/` - Join group
- `GET /pages/` - List pages
- `POST /pages/<page_id>/follow/` - Follow page

## Security Considerations

### Privacy Controls
- Post privacy settings (Public, Friends, Only Me)
- Group privacy levels (Public, Closed, Secret)
- Album privacy controls

### Data Protection
- User data validation and sanitization
- Image upload restrictions and validation
- CSRF protection on all forms
- User authentication required for sensitive operations

### Permissions
- Users can only edit their own content
- Group admins have moderation privileges
- Page admins control page content
- Friend-only content visibility enforcement

## Performance Optimization

### Database Optimization
- Proper indexing on frequently queried fields
- Use `select_related()` and `prefetch_related()` for foreign keys
- Database query optimization for feeds and notifications

### Media Handling
- Image compression and resizing
- CDN integration for media files
- Lazy loading for image-heavy pages

### Caching
- Cache user feeds and popular content
- Session caching for frequently accessed data
- Redis integration for real-time features

## Deployment

### Production Checklist
- [ ] Configure production database (PostgreSQL recommended)
- [ ] Set up media file serving (AWS S3, Cloudinary)
- [ ] Configure email backend for notifications
- [ ] Set up HTTPS and security headers
- [ ] Configure logging and monitoring
- [ ] Set up backup strategy
- [ ] Configure caching (Redis/Memcached)

### Environment Variables
```bash
SECRET_KEY=your-secret-key
DEBUG=False
DATABASE_URL=postgresql://user:password@localhost/dbname
MEDIA_ROOT=/path/to/media/files
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue on GitHub
- Contact the development team
- Check the documentation wiki

## Roadmap

### Upcoming Features
- [ ] Real-time chat with WebSocket integration
- [ ] Video and audio calls
- [ ] Stories feature (temporary posts)
- [ ] Advanced search and filtering
- [ ] Mobile app API
- [ ] Content moderation tools
- [ ] Analytics dashboard
- [ ] Multi-language support

### Technical Improvements
- [ ] GraphQL API implementation
- [ ] Microservices architecture
- [ ] Advanced caching strategies
- [ ] AI-powered content recommendations
- [ ] Automated testing suite
- [ ] CI/CD pipeline setup