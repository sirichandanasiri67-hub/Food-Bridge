import os
from twilio.rest import Client

# మీ Twilio వివరాలు (ఆటోమేటిక్‌గా యాడ్ చేశాను బాస్!)
ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")

def trigger_outbound_call():
    client = Client(ACCOUNT_SID, AUTH_TOKEN)
    print("🚀 Twilio నుండి మీ మొబైల్‌కి కాల్ కనెక్ట్ అవుతోంది, వెయిట్ చేయండి...")

    try:
        call = client.calls.create(
            # మనం ఇందాక Twilio లో సేవ్ చేసిన ngrok వాయిస్ URL
            url='https://seventeen-overhead-handcraft.ngrok-free.dev/twilio/voice/',
            
            # ⚠️ ఇక్కడ మీ 10 అంకెల ఇండియా మొబైల్ నంబర్ ఇవ్వండి (Eg: '+919876543210')
            to='+917569726142',  
            
            # మీకు వచ్చిన కొత్త Twilio నంబర్
            from_='+12525164860'
        )
        
        print(f"✅ కాల్ సక్సెస్‌ఫుల్ గా స్టార్ట్ అయింది! Call SID: {call.sid}")
        print("📲 ఇప్పుడు మీ ఫోన్ రింగ్ అవుతుంది, లిఫ్ట్ చేసి చెక్ చేయండి!")

    except Exception as e:
        print(f"❌ కాల్ పంపడంలో ఎర్రర్ వచ్చింది: {e}")

if __name__ == "__main__":
    trigger_outbound_call()