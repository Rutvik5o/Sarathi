from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import default_storage, FileSystemStorage
from django.core.files.base import ContentFile
from .image_processor import process_image_for_product
import os
from .models import *
from .ai_utils import process_audio_voice
from .img_utils import process_shg_image
import razorpay
from django.conf import settings
from .marketing_utils import generate_marketing_content
from django.http import JsonResponse
from .marketing_utils import generate_marketing_content
import json
import os
from crewai import Agent, Task, Crew, LLM
from django.db.models import Sum
import google.generativeai as genai
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

GEMINI_API_KEY = getattr(settings, 'GEMINI_API_KEY', '')
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
# ==========================================
# 1. STATIC PAGES
# ==========================================
def home(request):
    return render(request, 'index.html')


def about(request):
    return render(request, 'about.html')


def contact(request):
    return render(request, 'contact.html')


def blog(request):
    return render(request, 'blog.html')


def mainpage(request):
    return render(request, 'main.html')


def program(request):
    return render(request, 'program.html')


def register(request):
    return render(request, 'register.html')


def userregister(request):
    return render(request, 'userRegister.html')


# ==========================================
# 2. AUTHENTICATION & REGISTRATION
# ==========================================

# --- USER (BUYER) REGISTRATION ---
def register_user(request):
    if request.method == "POST":
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone_number = request.POST.get('phone_number')
        address = request.POST.get('address')
        city = request.POST.get('city')
        pincode = request.POST.get('pincode')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return redirect('user_register')

        if GeneralUser.objects.filter(email=email).exists():
            messages.error(request, "Email already registered!")
            return redirect('user_register')

        # Create User
        GeneralUser.objects.create(
            full_name=full_name, email=email, phone_number=phone_number,
            address=address, city=city, pincode=pincode, password=password
        )
        messages.success(request, "Account created! Please Login.")
        return redirect('user_login')

    return render(request, 'userRegister.html')


# --- SHG (SELLER) REGISTRATION ---
def register_shg(request):
    if request.method == "POST":
        shg_name = request.POST.get('shg_name')
        person_name = request.POST.get('person_name')
        phone_number = request.POST.get('phone_number')
        email = request.POST.get('email')
        location = request.POST.get('location')
        formation_date = request.POST.get('formation_date')
        male_members = request.POST.get('male_members')
        female_members = request.POST.get('female_members')
        description = request.POST.get('description')

        if SHGRegistration.objects.filter(phone_number=phone_number).exists():
            messages.error(request, "SHG with this phone already exists!")
            return redirect('register_shg')

        SHGRegistration.objects.create(
            shg_name=shg_name, person_name=person_name, phone_number=phone_number,
            email=email if email else None, formation_date=formation_date,
            male_members=male_members, female_members=female_members,location=location,
            description=description
        )
        messages.success(request, "SHG Registered! Please Login.")
        return redirect('shg_login')

    return render(request, 'register.html')


def shg_login(request):
    context = {'otp_sent': False}

    if request.method == 'POST':
        # --- PART 1: SEND OTP ---
        if 'send_otp' in request.POST:
            mobile = request.POST.get('phone_number')

            if SHGRegistration.objects.filter(phone_number=mobile).exists():
                request.session['login_mobile'] = mobile
                request.session['dummy_otp'] = '1234'  # Mock OTP
                messages.success(request, "OTP Sent! (Use 1234)")

                context['otp_sent'] = True
                context['mobile'] = mobile
            else:
                messages.error(request, "SHG number not found. Please register first.")
                context['mobile'] = mobile

        # --- PART 2: VERIFY OTP ---
        elif 'verify_login' in request.POST:
            entered_otp = request.POST.get('otp')
            stored_otp = request.session.get('dummy_otp')
            mobile = request.session.get('login_mobile')

            if entered_otp == stored_otp:
                try:
                    # 1. Fetch the Actual SHG Data
                    shg_data = SHGRegistration.objects.get(phone_number=mobile)

                    # 2. Set Session Variables (CRITICAL FIXES)
                    # We save 'shg_id' and 'shg_email' so 'find_members' works correctly
                    request.session['shg_id'] = shg_data.id
                    request.session['shg_email'] = shg_data.email

                    # 3. Set existing session variables (for Header/Dashboard)
                    request.session['log_id'] = shg_data.id
                    request.session['log_name'] = shg_data.shg_name
                    request.session['role'] = 'shg'

                    messages.success(request, "Login Successful!")
                    return redirect('shg_dashboard')

                except SHGRegistration.DoesNotExist:
                    messages.error(request, "Error: SHG data not found.")
                    return redirect('shg_login')
            else:
                messages.error(request, "Invalid OTP.")
                context['otp_sent'] = True
                context['mobile'] = mobile

    return render(request, 'shg_login.html', context)

# --- USER LOGIN (With Proper Session Logic) ---
def user_login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            user = GeneralUser.objects.get(email=email, password=password)

            # Set Session
            request.session['log_id'] = user.id
            request.session['log_name'] = user.full_name
            request.session['role'] = 'user'
            request.session['user_id'] = user.id  # Useful for DB lookups
            request.session['user_email'] = user.email

            messages.success(request, "Login Successful!")

            # REDIRECT TO MARKETPLACE
            return redirect('marketplace')

        except GeneralUser.DoesNotExist:
            messages.error(request, "Invalid Email or Password")

    return render(request, 'login_user.html')

# --- LOGOUT (Clears Session) ---
def shg_logout(request):
    try:
        # Explicitly clear session keys
        if 'log_id' in request.session:
            del request.session['log_id']
        if 'log_name' in request.session:
            del request.session['log_name']
        if 'role' in request.session:
            del request.session['role']

        request.session.flush()  # Wipe everything else
    except:
        pass
    messages.success(request, "Logged out successfully.")
    return redirect('home')


# ==========================================
# 3. SHG FEATURES (Dashboard & Products)
# ==========================================

def shg_dashboard(request):
    # Security Check based on Role
    if request.session.get('role') != 'shg':
        return redirect('shg_login')

    return render(request, 'shg_dashboard.html')


def add_product(request):
    # 1. SECURITY CHECK: Ensure SHG is logged in
    if 'shg_email' not in request.session:
        messages.error(request, "Please login to add products.")
        return redirect('shg_login')

    # 2. GET SHG PROFILE
    shg = None
    if 'shg_id' in request.session:
        shg = SHGRegistration.objects.filter(id=request.session['shg_id']).first()

    if not shg and 'shg_email' in request.session:
        shg = SHGRegistration.objects.filter(email=request.session['shg_email']).first()

    if not shg:
        messages.error(request, "SHG account not found. Please login again.")
        return redirect('shg_login')

    # 3. HANDLE FORM SUBMISSION
    if request.method == "POST":
        try:
            # A. Get form data (MATCHING HTML NAMES)
            name = request.POST.get('name')
            price = request.POST.get('price')
            description = request.POST.get('description')
            category = request.POST.get('category')
            stock = request.POST.get('stock_quantity')
            image = request.FILES.get('product_image')  # The Raw Image
            audio = request.FILES.get('audio_story')  # The Voice Recording

            # B. Save the Product (With Audio and Original Image)
            new_product = Product.objects.create(
                shg=shg,
                name=name,
                price=price,
                description=description,
                category=category,
                stock_quantity=stock,
                original_image=image,
                audio_story=audio,  # <--- Saving Audio Here
                status="Available"
            )

            # --- AI IMAGE PROCESSING START ---

            input_path = new_product.original_image.path
            filename = os.path.basename(input_path)
            processed_filename = f"enhanced_{filename}"

            output_dir = os.path.join(settings.MEDIA_ROOT, 'products', 'processed')
            output_path = os.path.join(output_dir, processed_filename)
            db_relative_path = f"products/processed/{processed_filename}"

            # Create output directory if not exists
            os.makedirs(output_dir, exist_ok=True)

            print(f"Starting AI Enhancement for: {name}...")
            success = process_image_for_product(input_path, output_path)

            if success:
                new_product.processed_image = db_relative_path
                new_product.save()
                messages.success(request, f"Product '{name}' added with Audio Story & AI Enhanced Image!")
            else:
                messages.warning(request, f"Product added with Audio, but AI image enhancement failed.")

            # --- AI IMAGE PROCESSING END ---

            return redirect('shg_dashboard')

        except Exception as e:
            print(f"Error adding product: {e}")
            messages.error(request, "Something went wrong while adding the product.")
            return redirect('add_product')

    return render(request, 'add_product.html')

def my_products(request):
    # Security Check
    if request.session.get('role') != 'shg':
        return redirect('shg_login')

    shg_id = request.session.get('log_id')

    # Fetch products belonging ONLY to this SHG
    # Assuming your Product model has a foreign key 'shg' linked to SHGRegistration
    shg_obj = SHGRegistration.objects.get(id=shg_id)
    products = Product.objects.filter(shg=shg_obj).order_by('-created_at')

    return render(request, 'shglistedproducts.html', {'products': products})

# ==========================================
# 4. AI UTILS (Voice Processing API)
# ==========================================
@csrf_exempt
def process_voice_input(request):
    if request.method == 'POST':
        if 'audio_data' not in request.FILES:
            return JsonResponse({'error': 'No audio file provided'}, status=400)

        audio_file = request.FILES['audio_data']

        # Save temp file
        file_path = default_storage.save(f"temp_voice/{audio_file.name}", ContentFile(audio_file.read()))
        full_path = os.path.join(default_storage.location, file_path)

        # Run AI Processing
        result = process_audio_voice(full_path)

        # Cleanup
        if os.path.exists(full_path):
            os.remove(full_path)

        return JsonResponse(result)

    return JsonResponse({'error': 'Invalid request'}, status=400)


# In views.py

def delete_product(request, id):
    # Security: Ensure only logged-in SHG can delete
    if request.session.get('role') != 'shg':
        return redirect('shg_login')

    product = get_object_or_404(Product, id=id)

    # Security: Ensure SHG owns this product before deleting
    current_shg_id = request.session.get('log_id')
    if product.shg.id != current_shg_id:
        messages.error(request, "You are not authorized to delete this product.")
        return redirect('shg_listed_prod')

    # Delete Image Files (Optional but good practice)
    if product.original_image:
        product.original_image.delete()
    if product.processed_image:
        product.processed_image.delete()

    product.delete()
    messages.success(request, "Product removed successfully.")
    return redirect('shg_listed_prod')


from django.core.paginator import Paginator  # Ensure this import is at the top


def marketplace(request):
    # Fetch all products ordered by newest first
    products = Product.objects.all().order_by('-id')

    # Search Logic (Optional)
    query = request.GET.get("query")
    if query:
        products = products.filter(name__icontains=query)

    # Pagination (Show 9 products per page)
    paginator = Paginator(products, 9)
    page_number = request.GET.get('page')
    page_data = paginator.get_page(page_number)

    return render(request, "marketplace.html", {"products": page_data})


def single_product(request, id):
    product = get_object_or_404(Product, id=id)
    return render(request, "single_product.html", {"data": product})


def insert_into_cart(request):
    # 1. Security Check
    if not request.session.get('log_id'):
        return redirect('user_login')

    if request.session.get('role') == 'shg':
        messages.error(request, "SHGs cannot buy products.")
        return redirect('marketplace')

    if request.method == "POST":
        userid = request.session["log_id"]
        pid = request.POST.get("pid")
        quantity = int(request.POST.get("Quantity"))

        # 2. STOCK CHECK LOGIC
        product = Product.objects.get(id=pid)

        if quantity > product.stock_quantity:
            messages.error(request, f"Out of Stock! Only {product.stock_quantity} left.")
            return redirect('single_product', id=pid)

        price = product.price
        totalamount = quantity * float(price)

        # 3. Add to DB
        existing_item = Cart.objects.filter(userid=userid, productid=pid).first()

        if existing_item:
            # Check Total Quantity Limit
            new_qty = existing_item.quantity + quantity
            if new_qty > product.stock_quantity:
                messages.error(request,
                               f"Limit Reached! You have {existing_item.quantity} in cart. Max available is {product.stock_quantity}.")
                return redirect('show_cart')

            existing_item.quantity += quantity
            existing_item.totalamount += totalamount
            existing_item.save()
            messages.success(request, "Cart Updated!")
        else:
            Cart.objects.create(
                userid=GeneralUser(id=userid),
                productid=product,
                quantity=quantity,
                totalamount=totalamount
            )
            messages.success(request, "Added to Cart!")

        # --- FIX: Redirect to Cart instead of Marketplace ---
        return redirect("show_cart")  # <--- CHANGED THIS LINE


def show_cart(request):
    if not request.session.get('log_id'):
        return redirect('user_login')

    userid = request.session["log_id"]
    cart_items = Cart.objects.filter(userid=userid)

    # Calculate Grand Total
    grand_total = sum(item.totalamount for item in cart_items)

    return render(request, 'cart.html', {'cart_items': cart_items, 'grand_total': grand_total})


def increase_cart(request, id):
    item = get_object_or_404(Cart, id=id)

    # Check Stock Limit
    if item.quantity < item.productid.stock_quantity:
        item.quantity += 1
        # FIX: Convert Decimal price to float before adding
        item.totalamount += float(item.productid.price)
        item.save()
    else:
        messages.warning(request, "Max stock limit reached!")

    return redirect('show_cart')


def decrease_cart(request, id):
    item = get_object_or_404(Cart, id=id)

    if item.quantity > 1:
        item.quantity -= 1
        # FIX: Convert Decimal price to float before subtracting
        item.totalamount -= float(item.productid.price)
        item.save()
    else:
        item.delete()

    return redirect('show_cart')


def delete_cart_item(request):
    if request.method == "POST":
        cart_id = request.POST.get("cart_id")
        item = get_object_or_404(Cart, id=cart_id)
        item.delete()
        messages.success(request, "Item removed.")
    return redirect('show_cart')


# ==========================================
# PAYMENT & ORDER LOGIC
# ==========================================
# In views.py

def place_order(request):
    # 1. Security Check
    if not request.session.get('log_id'):
        return redirect('user_login')

    if request.method == "POST":
        userid = request.session.get('log_id')
        user_obj = GeneralUser.objects.get(id=userid)

        # Get Form Data
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        payment_mode = request.POST.get('payment_mode')

        # Get Cart Items
        cart_items = Cart.objects.filter(userid=userid)
        if not cart_items:
            messages.error(request, "Your cart is empty.")
            return redirect('marketplace')

        # Calculate Total
        final_total = sum(item.totalamount for item in cart_items)

        # ----------------------------------------------------
        # SCENARIO 1: CASH ON DELIVERY (COD)
        # ----------------------------------------------------
        if payment_mode == "COD":
            # A. Generate Unique Transaction ID
            unique_txn_id = "TXN-COD-" + str(uuid.uuid4())[:8].upper()

            # B. Create the Order Record
            order = Order.objects.create(
                user=user_obj,
                total_amount=final_total,
                phone=phone,
                address=address,
                payment_mode="Cash on Delivery",
                transaction_id=unique_txn_id,
                status="Success"
            )

            # C. Transfer Cart Items -> Order Items & Deduct Stock
            for item in cart_items:
                # 1. Create Receipt Item (Permanent Record)
                OrderItem.objects.create(
                    order=order,
                    product=item.productid,
                    quantity=item.quantity,
                    price=item.productid.price
                )

                # 2. Deduct Stock from Inventory
                product = item.productid
                if product.stock_quantity >= item.quantity:
                    product.stock_quantity -= item.quantity

                    # Mark as 'Out of Stock' if quantity hits 0
                    if product.stock_quantity == 0:
                        product.status = "Out of Stock"

                    product.save()

            # D. Clear the Cart
            cart_items.delete()

            # E. Show Success Page
            return render(request, "order_success.html", {
                "order": order,
                "msg": "Order Placed Successfully via Cash on Delivery!"
            })

        # ----------------------------------------------------
        # SCENARIO 2: ONLINE PAYMENT (RAZORPAY)
        # ----------------------------------------------------
        else:
            client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_SECRET_KEY))
            order_amount = int(final_total * 100)  # Razorpay takes amount in Paise (e.g., 500.00 -> 50000)

            # A. Create Order on Razorpay Server
            razorpay_order = client.order.create({
                "amount": order_amount,
                "currency": "INR",
                "receipt": f"order_{userid}",
                "payment_capture": "1",
            })

            # B. Create Local Order (Status: Pending)
            # Note: We do NOT deduct stock yet. That happens in payment_success.
            order = Order.objects.create(
                user=user_obj,
                total_amount=final_total,
                phone=phone,
                address=address,
                payment_mode="Online",
                razorpay_order_id=razorpay_order['id'],
                status="Pending"
            )

            # C. Send Data to Payment Page
            context = {
                "razorpay_order_id": razorpay_order['id'],
                "amount": order_amount,
                "key": settings.RAZORPAY_KEY_ID,
                "currency": "INR",
                "db_order_id": order.id
            }
            return render(request, "payment.html", context)

    return redirect('show_cart')


def payment_success(request):
    # Retrieve Data sent from payment.html via URL parameters
    razorpay_payment_id = request.GET.get('pay_id')
    razorpay_order_id = request.GET.get('order_id')

    try:
        # 1. Find the Pending Order
        order = Order.objects.get(razorpay_order_id=razorpay_order_id)

        # 2. Update Order Status
        order.transaction_id = razorpay_payment_id
        order.status = "Success"
        order.save()

        # 3. Process Cart Items (Transfer & Deduct Stock)
        userid = request.session.get('log_id')
        cart_items = Cart.objects.filter(userid=userid)

        for item in cart_items:
            # Create Receipt Item
            OrderItem.objects.create(
                order=order,
                product=item.productid,
                quantity=item.quantity,
                price=item.productid.price
            )

            # Deduct Stock
            product = item.productid
            if product.stock_quantity >= item.quantity:
                product.stock_quantity -= item.quantity
                if product.stock_quantity == 0:
                    product.status = "Out of Stock"
                product.save()

        # 4. Clear Cart
        cart_items.delete()

        # 5. Show Success Page
        return render(request, "order_success.html", {
            "order": order,
            "msg": "Online Payment Successful!"
        })

    except Order.DoesNotExist:
        messages.error(request, "Order not found.")
        return redirect('marketplace')

# In views.py

def my_orders(request):
    # 1. Security Check (Only Users)
    if not request.session.get('log_id') or request.session.get('role') != 'user':
        return redirect('user_login')

    userid = request.session.get('log_id')
    user_obj = GeneralUser.objects.get(id=userid)

    # 2. Fetch Orders (Newest First)
    orders = Order.objects.filter(user=user_obj).order_by('-created_at')

    return render(request, 'my_orders.html', {'orders': orders})


# 1. Page to Select Product for Marketing
def marketing_list(request):
    if request.session.get('role') != 'shg':
        return redirect('shg_login')

    shg_id = request.session.get('log_id')
    shg_obj = SHGRegistration.objects.get(id=shg_id)

    # Get all products for this SHG
    products = Product.objects.filter(shg=shg_obj).order_by('-id')

    return render(request, 'marketing_tool.html', {'products': products})


# 2. API to Run AI (Called via AJAX)
@csrf_exempt
def generate_marketing_api(request):
    if request.method == "POST":
        product_id = request.POST.get('product_id')

        try:
            product = Product.objects.get(id=product_id)

            # --- LOGIC TO SELECT THE BEST IMAGE ---
            # 1. Try to get the Enhanced (Processed) Image Path
            if product.processed_image and os.path.exists(product.processed_image.path):
                img_path = product.processed_image.path

            # 2. If not found, use the Original Image Path
            elif product.original_image and os.path.exists(product.original_image.path):
                img_path = product.original_image.path

            # 3. Error if no image exists
            else:
                return JsonResponse({'success': False, 'error': 'Image file not found on server'})

            # --- PASS TO AI PIPELINE ---
            # We pass the absolute path + the description
            ai_result = generate_marketing_content(img_path, product.description)

            return JsonResponse({'success': True, 'content': ai_result})

        except Exception as e:
            print(f"Error: {e}")
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'error': 'Invalid request'}, status=400)


def shg_orders(request):
    # 1. Security Check
    if request.session.get('role') != 'shg':
        return redirect('shg_login')

    shg_id = request.session.get('log_id')

    # 2. Fetch Order Items for this SHG
    # We filter by 'product__shg__id' to get only this SHG's sales
    items = OrderItem.objects.filter(product__shg__id=shg_id).select_related('order', 'product',
                                                                             'order__user').order_by(
    '-order__created_at')

    return render(request, 'shg_orders.html', {'items': items})

def showtrain(request):
    return render(request, "training.html")


def shg_earnings(request):
    # 1. Security Check
    if request.session.get('role') != 'shg':
        return redirect('shg_login')

    shg_id = request.session.get('log_id')
    shg_obj = SHGRegistration.objects.get(id=shg_id)

    # 2. Calculate Total Lifetime Revenue (From Successful Orders)
    # We look at OrderItems linked to this SHG's products where Order status is Success
    sold_items = OrderItem.objects.filter(product__shg=shg_obj, order__status='Success')

    total_revenue = 0
    for item in sold_items:
        total_revenue += (item.price * item.quantity)

    # 3. Calculate Total Amount Already Withdrawn
    withdrawals = WithdrawalRequest.objects.filter(shg=shg_obj)
    total_withdrawn = withdrawals.aggregate(Sum('amount'))['amount__sum'] or 0

    # 4. Calculate Available Balance
    available_balance = float(total_revenue) - float(total_withdrawn)

    # 5. Handle Withdrawal Form Submission
    if request.method == "POST":
        withdraw_amount = float(request.POST.get('amount'))
        bank_name = request.POST.get('bank_name')
        account_no = request.POST.get('account_number')
        ifsc = request.POST.get('ifsc')
        holder = request.POST.get('holder_name')

        # VALIDATION: Check if they have enough money
        if withdraw_amount > available_balance:
            messages.error(request, f"Insufficient funds! You only have ₹{available_balance}")
        elif withdraw_amount <= 0:
            messages.error(request, "Please enter a valid amount.")
        else:
            # Create Withdrawal Request
            WithdrawalRequest.objects.create(
                shg=shg_obj,
                amount=withdraw_amount,
                bank_name=bank_name,
                account_number=account_no,
                ifsc_code=ifsc,
                holder_name=holder
            )
            messages.success(request, "Withdrawal Request Submitted! Amount will be credited to your bank in 2-3 days.")
            return redirect('shg_earnings')

    # 6. Render Page
    context = {
        'total_revenue': total_revenue,
        'total_withdrawn': total_withdrawn,
        'available_balance': available_balance,
        'sold_items': sold_items.order_by('-id')[:5],  # Show last 5 sales
        'withdrawals': withdrawals.order_by('-id')  # Show history
    }
    return render(request, 'shg_earnings.html', context)


DEFAULT_SCHEMES = [
    {
        "scheme_name": "PMFME Scheme",
        "ministry": "Ministry of Food Processing",
        "gov_level": "Central",
        "description": "Provides financial, technical and business support for micro food processing enterprises. Subsidy up to 35%."
    },
    {
        "scheme_name": "NRLM (Day-NRLM)",
        "ministry": "Ministry of Rural Development",
        "gov_level": "Central",
        "description": "Mobilizes rural poor women into SHGs and provides revolving funds and community investment funds."
    },
    {
        "scheme_name": "Mudra Loan (Shishu)",
        "ministry": "Ministry of Finance",
        "gov_level": "Central",
        "description": "Loans up to ₹50,000 for new small businesses with no collateral required."
    }
]



def sahay_chat_page(request):
    """Renders the Chatbot UI with default schemes."""
    return render(request, 'sahay_chatbot.html', {'default_schemes': DEFAULT_SCHEMES})


@csrf_exempt
def sahay_chat_api(request):
    if request.method == "POST":
        user_query = request.POST.get('message', '').strip()
        # 1. Get the language code sent from Frontend (default to English)
        lang_code = request.POST.get('language', 'en')

        # Map codes to full language names for the AI prompt
        lang_map = {
            'hi': 'Hindi',
            'gu': 'Gujarati',
            'bn': 'Bengali',
            'mr': 'Marathi',
            'ta': 'Tamil',
            'te': 'Telugu',
            'en': 'English'
        }
        target_language = lang_map.get(lang_code, 'English')

        if not user_query:
            return JsonResponse({'status': 'fail', 'message': "Please ask a question."})

        try:
            # Use the faster model
            model = genai.GenerativeModel("gemini-2.5-flash")

            # 2. Updated Prompt for Formatting & Language
            system_instruction = f"""
                You are 'Sahay', a government scheme expert for Indian women.

                USER QUERY: "{user_query}"
                TARGET LANGUAGE: {target_language}

                INSTRUCTIONS:
                1. Answer ONLY in {target_language}.
                2. Format the answer using HTML tags for readability:
                   - Use <b> for headings.
                   - Use <ul> and <li> for lists/points.
                   - Use <br> for spacing between paragraphs.
                3. Do NOT use Markdown (like ** or ##). Use HTML only.
                4. Keep the answer helpful, encouraging, and accurate regarding Indian laws/schemes.
            """

            response = model.generate_content(system_instruction)
            ai_text = response.text

            return JsonResponse({
                'status': 'success',
                'data': [{
                    'type': 'AI_RESPONSE',
                    'content': ai_text
                }]
            })

        except Exception as e:
            print(f"Gemini Error: {e}")
            return JsonResponse({
                'status': 'fail',
                'message': "Server overloaded. Please try again."
            })

    return JsonResponse({'error': 'Invalid request'}, status=400)


def shg_collaboration(request):
    # 1. Security Check

    # 2. Get current logged-in SHG's mobile number
    current_mobile = request.session.get('login_mobile')

    # 3. Fetch all SHGs EXCEPT the current one
    if current_mobile:
        other_shgs = SHGRegistration.objects.exclude(phone_number=current_mobile).order_by('-created_at')
    else:
        other_shgs = SHGRegistration.objects.all().order_by('-created_at')

    context = {
        'shgs': other_shgs
    }
    return render(request, 'shg_collaboration.html', context)

def submit_showcase(request):
    # 1. SAFETY CHECK: Ensure session exists first
    if 'user_id' not in request.session and 'user_email' not in request.session:
        messages.warning(request, "Please login to showcase your craft.")
        return redirect('user_login')

    # 2. GET THE USER
    try:
        if 'user_id' in request.session:
            user = GeneralUser.objects.get(id=request.session['user_id'])
        else:
            user = GeneralUser.objects.get(email=request.session['user_email'])
    except GeneralUser.DoesNotExist:
        # Session data is stale/wrong, clear it and force login
        request.session.flush()
        return redirect('user_login')

    # 3. CHECK IF ALREADY SUBMITTED (Prevent duplicates)
    if ArtisanProduct.objects.filter(user=user).exists():
        messages.info(request, "You have already showcased a product.")
        return redirect('user_requests_status')

    # 4. HANDLE FORM
    if request.method == "POST":
        product_name = request.POST.get('product_name')
        category = request.POST.get('category')
        location = request.POST.get('location')
        description = request.POST.get('description')
        image = request.FILES.get('product_image')

        ArtisanProduct.objects.create(
            user=user,
            product_name=product_name,
            category=category,
            location=location,
            description=description,
            product_image=image
        )
        messages.success(request, "Product Listed! Wait for SHGs to contact you.")
        return redirect('user_requests_status')

    return render(request, 'showcase_form.html')

def find_members(request):
    # 1. Check Session (Prevent Loop)
    if 'shg_email' not in request.session and 'shg_id' not in request.session:
        messages.error(request, "Please login as an SHG first.")
        return redirect('shg_login')

    # 2. Get the SHG Object
    try:
        if 'shg_id' in request.session:
            current_shg = SHGRegistration.objects.get(id=request.session['shg_id'])
        else:
            current_shg = SHGRegistration.objects.get(email=request.session['shg_email'])
    except SHGRegistration.DoesNotExist:
        # Session is stale, force logout
        request.session.flush()
        return redirect('shg_login')

    # 3. Get Artisans & Filter
    artisans = ArtisanProduct.objects.all().order_by('-created_at')
    category_filter = request.GET.get('category')

    if category_filter:
        artisans = artisans.filter(category=category_filter)

    # 4. Check Connection Status
    for art in artisans:
        req = ConnectionRequest.objects.filter(shg_profile=current_shg, artisan=art).first()
        if req:
            art.request_status = req.status
        else:
            art.request_status = None

    return render(request, 'shg_member_search.html', {
        'artisans': artisans,
        'selected_category': category_filter
    })


def send_connect_request(request, artisan_id):
    if request.method == "POST":

        # 1. GET THE CURRENT SHG (Robust Logic)
        current_shg = None

        # Priority A: Check by Unique ID (Best Practice)
        if 'shg_id' in request.session:
            current_shg = SHGRegistration.objects.filter(id=request.session['shg_id']).first()

        # Priority B: Check by Email (Fallback)
        if not current_shg and 'shg_email' in request.session:
            # We use .filter().first() instead of .get()
            # This prevents the "MultipleObjectsReturned" crash by just taking the first matching SHG
            current_shg = SHGRegistration.objects.filter(email=request.session['shg_email']).first()

        # If still no SHG found, force login
        if not current_shg:
            messages.error(request, "Session expired. Please login again.")
            return redirect('shg_login')

        # 2. GET THE ARTISAN
        artisan = get_object_or_404(ArtisanProduct, id=artisan_id)

        # 3. CREATE REQUEST (Prevent Duplicates)
        # get_or_create checks if a request exists; if not, it makes one.
        obj, created = ConnectionRequest.objects.get_or_create(
            shg_profile=current_shg,
            artisan=artisan,
            defaults={'status': 'pending'}
        )

        if created:
            messages.success(request, "Request sent successfully!")
        else:
            messages.info(request, "You have already sent a request to this artisan.")

    return redirect('find_members')

# --- UPDATED STATUS VIEW ---
def user_requests_status(request):
    if 'user_id' not in request.session and 'user_email' not in request.session:
        return redirect('user_login')

    # Get User
    if 'user_id' in request.session:
        user = GeneralUser.objects.get(id=request.session['user_id'])
    else:
        user = GeneralUser.objects.get(email=request.session['user_email'])

    try:
        my_product = ArtisanProduct.objects.get(user=user)
        incoming_requests = ConnectionRequest.objects.filter(artisan=my_product).order_by('-created_at')
    except ArtisanProduct.DoesNotExist:
        my_product = None
        incoming_requests = []

    return render(request, 'user_requests.html', {
        'incoming_requests': incoming_requests,
        'my_product': my_product
    })



def accept_request(request, req_id):
    # 1. AUTH CHECK: Ensure user is logged in via Session
    if 'user_id' not in request.session and 'user_email' not in request.session:
        messages.error(request, "Please login to accept requests.")
        return redirect('user_login')

    # 2. GET THE LOGGED-IN GENERAL USER
    try:
        if 'user_id' in request.session:
            current_user = GeneralUser.objects.get(id=request.session['user_id'])
        else:
            current_user = GeneralUser.objects.get(email=request.session['user_email'])
    except GeneralUser.DoesNotExist:
        return redirect('user_login')

    # 3. FETCH THE REQUEST SAFELY
    # We verify that this request belongs to an artisan profile owned by THIS user
    # This prevents users from accepting other people's requests via URL hacking
    req = get_object_or_404(
        ConnectionRequest,
        id=req_id,
        artisan__user=current_user # <--- This fixes the error (uses custom user, not request.user)
    )

    # 4. UPDATE STATUS
    req.status = 'accepted'
    req.save()

    messages.success(request, "Request Accepted! The SHG can now contact you.")
    return redirect('user_requests_status')