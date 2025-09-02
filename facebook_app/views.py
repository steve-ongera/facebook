from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.http import JsonResponse, HttpResponseForbidden
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST
import json

from .models import (
    Profile, Post, Comment, Like, FriendRequest, Friendship,
    Message, Conversation, Photo, Album, Group, GroupPost,
    Page, Notification
)
from .forms import (
    UserRegistrationForm, CustomLoginForm, ProfileForm, UserUpdateForm,
    PostForm, CommentForm, ReplyForm, MessageForm, PhotoUploadForm,
    AlbumForm, GroupForm, GroupPostForm, PageForm, SearchForm,
    PrivacySettingsForm, PasswordChangeForm
)

# Authentication Views
def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Create profile for the user
            Profile.objects.create(user=user)
            messages.success(request, 'Account created successfully! You can now log in.')
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'registration/register.html', {'form': form})

def user_login(request):
    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
    else:
        form = CustomLoginForm()
    return render(request, 'registration/login.html', {'form': form})

@login_required
def user_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')

# Home and Feed Views
@login_required
def home(request):
    # Get friends' posts and user's own posts
    friends = Friendship.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    ).values_list('user1', 'user2')
    
    friend_ids = []
    for friendship in friends:
        if friendship[0] == request.user.id:
            friend_ids.append(friendship[1])
        else:
            friend_ids.append(friendship[0])
    
    # Include user's own posts and friends' posts
    posts = Post.objects.filter(
        Q(author=request.user) | Q(author__id__in=friend_ids)
    ).select_related('author', 'author__profile').prefetch_related(
        'comments', 'likes', 'comments__author'
    ).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)
    
    # Post creation form
    post_form = PostForm()
    
    context = {
        'posts': posts,
        'post_form': post_form,
    }
    return render(request, 'facebook_app/home.html', context)

# Profile Views
@login_required
def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    profile, created = Profile.objects.get_or_create(user=profile_user)
    
    # Check friendship status
    is_friend = False
    friend_request_sent = False
    friend_request_received = False
    
    if request.user != profile_user:
        is_friend = Friendship.objects.filter(
            Q(user1=request.user, user2=profile_user) |
            Q(user1=profile_user, user2=request.user)
        ).exists()
        
        friend_request_sent = FriendRequest.objects.filter(
            from_user=request.user, to_user=profile_user, status='pending'
        ).exists()
        
        friend_request_received = FriendRequest.objects.filter(
            from_user=profile_user, to_user=request.user, status='pending'
        ).exists()
    
    # Get user's posts
    posts = Post.objects.filter(author=profile_user).select_related(
        'author', 'author__profile'
    ).prefetch_related('comments', 'likes').order_by('-created_at')
    
    # Pagination
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    posts = paginator.get_page(page_number)
    
    # Get user's photos
    photos = Photo.objects.filter(user=profile_user).order_by('-created_at')[:9]
    
    # Get friends count
    friends_count = Friendship.objects.filter(
        Q(user1=profile_user) | Q(user2=profile_user)
    ).count()
    
    context = {
        'profile_user': profile_user,
        'profile': profile,
        'posts': posts,
        'photos': photos,
        'friends_count': friends_count,
        'is_friend': is_friend,
        'friend_request_sent': friend_request_sent,
        'friend_request_received': friend_request_received,
    }
    return render(request, 'facebook_app/profile.html', context)

@login_required
def edit_profile(request, username):
    if request.user.username != username:
        return HttpResponseForbidden("You can only edit your own profile.")
    
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('profile', username=request.user.username)
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileForm(instance=profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
    }
    return render(request, 'facebook_app/edit_profile.html', context)

# Post Views
@login_required
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            messages.success(request, 'Post created successfully!')
            return redirect('home')
    return redirect('home')

@login_required
def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    comments = post.comments.filter(parent=None).select_related(
        'author', 'author__profile'
    ).prefetch_related('replies')
    
    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            
            # Create notification for post author
            if post.author != request.user:
                Notification.objects.create(
                    recipient=post.author,
                    sender=request.user,
                    notification_type='comment',
                    message=f'{request.user.get_full_name() or request.user.username} commented on your post',
                    post=post,
                    comment=comment
                )
            
            messages.success(request, 'Comment added successfully!')
            return redirect('post_detail', pk=pk)
    else:
        comment_form = CommentForm()
    
    context = {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
    }
    return render(request, 'facebook_app/post_detail.html', context)

@login_required
def edit_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, 'Post updated successfully!')
            return redirect('post_detail', pk=pk)
    else:
        form = PostForm(instance=post)
    
    context = {
        'form': form,
        'post': post,
    }
    return render(request, 'facebook_app/edit_post.html', context)

@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    
    if request.method == 'POST':
        post.delete()
        messages.success(request, 'Post deleted successfully!')
        return redirect('home')
    
    return render(request, 'facebook_app/delete_post.html', {'post': post})

# Like Views
@login_required
@require_POST
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
        # Create notification for post author
        if post.author != request.user:
            Notification.objects.create(
                recipient=post.author,
                sender=request.user,
                notification_type='like',
                message=f'{request.user.get_full_name() or request.user.username} liked your post',
                post=post
            )
    
    likes_count = post.likes.count()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'liked': liked,
            'likes_count': likes_count
        })
    
    return redirect('post_detail', pk=pk)

@login_required
@require_POST
def like_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, comment=comment)
    
    if not created:
        like.delete()
        liked = False
    else:
        liked = True
        # Create notification for comment author
        if comment.author != request.user:
            Notification.objects.create(
                recipient=comment.author,
                sender=request.user,
                notification_type='like',
                message=f'{request.user.get_full_name() or request.user.username} liked your comment',
                comment=comment
            )
    
    likes_count = comment.likes.count()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'liked': liked,
            'likes_count': likes_count
        })
    
    return redirect('post_detail', pk=comment.post.pk)

# Comment Views
@login_required
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            messages.success(request, 'Comment added successfully!')
    
    return redirect('post_detail', pk=pk)

@login_required
def reply_comment(request, pk):
    parent_comment = get_object_or_404(Comment, pk=pk)
    
    if request.method == 'POST':
        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.post = parent_comment.post
            reply.author = request.user
            reply.parent = parent_comment
            reply.save()
            
            # Create notification for parent comment author
            if parent_comment.author != request.user:
                Notification.objects.create(
                    recipient=parent_comment.author,
                    sender=request.user,
                    notification_type='comment',
                    message=f'{request.user.get_full_name() or request.user.username} replied to your comment',
                    post=parent_comment.post,
                    comment=reply
                )
            
            messages.success(request, 'Reply added successfully!')
    
    return redirect('post_detail', pk=parent_comment.post.pk)

@login_required
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk, author=request.user)
    post_pk = comment.post.pk
    
    if request.method == 'POST':
        comment.delete()
        messages.success(request, 'Comment deleted successfully!')
    
    return redirect('post_detail', pk=post_pk)

# Friend Views
@login_required
def friends_list(request):
    friendships = Friendship.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    ).select_related('user1', 'user2', 'user1__profile', 'user2__profile')
    
    friends = []
    for friendship in friendships:
        friend = friendship.user2 if friendship.user1 == request.user else friendship.user1
        friends.append(friend)
    
    # Pagination
    paginator = Paginator(friends, 20)
    page_number = request.GET.get('page')
    friends = paginator.get_page(page_number)
    
    context = {
        'friends': friends,
    }
    return render(request, 'facebook_app/friends_list.html', context)

@login_required
def friend_requests(request):
    # Received requests
    received_requests = FriendRequest.objects.filter(
        to_user=request.user, status='pending'
    ).select_related('from_user', 'from_user__profile')
    
    # Sent requests
    sent_requests = FriendRequest.objects.filter(
        from_user=request.user, status='pending'
    ).select_related('to_user', 'to_user__profile')
    
    context = {
        'received_requests': received_requests,
        'sent_requests': sent_requests,
    }
    return render(request, 'facebook_app/friend_requests.html', context)

@login_required
def friend_suggestions(request):
    # Get friends of friends who are not already friends
    friends = Friendship.objects.filter(
        Q(user1=request.user) | Q(user2=request.user)
    ).values_list('user1', 'user2')
    
    friend_ids = []
    for friendship in friends:
        if friendship[0] == request.user.id:
            friend_ids.append(friendship[1])
        else:
            friend_ids.append(friendship[0])
    
    # Get friends of friends
    suggestions = User.objects.filter(
        Q(friendships_initiated__user2__id__in=friend_ids) |
        Q(friendships_received__user1__id__in=friend_ids)
    ).exclude(id=request.user.id).exclude(id__in=friend_ids).distinct()
    
    # Exclude users with pending friend requests
    pending_requests = FriendRequest.objects.filter(
        Q(from_user=request.user) | Q(to_user=request.user),
        status='pending'
    ).values_list('from_user', 'to_user')
    
    exclude_ids = []
    for req in pending_requests:
        exclude_ids.extend([req[0], req[1]])
    
    suggestions = suggestions.exclude(id__in=exclude_ids)[:10]
    
    context = {
        'suggestions': suggestions,
    }
    return render(request, 'facebook_app/friend_suggestions.html', context)

@login_required
def send_friend_request(request, username):
    to_user = get_object_or_404(User, username=username)
    
    if to_user == request.user:
        messages.error(request, "You cannot send a friend request to yourself.")
        return redirect('profile', username=username)
    
    # Check if they are already friends
    if Friendship.objects.filter(
        Q(user1=request.user, user2=to_user) |
        Q(user1=to_user, user2=request.user)
    ).exists():
        messages.error(request, "You are already friends with this user.")
        return redirect('profile', username=username)
    
    # Check if request already exists
    if FriendRequest.objects.filter(
        from_user=request.user, to_user=to_user, status='pending'
    ).exists():
        messages.error(request, "Friend request already sent.")
        return redirect('profile', username=username)
    
    # Create friend request
    friend_request = FriendRequest.objects.create(
        from_user=request.user,
        to_user=to_user
    )
    
    # Create notification
    Notification.objects.create(
        recipient=to_user,
        sender=request.user,
        notification_type='friend_request',
        message=f'{request.user.get_full_name() or request.user.username} sent you a friend request'
    )
    
    messages.success(request, 'Friend request sent successfully!')
    return redirect('profile', username=username)

@login_required
def accept_friend_request(request, pk):
    friend_request = get_object_or_404(
        FriendRequest, pk=pk, to_user=request.user, status='pending'
    )
    
    # Create friendship
    Friendship.objects.create(
        user1=friend_request.from_user,
        user2=friend_request.to_user
    )
    
    # Update request status
    friend_request.status = 'accepted'
    friend_request.save()
    
    # Create notification
    Notification.objects.create(
        recipient=friend_request.from_user,
        sender=request.user,
        notification_type='friend_accept',
        message=f'{request.user.get_full_name() or request.user.username} accepted your friend request'
    )
    
    messages.success(request, 'Friend request accepted!')
    return redirect('friend_requests')

@login_required
def decline_friend_request(request, pk):
    friend_request = get_object_or_404(
        FriendRequest, pk=pk, to_user=request.user, status='pending'
    )
    
    friend_request.status = 'declined'
    friend_request.save()
    
    messages.success(request, 'Friend request declined.')
    return redirect('friend_requests')

@login_required
def remove_friend(request, username):
    friend = get_object_or_404(User, username=username)
    
    friendship = Friendship.objects.filter(
        Q(user1=request.user, user2=friend) |
        Q(user1=friend, user2=request.user)
    ).first()
    
    if friendship:
        friendship.delete()
        messages.success(request, f'You are no longer friends with {friend.get_full_name() or friend.username}.')
    else:
        messages.error(request, 'You are not friends with this user.')
    
    return redirect('profile', username=username)