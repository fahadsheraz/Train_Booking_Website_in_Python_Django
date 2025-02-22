from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm, PasswordResetForm
from django.contrib.auth import update_session_auth_hash
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.contrib.auth import get_user_model
from .models import UserProfile
from django.conf import settings

User = get_user_model()

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, 'Successfully logged in!')
            return redirect('trains:dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'accounts/login.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'Successfully logged out!')
    return redirect('trains:home')

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        if password1 != password2:
            messages.error(request, 'Passwords do not match!')
            return redirect('accounts:register')
            
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return redirect('accounts:register')
            
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered!')
            return redirect('accounts:register')
            
        user = User.objects.create_user(username=username, email=email, password=password1)
        
        # Check if UserProfile instance already exists
        if UserProfile.objects.filter(user=user).exists():
            profile = UserProfile.objects.get(user=user)
        else:
            profile = UserProfile.objects.create(user=user)
        
        # UserProfile.objects.create(user=user)
        
        login(request, user)
        messages.success(request, 'Registration successful!')
        return redirect('trains:dashboard')
        
    return render(request, 'accounts/register.html')

@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html')

@login_required
def profile_edit(request):
    user = request.user
    profile = user.profile
    if request.method == 'POST':
        # Update user info
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        user.email = request.POST.get('email')
        
        
        # Update profile info
        profile.phone_number = request.POST.get('phone_number')
        profile.date_of_birth = request.POST.get('date_of_birth')
        profile.address = request.POST.get('address')
        profile.city = request.POST.get('city')
        profile.country = request.POST.get('country')
        
        print(f"Country Field Value: {profile.country}")
        user.save()
        
        if 'profile_picture' in request.FILES:
            profile.profile_picture = request.FILES['profile_picture']
            
        profile.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('accounts:profile_edit')
        
    return render(request, 'accounts/profile_edit.html', {'user': user, 'profile': profile})

@login_required
def password_change(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was successfully updated!')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'accounts/password_change.html', {'form': form})

def password_reset(request):
    if request.method == 'POST':
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            users = User.objects.filter(email=email)
            
            if users.exists():
                user = users.first()
                subject = 'Password Reset Request'
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                token = default_token_generator.make_token(user)
                reset_url = f"{request.scheme}://{request.get_host()}/accounts/password/reset/confirm/{uid}/{token}/"
                
                email_template_name = 'accounts/password_reset_email.html'
                context = {
                    'user': user,
                    'reset_url': reset_url,
                    'site_name': 'Train Booking System',
                }
                email_html_message = render_to_string(email_template_name, context)
                
                send_mail(
                    subject,
                    'Please click the link below to reset your password:',
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                    html_message=email_html_message,
                    fail_silently=False,
                )
                
                messages.success(request, 'Password reset email has been sent.')
                return redirect('accounts:login')
                
    else:
        form = PasswordResetForm()
    return render(request, 'accounts/password_reset.html', {'form': form})

def password_reset_confirm(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
        
    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            password1 = request.POST.get('password1')
            password2 = request.POST.get('password2')
            
            if password1 and password2 and password1 == password2:
                user.set_password(password1)
                user.save()
                messages.success(request, 'Password has been reset successfully!')
                return redirect('accounts:login')
            else:
                messages.error(request, 'Passwords do not match!')
        return render(request, 'accounts/password_reset_confirm.html')
    else:
        messages.error(request, 'Password reset link is invalid!')
        return redirect('accounts:password_reset')
