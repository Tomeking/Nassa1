"""
Scheduler for Daily Reminders, Weather Alerts, and Auto-Reposts
Uses APScheduler for background jobs
"""

import asyncio
from datetime import datetime, time
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from weather_service import WeatherService
from database import get_session, AutoRepost, Product, User
import json

scheduler = BackgroundScheduler()
weather_service = WeatherService()

class BotScheduler:
    """Manages scheduled jobs for bot (reminders, weather, reposts)"""
    
    def __init__(self, send_message_callback):
        """send_message_callback: async function to send WhatsApp messages"""
        self.send_message = send_message_callback
    
    def start(self):
        """Start all scheduled jobs"""
        # Morning greeting (6 AM)
        scheduler.add_job(
            self.send_morning_greeting,
            CronTrigger(hour=6, minute=0),
            id='morning_greeting',
            name='Send morning greeting with weather'
        )
        
        # Midday reminder (12 PM)
        scheduler.add_job(
            self.send_midday_reminder,
            CronTrigger(hour=12, minute=0),
            id='midday_reminder',
            name='Send midday business tip'
        )
        
        # Evening update (6 PM)
        scheduler.add_job(
            self.send_evening_update,
            CronTrigger(hour=18, minute=0),
            id='evening_update',
            name='Send evening recap'
        )
        
        # Weekly Hall of Fame (Friday 7 PM)
        scheduler.add_job(
            self.send_hall_of_fame,
            CronTrigger(day_of_week=4, hour=19, minute=0),  # Friday
            id='weekly_hall_of_fame',
            name='Send Hall of Fame celebration'
        )
        
        # Weekly Auto-Reposts (Monday 8 AM)
        scheduler.add_job(
            self.execute_auto_reposts,
            CronTrigger(day_of_week=0, hour=8, minute=0),  # Monday
            id='weekly_reposts',
            name='Execute auto-reposts'
        )
        
        # Check for emergencies/scams every 10 mins
        scheduler.add_job(
            self.check_security_alerts,
            CronTrigger(minute='*/10'),
            id='security_check',
            name='Check security alerts'
        )
        
        scheduler.start()
        print("✅ Scheduler started with all jobs")
    
    async def send_morning_greeting(self):
        """
        6 AM: Send morning greeting with weather & business tip
        """
        try:
            weather = weather_service.get_weather(city_name="Harare")
            
            session = get_session()
            user_count = session.query(User).filter_by(is_active=True).count()
            product_count = session.query(Product).filter(
                Product.posted_at >= datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
            ).count()
            session.close()
            
            stats = {
                'new_sellers': user_count,
                'products_posted': product_count
            }
            
            message = weather_service.generate_morning_greeting(weather, stats)
            await self.send_message(message)
            print(f"✅ Morning greeting sent at {datetime.now()}")
        except Exception as e:
            print(f"❌ Error sending morning greeting: {e}")
    
    async def send_midday_reminder(self):
        """
        12 PM: Midday reminder with cheap products alert
        """
        try:
            session = get_session()
            cheap_products = session.query(Product).filter(
                Product.price < 100,
                Product.posted_at >= datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
            ).limit(5).all()
            session.close()
            
            if cheap_products:
                message = "💰 **MIDDAY DEALS ALERT!**\n\n"
                message += "Check out these CHEAP products posted TODAY:\n\n"
                for idx, product in enumerate(cheap_products, 1):
                    message += f"{idx}. 📦 {product.title}\n   Price: ${product.price}\n   Contact: {product.contact_phone}\n\n"
                message += "🚀 Use @ads to post your own deals!"
            else:
                message = "🌤️ **MIDDAY CHECK-IN**\nBusiness is booming! Keep posting great deals! 💪"
            
            await self.send_message(message)
            print(f"✅ Midday reminder sent at {datetime.now()}")
        except Exception as e:
            print(f"❌ Error sending midday reminder: {e}")
    
    async def send_evening_update(self):
        """
        6 PM: Evening recap with tomorrow's forecast
        """
        try:
            weather = weather_service.get_weather(city_name="Harare")
            
            session = get_session()
            today_products = session.query(Product).filter(
                Product.posted_at >= datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
            ).count()
            
            top_seller = session.query(User).filter(
                User.is_active == True
            ).order_by(User.sales_count.desc()).first()
            session.close()
            
            daily_stats = {
                'products_posted': today_products,
                'top_seller': top_seller.name if top_seller else 'You!',
                'scams_reported': 0
            }
            
            message = weather_service.generate_evening_update(weather, daily_stats)
            await self.send_message(message)
            print(f"✅ Evening update sent at {datetime.now()}")
        except Exception as e:
            print(f"❌ Error sending evening update: {e}")
    
    async def send_hall_of_fame(self):
        """
        Friday 7 PM: Celebrate top sellers of the week
        """
        try:
            session = get_session()
            top_sellers = session.query(User).filter(
                User.is_active == True,
                User.sales_count > 0
            ).order_by(User.sales_count.desc(), User.rating.desc()).limit(5).all()
            session.close()
            
            if top_sellers:
                message = "🏆 **HALL OF FAME - TOP SELLERS THIS WEEK!**\n\n"
                for idx, seller in enumerate(top_sellers, 1):
                    message += f"{idx}. ⭐ @{seller.phone_number}\n"
                    message += f"   Sales: {seller.sales_count} | Rating: {seller.rating}/5\n\n"
                message += "\n🎁 **FREE FEATURED PROMOTION** for next week!\n"
                message += "Keep up the great work! 💪\n\n"
                message += "Are you next? Use @ads to list products!"
            else:
                message = "🏆 **HALL OF FAME**\nBe the first to make sales! Post your products with @ads"
            
            await self.send_message(message)
            print(f"✅ Hall of Fame sent at {datetime.now()}")
        except Exception as e:
            print(f"❌ Error sending Hall of Fame: {e}")
    
    async def execute_auto_reposts(self):
        """
        Monday 8 AM: Execute weekly auto-reposts for opted-in sellers
        """
        try:
            session = get_session()
            reposts = session.query(AutoRepost).filter(
                AutoRepost.enabled == True,
                AutoRepost.next_repost_date <= datetime.utcnow()
            ).all()
            
            count = 0
            for repost in reposts:
                product = session.query(Product).filter_by(id=repost.product_id).first()
                if product:
                    # Generate repost message
                    message = f"""📤 **AI REPOST FROM AD.CONNECT MARKETPLACE**

📦 {product.title}
💰 Price: ${product.price}
📝 {product.description}

📍 Location: {product.location or 'Various'}
📞 Contact: {product.contact_phone}

🔗 More products in AD.CONNECT - Growing marketplace for African businesses!"""
                    
                    # Here you would send to target groups
                    await self.send_message(message)
                    
                    # Update repost record
                    repost.times_reposted += 1
                    repost.next_repost_date = datetime.utcnow() + timedelta(days=7)
                    count += 1
            
            session.commit()
            session.close()
            print(f"✅ {count} auto-reposts executed at {datetime.now()}")
        except Exception as e:
            print(f"❌ Error executing auto-reposts: {e}")
    
    async def check_security_alerts(self):
        """
        Every 10 mins: Check for security alerts and send to admins
        """
        try:
            # Check for users with 3+ scam reports
            session = get_session()
            from database import ScamReport
            
            reported_users = session.query(
                ScamReport.reported_user_phone,
                func.count(ScamReport.id).label('count')
            ).group_by(ScamReport.reported_user_phone).having(
                func.count(ScamReport.id) >= 3
            ).all()
            
            for user_phone, count in reported_users:
                message = f"""🚨 **SECURITY ALERT**

⚠️ User {user_phone} has {count} scam reports.
Recommended action: Flag user or require verification.

Check security reports in admin group."""
                # Send to security group (would need group ID)
            
            session.close()
        except Exception as e:
            print(f"❌ Error checking security alerts: {e}")

# Helper function to integrate with main.py
def setup_scheduler(send_message_callback):
    """Initialize scheduler with async send callback"""
    bot_scheduler = BotScheduler(send_message_callback)
    bot_scheduler.start()
    return bot_scheduler
