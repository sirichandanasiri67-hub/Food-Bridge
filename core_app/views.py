from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.utils import translation
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from .models import UserProfile, FoodRequest

# 1. INITIAL LANGUAGE ROUTER
def language_select_view(request):
    if request.method == 'POST':
        lang = request.POST.get('selected_lang')
        request.session['user_language'] = lang
        translation.activate(lang)
        return redirect('/choose-role/')
    return render(request, 'language_select.html')

# 2. ROLE INTERACTION ROUTER
def choose_role_view(request):
    current_lang = request.session.get('user_language', 'en')
    translation.activate(current_lang)
    
    vocab = {
        'en': {
            'title': 'Identify Your Role',
            'agent': 'Delivery Person',
            'receiver': 'Food Receiver / Individual',
            'ngo': 'NGO (Non-Profit)',
            'have_account': 'Already have an account? Login here',
            'create_account': 'New User? Create Account Here'
        },
        'te': {
            'title': 'మీ పాత్రను ఎంచుకోండి (Role)',
            'agent': 'డెలివరీ పర్సన్ (Delivery Person)',
            'receiver': 'ఫుడ్ రిసీవర్ (Food Receiver)',
            'ngo': 'NGO సంస్థ',
            'have_account': 'ఇప్పటికే అకౌంట్ ఉందా? ఇక్కడ లాగిన్ అవ్వండి',
            'create_account': 'కొత్త యూజరా? ఇక్కడ అకౌంట్ క్రియేట్ చేయండి'
        }
    }
    return render(request, 'choose_role.html', {'lang': vocab[current_lang]})

# 3. ACCOUNT CREATION SIGNUP MODULE
def signup_view(request, role):
    current_lang = request.session.get('user_language', 'en')
    translation.activate(current_lang)
    
    error = None
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        phone = request.POST.get('phone')
        
        if User.objects.filter(username=u).exists():
            error = "Username already exists!" if current_lang == 'en' else "ఈ యూజర్ నేమ్ ఇప్పటికే ఉంది!"
        else:
            user = User.objects.create_user(username=u, password=p)
            UserProfile.objects.create(user=user, user_type=role, phone_number=phone)
            return redirect(f'/login/{role}/')
            
    return render(request, 'signup.html', {'role': role, 'error': error, 'lang_code': current_lang})

# 4. ROUTE SENSITIVE LOGIN PIPELINE
def login_view(request, role):
    current_lang = request.session.get('user_language', 'en')
    translation.activate(current_lang)
    
    error = None
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(username=u, password=p)
        
        if user is not None:
            try:
                profile = UserProfile.objects.get(user=user)
                if profile.user_type == role:
                    login(request, user)
                    return redirect(f'/dashboard/{role}/')
                else:
                    error = "Role mismatch!" if current_lang == 'en' else "మీరు ఎంచుకున్న రోల్ తప్పు!"
            except UserProfile.DoesNotExist:
                if user.is_superuser:
                    login(request, user)
                    return redirect('/admin/')
                error = "Profile missing!"
        else:
            error = "Wrong credentials!" if current_lang == 'en' else "వివరాలు తప్పుగా ఉన్నాయి!"
            
    return render(request, 'login.html', {'role': role, 'error': error, 'lang_code': current_lang})

# 5. DYNAMIC FOOD RECEIVER DASHBOARD (WITH LIVE HISTORY)
def receiver_dashboard(request):
    current_lang = request.session.get('user_language', 'en')
    translation.activate(current_lang)
    success_msg = error_msg = None
    
    vocab = {
        'en': { 
            'title': 'Receiver Dashboard', 
            'sub': 'Request fresh food or track your requests', 
            'btn_gps': 'Get Current GPS Location', 
            'btn_submit': 'Submit Request', 
            'success': 'Request submitted successfully!',
            'history_title': 'Your Food Request History',
            'th_id': 'Request ID',
            'th_status': 'Current Status',
            'empty_history': 'You haven\'t made any requests yet.'
        },
        'te': { 
            'title': 'ఫుడ్ రిసీవర్ డ్యాష్‌బోర్డ్', 
            'sub': 'ఆహారం కోసం అభ్యర్థించండి లేదా మీ రిక్వెస్ట్‌లను ట్రాక్ చేయండి', 
            'btn_gps': 'ప్రస్తుత GPS స్థానాన్ని పొందండి', 
            'btn_submit': 'రిక్వెస్ట్ పంపండి', 
            'success': 'రిక్వెస్ట్ విజయవంతంగా సబ్మిట్ అయింది!',
            'history_title': 'మీ పాత రిక్వెస్ట్‌ల వివరాలు',
            'th_id': 'రిక్వెస్ట్ ID',
            'th_status': 'ప్రస్తుత స్థితి (Status)',
            'empty_history': 'మీరు ఇంకా ఎటువంటి రిక్వెస్ట్‌లు పెట్టలేదు.'
        }
    }
    lang_data = vocab.get(current_lang, vocab['en'])

    if request.method == 'POST':
        lat = request.POST.get('lat')
        lng = request.POST.get('lng')
        if lat and lng:
            FoodRequest.objects.create(receiver=request.user, location_lat=lat, location_lng=lng, status='fresh')
            success_msg = lang_data['success']

    my_requests = FoodRequest.objects.filter(receiver=request.user).order_by('-id')

    return render(request, 'receiver_dashboard.html', {
        'lang': lang_data, 'success': success_msg, 'error': error_msg, 'my_requests': my_requests
    })

# 6. DELIVERY AGENT DASHBOARD (WITH LIVE MAP SYSTEM)
def agent_dashboard(request):
    current_lang = request.session.get('user_language', 'en')
    
    if request.method == 'POST':
        req_id = request.POST.get('req_id')
        if req_id:
            req_obj = FoodRequest.objects.get(id=req_id)
            req_obj.status = 'delivered'
            req_obj.save()
            
    requests = FoodRequest.objects.filter(status='fresh')
    
    vocab = {
        'en': { 
            'title': 'Delivery Agent Panel', 
            'desc': 'Click on any location row to view it on the Live Map:', 
            'btn': 'Mark Delivered', 
            'empty': 'No active food requests found near you.' 
        },
        'te': { 
            'title': 'డెలివరీ ఏజెంట్ ప్యానెల్', 
            'desc': 'లైవ్ మ్యాప్‌లో లొకేషన్ చూడటానికి ఏదైనా ఆర్డర్ రో పై క్లిక్ చేయండి:', 
            'btn': 'డెలివరీ అయింది', 
            'empty': 'ప్రస్తుతానికి ఎటువంటి ఆర్డర్స్ లేవు.' 
        }
    }
    return render(request, 'agent_dashboard.html', {'requests': requests, 'lang': vocab.get(current_lang, vocab['en'])})

# 7. NGO DASHBOARD
def ngo_dashboard(request):
    current_lang = request.session.get('user_language', 'en')
    requests = FoodRequest.objects.all().order_by('-id')
    vocab = {
        'en': { 'title': 'NGO Inventory Console', 'sub': 'Monitor food surplus lists and active delivery tracking' },
        'te': { 'title': 'NGO ఇన్వెంటరీ కన్సోల్', 'sub': 'మొత్తం ఫుడ్ రిక్వెస్ట్ ల డేటా మరియు డెలివరీ ట్రాకింగ్' }
    }
    return render(request, 'ngo_dashboard.html', {'requests': requests, 'lang': vocab.get(current_lang, vocab['en'])})

# 8. KEYPAD MOBILES IVR PHONE CALL HANDLER API ENGINE
@csrf_exempt
def ivr_call_handler(request):
    """
    Handles incoming calls from Keypad Mobiles (Twilio IVR Integration).
    Automatically grabs Caller ID and links cell-tower location tracking matrix.
    """
    phone_number = request.POST.get('From', 'Unknown_Keypad')
    digits_pressed = request.POST.get('Digits', '1') # Fallback to default selection
    
    # Static cell-tower hub simulation point (Palakollu Center Coordinates)
    cell_tower_lat = "16.5255"
    cell_tower_lng = "81.7241"

    # Auto generate a system user log profile for this keypad phone number hardware
    user, created = User.objects.get_or_create(username=f"keypad_{phone_number}")
    if created:
        user.set_password('keypad_secure_pwd123')
        user.save()
        UserProfile.objects.get_or_create(user=user, user_type='receiver', phone_number=phone_number)

    # Order processing logic node based on keypad dial signals
    if digits_pressed in ['1', '2']:
        FoodRequest.objects.create(
            receiver=user,
            location_lat=cell_tower_lat,
            location_lng=cell_tower_lng,
            status='fresh'
        )

    # Generate Response Speech Config structure
    if digits_pressed == '1': # Telugu Channel Speech
        twiml = """<?xml version="1.0" encoding="UTF-8"?>
        <Response>
            <Say voice="alice" language="te-IN">మీ ఆహార అభ్యర్థన విజయవంతంగా నమోదైంది. డెలివరీ ఏజెంట్ త్వరలోనే మీ మొబైల్ టవర్ లొకేషన్‌కి వస్తారు. ధన్యవాదాలు.</Say>
            <Hangup/>
        </Response>"""
    else: # English Channel Speech
        twiml = """<?xml version="1.0" encoding="UTF-8"?>
        <Response>
            <Say voice="alice" language="en-US">Your food request has been successfully registered via your mobile location. A delivery agent will reach you shortly. Thank you.</Say>
            <Hangup/>
        </Response>"""

    return HttpResponse(twiml, content_type='text/xml')