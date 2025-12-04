from django.shortcuts import render
from .img_utils import process_shg_image
from django.shortcuts import render
from django.http import JsonResponse
from django.contrib import messages  # ← ADD THIS
from .models import *
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import *
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import os
from .ai_utils import process_audio_voice
from django.http import JsonResponse
  # <--- Make sure this is imported
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import os
from .ai_utils import process_audio_voice
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse

from django.core.files.storage import default_storage, FileSystemStorage # <--- Added here
from django.core.files.base import ContentFile
import os
from .ai_utils import process_audio_voice
from .img_utils import process_shg_image  # Make sure this is here too
from .models import *


def home(request):
    return render(request,'index.html')

def about(request):
    return render(request,'about.html')

def mainpage(request):
    return render(request,'main.html')

def program(request):
    return render(request,'program.html')

def register(request):
    return render(request,'register.html')

def userregister(request):
    return render(request,'userRegister.html')


from .models import GeneralUser


def register_user(request):
    if request.method == "POST":
        # 1. Get data
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone_number = request.POST.get('phone_number')
        address = request.POST.get('address')
        city = request.POST.get('city')
        pincode = request.POST.get('pincode')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # 2. Basic Validation
        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return redirect('user_register')

        if GeneralUser.objects.filter(email=email).exists():
            messages.error(request, "Email already registered!")
            return redirect('user_register')

        # 3. Save
        user = GeneralUser(
            full_name=full_name,
            email=email,
            phone_number=phone_number,
            address=address,
            city=city,
            pincode=pincode,
            password=password
        )
        user.save()

        messages.success(request, "Account created successfully! You can now login.")
        return redirect('user_register')

    return render(request, 'userRegister.html')


def register_shg(request):
    if request.method == "POST":
        # 1. Get data from the HTML form
        shg_name = request.POST.get('shg_name')
        person_name = request.POST.get('person_name')
        phone_number = request.POST.get('phone_number')
        email = request.POST.get('email')
        formation_date = request.POST.get('formation_date')
        male_members = request.POST.get('male_members')
        female_members = request.POST.get('female_members')
        description = request.POST.get('description')

        # 2. Save to Database
        # Note: We don't need to convert members to int because we set them as CharField
        registration = SHGRegistration(
            shg_name=shg_name,
            person_name=person_name,
            phone_number=phone_number,
            email=email if email else None,  # Handle empty email if optional
            formation_date=formation_date,
            male_members=male_members,
            female_members=female_members,
            description=description
        )
        registration.save()

        # 3. Create Success Message
        messages.success(request, "Registration Successful! Your SHG has been added.")

        # 4. Refresh page (Redirect prevents double submission)
        return redirect('register_shg')

    return render(request, 'register.html')


def shg_login(request):
    context = {'otp_sent': False}
    if request.method == 'POST':
        if 'send_otp' in request.POST:
            mobile = request.POST.get('phone_number')
            if SHGRegistration.objects.filter(phone_number=mobile).exists():
                request.session['login_mobile'] = mobile
                request.session['dummy_otp'] = '1234'
                messages.success(request, "OTP Sent! (Use 1234)")
                context['otp_sent'] = True
                context['mobile'] = mobile
            else:
                messages.error(request, "SHG not registered.")
                context['mobile'] = mobile

        elif 'verify_login' in request.POST:
            entered_otp = request.POST.get('otp')
            stored_otp = request.session.get('dummy_otp')

            if entered_otp == stored_otp:
                # --- NEW: Set Session Variable ---
                request.session['is_shg_logged_in'] = True
                messages.success(request, "Login Successful!")
                return redirect('shg_dashboard')  # Redirect to new dashboard
            else:
                messages.error(request, "Invalid OTP.")
                context['otp_sent'] = True
                context['mobile'] = request.session.get('login_mobile')

    return render(request, 'shg_login.html', context)


# 2. Create Dashboard View
def shg_dashboard(request):
    # Security Check: Redirect to login if not logged in
    if not request.session.get('is_shg_logged_in'):
        return redirect('shg_login')
    return render(request, 'shg_dashboard.html')


# 3. Create Add Product View
def add_product(request):
    if not request.session.get('is_shg_logged_in'):
        return redirect('shg_login')

    if request.method == "POST":
        product_name = request.POST.get('product_name')
        price = request.POST.get('price')
        description = request.POST.get('description')

        # Handle Multiple Images
        raw_images = request.FILES.getlist('product_images')  # Note: 'product_images' plural

        processed_image_urls = []
        fs = FileSystemStorage()

        for raw_img in raw_images:
            # 1. Process the image with AI
            processed_file = process_shg_image(raw_img)

            if processed_file:
                # 2. Save to Media folder
                filename = fs.save(f"products/{processed_file.name}", processed_file)
                file_url = fs.url(filename)
                processed_image_urls.append(file_url)
            else:
                messages.warning(request, f"Could not process {raw_img.name}")

        # In a real app, you would save 'product_name' and these URLs to your Database here.
        # For now, we will pass them back to the template to Show the User.

        context = {
            'success': True,
            'product_name': product_name,
            'processed_images': processed_image_urls
        }
        return render(request, 'add_product.html', context)

    return render(request, 'add_product.html')


# 4. Create Logout View
def shg_logout(request):
    request.session.flush()  # Clears all session data
    messages.success(request, "You have been logged out.")
    return redirect('index')


@csrf_exempt  # <--- This is crucial for the voice upload to work without 403 errors
def process_voice_input(request):
    if request.method == 'POST':
        if 'audio_data' not in request.FILES:
            return JsonResponse({'error': 'No audio file provided'}, status=400)

        audio_file = request.FILES['audio_data']

        # Save temp file
        file_path = default_storage.save(f"temp_voice/{audio_file.name}", ContentFile(audio_file.read()))
        full_path = os.path.join(default_storage.location, file_path)

        # Run AI
        result = process_audio_voice(full_path)

        # Cleanup
        if os.path.exists(full_path):
            os.remove(full_path)

        return JsonResponse(result)

    return JsonResponse({'error': 'Invalid request'}, status=400)