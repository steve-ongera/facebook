
# facebook_app/urls.py (app-specific urls)
from django.urls import path
from . import views

urlpatterns = [
    # Authentication URLs
    path('', views.home, name='home'),
    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.user_logout, name='logout'),
    
    # Profile URLs
    path('profile/<str:username>/', views.profile_view, name='profile'),
    path('profile/<str:username>/edit/', views.edit_profile, name='edit_profile'),
    path('profile/<str:username>/photos/', views.user_photos, name='user_photos'),
    
    # Post URLs
    path('post/create/', views.create_post, name='create_post'),
    path('post/<int:pk>/', views.post_detail, name='post_detail'),
    path('post/<int:pk>/edit/', views.edit_post, name='edit_post'),
    path('post/<int:pk>/delete/', views.delete_post, name='delete_post'),
    
    # Like/Unlike URLs
    path('post/<int:pk>/like/', views.like_post, name='like_post'),
    path('comment/<int:pk>/like/', views.like_comment, name='like_comment'),
    
    # Comment URLs
    path('post/<int:pk>/comment/', views.add_comment, name='add_comment'),
    path('comment/<int:pk>/reply/', views.reply_comment, name='reply_comment'),
    path('comment/<int:pk>/delete/', views.delete_comment, name='delete_comment'),
    
    # Friend URLs
    path('friends/', views.friends_list, name='friends_list'),
    path('friends/requests/', views.friend_requests, name='friend_requests'),
    path('friends/suggestions/', views.friend_suggestions, name='friend_suggestions'),
    path('friends/send_request/<str:username>/', views.send_friend_request, name='send_friend_request'),
    path('friends/accept/<int:pk>/', views.accept_friend_request, name='accept_friend_request'),
    path('friends/decline/<int:pk>/', views.decline_friend_request, name='decline_friend_request'),
    path('friends/remove/<str:username>/', views.remove_friend, name='remove_friend'),
    
    # Messages URLs
    path('messages/', views.messages_list, name='messages_list'),
    path('messages/<str:username>/', views.conversation, name='conversation'),
    path('messages/<str:username>/send/', views.send_message, name='send_message'),
    
    # Notification URLs
    path('notifications/', views.notifications, name='notifications'),
    path('notifications/mark_read/<int:pk>/', views.mark_notification_read, name='mark_notification_read'),
    path('notifications/mark_all_read/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
    
    # Search URLs
    path('search/', views.search, name='search'),
    path('search/people/', views.search_people, name='search_people'),
    path('search/posts/', views.search_posts, name='search_posts'),
    
    # Photo URLs
    path('photos/', views.all_photos, name='all_photos'),
    path('photo/<int:pk>/', views.photo_detail, name='photo_detail'),
    path('photo/upload/', views.upload_photo, name='upload_photo'),
    path('photo/<int:pk>/delete/', views.delete_photo, name='delete_photo'),
    
    # Album URLs
    path('albums/', views.albums_list, name='albums_list'),
    path('album/<int:pk>/', views.album_detail, name='album_detail'),
    path('album/create/', views.create_album, name='create_album'),
    path('album/<int:pk>/edit/', views.edit_album, name='edit_album'),
    path('album/<int:pk>/delete/', views.delete_album, name='delete_album'),
    
    # Group URLs
    path('groups/', views.groups_list, name='groups_list'),
    path('group/<int:pk>/', views.group_detail, name='group_detail'),
    path('group/create/', views.create_group, name='create_group'),
    path('group/<int:pk>/join/', views.join_group, name='join_group'),
    path('group/<int:pk>/leave/', views.leave_group, name='leave_group'),
    path('group/<int:pk>/post/', views.create_group_post, name='create_group_post'),
    
    # Page URLs
    path('pages/', views.pages_list, name='pages_list'),
    path('page/<int:pk>/', views.page_detail, name='page_detail'),
    path('page/create/', views.create_page, name='create_page'),
    path('page/<int:pk>/follow/', views.follow_page, name='follow_page'),
    path('page/<int:pk>/unfollow/', views.unfollow_page, name='unfollow_page'),
    
    # Settings URLs
    path('settings/', views.user_settings, name='user_settings'),
    path('settings/privacy/', views.privacy_settings, name='privacy_settings'),
    path('settings/password/', views.change_password, name='change_password'),
    
    # API-like endpoints for AJAX
    path('api/get_notifications/', views.get_notifications_json, name='get_notifications_json'),
    path('api/get_messages_count/', views.get_messages_count, name='get_messages_count'),
    path('api/search_users/', views.search_users_ajax, name='search_users_ajax'),
]