# AD.CONNECT NETWORK WhatsApp Bot

**Tagline:** "When Businesses Connect, Communities Prosper."

A complete WhatsApp AI bot for managing a digital marketplace, preventing scams, auto-reposting ads, celebrating top sellers, and providing business advice.

---

## Quick Start

### 1. Clone & Setup
```bash
git clone https://github.com/Tomeking/Nassa1.git
cd Nassa1
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Credentials
```bash
cp .env.example .env
# Edit .env with your API keys
```

### 4. Run Bot
```bash
python main.py
```

---

## Features

| Feature | Command | What It Does |
|---------|---------|-------------|
| **Post Ad** | `@ads` | Submit product with auto-generated caption |
| **Report Scam** | `@security` | Report fraudulent transactions |
| **Emergency** | `@being robbed` / `@im stranded` | Escalate emergencies to security team |
| **Auto-Repost** | `@auto post my product` | Weekly posting to 3 marketplace groups |
| **Business Tips** | `#question: How to price my product?` | Gemini-powered business advice |
| **Link Safety** | (auto-detect) | Warn about suspicious URLs |
| **Hall of Fame** | (weekly) | Celebrate top sellers, offer free promotion |
| **Anniversary** | (auto-detect) | Tag 1-year members with free promotion |

---

## Database Schema

### Users
- Phone number, name, role (user/seller/mod/admin)
- Join date, sales count, rating
- Last activity, created date

### Products
- Title, price, category, description
- Image hash (duplicate detection)
- Location, contact phone, auto-repost flag

### Scam Reports
- Reporter, reported phone, amount lost
- Product name, description, status
- Incident date

### Security Alerts
- Alert type (emergency, suspicious link, scam, duplicate)
- User phone, message content, action taken
- Timestamp

### Auto-Reposts
- Product ID, target groups
- Frequency (daily/weekly/monthly)
- Times reposted, enabled flag

---

## Configuration

Edit `config.py` to adjust:
- `MESSAGE_SPIKE_THRESHOLD` — N messages in 10 mins to trigger humorous comment
- `PRICE_VARIANCE_THRESHOLD` — % difference to flag duplicate products
- `AUTO_REPOST_MAX_GROUPS` — Max groups per auto-repost
- `BLOCKLISTED_DOMAINS` — Add suspicious domains
- Feature flags (security, reposts, anniversaries, etc.)

---

## How Users Access It

1. **Add bot to WhatsApp group** (via phone number in .env)
2. **Type commands** like `@ads`, `#question: ...`, `@security`
3. **Bot responds** with forms, advice, alerts, or Gemini chat
4. **Data stored** in SQLite database for tracking & automation

---

## Deployment

### Local (Development)
```bash
python main.py
```

### VPS / Always-On
```bash
# Install systemd service
sudo cp ad-connect.service /etc/systemd/system/
sudo systemctl start ad-connect
sudo systemctl enable ad-connect  # Auto-restart on reboot
```

### Docker
```bash
docker build -t ad-connect-bot .
docker run -d --env-file .env ad-connect-bot
```

---

## Architecture

```
main.py
  ├─ WhatabotRealtimeClient (WebSocket connection)
  │  └─ route_command() → handlers
  │
handlers.py
  ├─ handle_ads_submission()
  ├─ handle_security_report()
  ├─ handle_emergency()
  ├─ handle_auto_repost_enable()
  ├─ handle_question()
  └─ Detection functions (unsafe_link, anniversary, etc.)
  
database.py
  ├─ User
  ├─ Product
  ├─ ScamReport
  ├─ SecurityAlert
  ├─ AutoRepost
  └─ GroupMessage

config.py
  └─ API keys, thresholds, feature flags
```

---

## Future Enhancements

- [ ] Scheduled jobs (daily reminders, weekly Hall of Fame)
- [ ] Image hash comparison for duplicate detection
- [ ] Multi-group forwarding & cross-network promotion
- [ ] Seller rating system (upvote/downvote)
- [ ] Analytics dashboard
- [ ] Payment integration
- [ ] SMS gateway fallback

---

## Support

For issues or questions:
1. Check `.env` configuration
2. Verify Gemini API key is valid
3. Ensure Whatabot account is active
4. Check database file permissions

---

**Built for AD.CONNECT NETWORK: Africa's Digital Business Marketplace** 🌍
