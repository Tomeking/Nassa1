"""
AD.CONNECT NETWORK Bot Configuration
"""

import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', 'YOUR_GEMINI_API_KEY')
WHATABOT_API_KEY = os.getenv('WHATABOT_API_KEY', 'YOUR_WHATABOT_API_KEY')
PHONE_NUMBER = os.getenv('PHONE_NUMBER', 'YOUR_PHONE_NUMBER')

# Database
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///ad_connect.db')

# Bot Settings
BOT_NAME = "AD.CONNECT NETWORK AI"
BOT_TAGLINE = "When Businesses Connect, Communities Prosper."

# Group Configuration
ADMIN_GROUP_ID = os.getenv('ADMIN_GROUP_ID', '')
SECURITY_GROUP_ID = os.getenv('SECURITY_GROUP_ID', '')
MARKETPLACE_GROUPS = os.getenv('MARKETPLACE_GROUPS', '').split(',')

# Thresholds
MESSAGE_SPIKE_THRESHOLD = 15  # N messages in 10 mins
PRICE_VARIANCE_THRESHOLD = 20  # % difference
AUTO_REPOST_MAX_GROUPS = 3

# Feature Flags
ENABLE_AUTO_REPOST = True
ENABLE_SECURITY_ALERTS = True
ENABLE_DUPLICATE_DETECTION = True
ENABLE_LINK_SCANNING = True
ENABLE_ANNIVERSARY_CELEBRATIONS = True
ENABLE_SCHEDULED_REMINDERS = True

# Security
BLOCKLISTED_DOMAINS = [
    'bit.ly',
    'tinyurl.com',
    'short.link',
]

EMERGENCY_COMMANDS = ['@being robbed', '@im stranded']
COMMAND_PREFIX = '@'
HASHTAG_PREFIX = '#'
SLASH_PREFIX = '/'
