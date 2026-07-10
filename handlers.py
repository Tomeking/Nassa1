"""
Command and Trigger Handlers for AD.CONNECT Bot
Manages: Ads, Security, Emergency, Auto-repost, Business Questions
"""

import google.generativeai as genai
from database import get_session, User, Product, ScamReport, SecurityAlert, AutoRepost
from config import GEMINI_API_KEY, BOT_NAME, BOT_TAGLINE, BLOCKLISTED_DOMAINS, PRICE_VARIANCE_THRESHOLD
from datetime import datetime, timedelta
import re

genai.configure(api_key=GEMINI_API_KEY)

def get_gemini_model():
    """Initialize Gemini model with AD.CONNECT system prompt"""
    generation_config = {
        "temperature": 0.9,
        "top_p": 0.95,
        "top_k": 64,
        "max_output_tokens": 150,
        "response_mime_type": "text/plain",
    }
    
    safety_settings = [
        {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    ]
    
    system_prompt = f"""{BOT_TAGLINE}
You are {BOT_NAME}, official AI assistant for Africa's leading digital business marketplace.
Role: Help businesses grow, prevent scams, promote products, celebrate sellers.
Tone: Friendly, professional, brief (2-3 sentences max). Use emojis sparingly.
Priorities: Security first, then growth, then community."""
    
    model = genai.GenerativeModel(
        model_name="gemini-1.5-flash",
        generation_config=generation_config,
        safety_settings=safety_settings,
        system_instruction=system_prompt
    )
    return model

# ==================== COMMAND HANDLERS ====================

async def handle_ads_submission(user_phone: str, product_name: str, price: float, description: str, category: str, location: str = ""):
    """Handle @ads command - Submit product advertisement"""
    session = get_session()
    
    try:
        user = session.query(User).filter_by(phone_number=user_phone).first()
        if not user:
            user = User(phone_number=user_phone, name=user_phone, role='seller')
            session.add(user)
            session.commit()
        
        product = Product(
            user_id=user.id,
            title=product_name,
            price=price,
            description=description,
            category=category,
            contact_phone=user_phone,
            location=location
        )
        session.add(product)
        session.commit()
        
        model = get_gemini_model()
        response = model.generate_content(
            f"Create a short, catchy WhatsApp caption for this product: {product_name}, Price: ${price}, Description: {description}"
        )
        
        return f"✅ Product posted!\n\n{response.text}\n\nTip: Use @auto post my product to reach more buyers!"
    except Exception as e:
        return f"❌ Error posting product: {str(e)}"
    finally:
        session.close()

async def handle_security_report(user_phone: str, amount: float, product_name: str, seller_phone: str, group_name: str, description: str):
    """Handle @security command - Report scam"""
    session = get_session()
    
    try:
        reporter = session.query(User).filter_by(phone_number=user_phone).first()
        
        report = ScamReport(
            reporter_id=reporter.id if reporter else None,
            reported_user_phone=seller_phone,
            amount_lost=amount,
            product_name=product_name,
            group_name=group_name,
            description=description,
            incident_date=datetime.utcnow()
        )
        session.add(report)
        
        alert = SecurityAlert(
            alert_type='scam',
            user_phone=user_phone,
            message_content=f"Scam report: {product_name} from {seller_phone}, Loss: ${amount}",
            action_taken='report_created'
        )
        session.add(alert)
        session.commit()
        
        return f"""🚨 Scam Report Received

Your report has been logged (Report ID: {report.id}).
Our security team will investigate.
If this seller has 3+ reports, they'll be flagged.

Stay safe! 🛡️"""
    except Exception as e:
        return f"❌ Error filing report: {str(e)}"
    finally:
        session.close()

async def handle_emergency(user_phone: str, emergency_type: str, location: str, description: str):
    """Handle @being robbed / @im stranded - Emergency response"""
    session = get_session()
    
    try:
        alert = SecurityAlert(
            alert_type='emergency',
            user_phone=user_phone,
            message_content=f"Emergency: {emergency_type}. Location: {location}. Details: {description}",
            action_taken='emergency_alert_sent'
        )
        session.add(alert)
        session.commit()
        
        emergency_numbers = {
            "Police": "999",
            "Ambulance": "994",
            "Fire": "993"
        }
        
        numbers_text = "\n".join([f"{service}: {number}" for service, number in emergency_numbers.items()])
        
        return f"""🚨 EMERGENCY ALERT

Your emergency escalated to security team.
Location: {location}

📞 EMERGENCY NUMBERS:
{numbers_text}

Help incoming. Stay safe."""
    except Exception as e:
        return f"❌ Error processing emergency: {str(e)}"
    finally:
        session.close()

async def handle_auto_repost_enable(user_phone: str, product_id: int = 1):
    """Handle @auto post my product - Enable weekly auto-reposting"""
    session = get_session()
    
    try:
        product = session.query(Product).filter_by(id=product_id).first()
        
        if not product:
            return "❌ Product not found."
        
        repost = AutoRepost(
            product_id=product_id,
            target_groups="marketplace_group_1, marketplace_group_2, marketplace_group_3",
            repost_frequency='weekly',
            next_repost_date=datetime.utcnow() + timedelta(days=7),
            enabled=True
        )
        session.add(repost)
        session.commit()
        
        return f"""✅ Auto-Repost Enabled!

Product \"{product.title}\" will repost to 3 groups weekly.
👥 Reach 100+ new buyers/week
💰 FREE for members

Next: {repost.next_repost_date.strftime('%A, %b %d')}"""
    except Exception as e:
        return f"❌ Error: {str(e)}"
    finally:
        session.close()

async def handle_question(user_phone: str, question: str):
    """Handle #question - Business advice from Gemini"""
    model = get_gemini_model()
    
    try:
        response = model.generate_content(f"Answer this business question briefly (2-3 sentences): {question}")
        return f"💡 {response.text}"
    except Exception:
        return "💡 Try asking about pricing, marketing, or customer service!"

# ==================== DETECTION FUNCTIONS ====================

def detect_unsafe_link(message_text: str):
    """Check if message contains suspicious/blocklisted URL"""
    urls = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', message_text)
    
    for url in urls:
        for domain in BLOCKLISTED_DOMAINS:
            if domain in url:
                return True, url
    return False, None

def check_anniversary(user: User):
    """Check if user celebrating 1-year anniversary"""
    if not user.join_date:
        return False
    anniversary = user.join_date + timedelta(days=365)
    return anniversary.date() == datetime.utcnow().date()

def is_top_seller(user: User):
    """Check if user qualifies as top seller"""
    return user.sales_count > 50 and user.rating >= 4.5

async def generate_hall_of_fame(top_users: list):
    """Generate weekly Hall of Fame celebration"""
    if not top_users:
        return "🏆 AD.CONNECT Hall of Fame: No new top performers this week!"
    
    user_tags = ", ".join([f"@{user.phone_number}" for user in top_users])
    model = get_gemini_model()
    
    try:
        response = model.generate_content(
            f"Create 50-word Hall of Fame post celebrating these sellers: {user_tags}. Include: celebration, stats, free promo offer. Use emojis."
        )
        return f"🏆 HALL OF FAME\n\n{response.text}"
    except:
        return f"🏆 Hall of Fame: {user_tags}\n\nFree featured promotion next week! 🎁"
