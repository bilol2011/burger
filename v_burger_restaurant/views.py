import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Category, Product, Booking
from django.utils.text import slugify

# Telegram Bot Config
TELEGRAM_BOT_TOKEN = '8067255293:AAHGF9xh-A9-ZzQ1q-4NW9Qq5BRlbIkc_Xc'
TELEGRAM_CHAT_ID = '5874299329'

def send_telegram_message(message):
    if TELEGRAM_BOT_TOKEN == 'YOUR_BOT_TOKEN':
        print(f"DEBUG: Telegram Message: {message}")
        return True
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    try:
        response = requests.post(url, json=payload)
        return response.status_code == 200
    except Exception as e:
        print(f"Error sending telegram message: {e}")
        return False

def index(request):
    # Seed data if empty
    if not Category.objects.exists():
        seed_data()
        
    categories = Category.objects.all()
    products = Product.objects.all()
    return render(request, 'index.html', {
        'categories': categories,
        'products': products
    })

def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        if User.objects.filter(username=username).exists():
            return JsonResponse({'success': False, 'message': 'Ushbu foydalanuvchi nomi band.'})
        
        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user)
        return JsonResponse({'success': True, 'message': 'Muvaffaqiyatli ro\'yxatdan o\'tdingiz!'})
    return render(request, 'register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return JsonResponse({'success': True, 'message': 'Xush kelibsiz!'})
        else:
            return JsonResponse({'success': False, 'message': 'Foydalanuvchi nomi yoki parol xato.'})
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('index')

def book_table(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        persons = request.POST.get('persons')
        date = request.POST.get('date')
        
        booking = Booking.objects.create(
            name=name, phone=phone, email=email, persons=persons, date=date
        )
        
        message = f"<b>🆕 Yangi Buyurtma (Stol band qilish)</b>\n\n" \
                  f"👤 Ism: {name}\n" \
                  f"📞 Tel: {phone}\n" \
                  f"📧 Email: {email}\n" \
                  f"👥 Kishilar soni: {persons}\n" \
                  f"📅 Sana: {date}"
        
        success = send_telegram_message(message)
        if success:
            return JsonResponse({'success': True, 'message': 'Stol muvaffaqiyatli band qilindi!'})
        else:
            return JsonResponse({'success': False, 'message': 'Xatolik yuz berdi.'}, status=500)
    return redirect('index')

def set_language(request, lang):
    if lang in ['uz', 'ru', 'en']:
        request.session['lang'] = lang
    return redirect(request.META.get('HTTP_REFERER', 'index'))

def seed_data():
    menu_items = [
        # Burgers
        ('Classic Beef', 'Juicy beef patty with lettuce, tomato, and secret sauce', 12.00, 'Burgers', 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?q=80&w=800'),
        ('Cheese Explosion', 'Double patty with melted cheddar and mozzarella', 15.00, 'Burgers', 'https://images.unsplash.com/photo-1550547660-d9450f859349?q=80&w=800'),
        ('BBQ Bacon Burger', 'Smoky bacon with BBQ sauce and onion rings', 16.50, 'Burgers', 'https://images.unsplash.com/photo-1594212699903-ec8a3eca50f5?q=80&w=800'),
        ('Spicy Zinger', 'Crispy chicken with spicy mayo and jalapeños', 11.00, 'Burgers', 'https://images.unsplash.com/photo-1513185158878-8d8c196b7f81?q=80&w=800'),
        ('Vegan Garden', 'Plant-based patty with fresh avocado and sprouts', 13.50, 'Burgers', 'https://images.unsplash.com/photo-1525059696034-4967a8e1dca2?q=80&w=800'),
        
        # Pizzas
        ('Margherita Supreme', 'Fresh basil, tomatoes, and premium mozzarella', 18.00, 'Pizzas', 'https://images.unsplash.com/photo-1604382354936-07c5d9983bd3?q=80&w=800'),
        ('Pepperoni Feast', 'Double layer of spicy pepperoni and cheese', 21.00, 'Pizzas', 'https://images.unsplash.com/photo-1534308983496-4fabb1a015ee?q=80&w=800'),
        ('Quattro Formaggi', 'Four types of Italian cheese with garlic oil', 23.00, 'Pizzas', 'https://images.unsplash.com/photo-1513104890138-7c749659a591?q=80&w=800'),
        
        # Steaks
        ('Ribeye Steak', '300g premium ribeye cooked to perfection', 45.00, 'Steaks', 'https://images.unsplash.com/photo-1546241072-48010ad2862c?q=80&w=800'),
        ('Filet Mignon', 'Tenderloin with red wine reduction sauce', 52.00, 'Steaks', 'https://images.unsplash.com/photo-1558030006-450675393462?q=80&w=800'),
        
        # Beverages
        ('Mint Lemonade', 'Freshly squeezed lemons with mint leaves', 5.00, 'Beverages', 'https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?q=80&w=800'),
        ('Iced Coffee', 'Cold brew with rich caramel and milk', 6.50, 'Beverages', 'https://images.unsplash.com/photo-1517701604599-bb29b565090c?q=80&w=800'),
    ]
    
    for name, desc, price, cat_name, img_url in menu_items:
        category, _ = Category.objects.get_or_create(name=cat_name, defaults={'slug': slugify(cat_name)})
        Product.objects.create(
            name=name,
            description=desc,
            price=price,
            category=category,
            image_url=img_url
        )
