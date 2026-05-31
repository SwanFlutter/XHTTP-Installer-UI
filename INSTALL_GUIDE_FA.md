# راهنمای نصب XHTTP Installer UI

این راهنما مراحل کامل نصب XHTTP Installer UI را به صورت گام‌به‌گام توضیح می‌دهد.

## پیش‌نیازها

### سیستم عامل
- Ubuntu 20.04 یا بالاتر
- Debian 10 یا بالاتر
- دسترسی root یا sudo

### پورت‌های مورد نیاز
- **443** - برای HTTPS (Xray)
- **80** - برای HTTP (اختیاری)
- **8080** - برای User Management UI
- **10085** - برای Xray API (داخلی)

### دامنه و DNS
- یک دامنه معتبر (مثلاً `example.com`)
- رکورد A که به IP سرور شما اشاره کند
- زمان‌بندی DNS باید کامل شده باشد (معمولاً 5-10 دقیقه)

---

## مرحله 1: آماده‌سازی سرور

### 1.1 به‌روزرسانی سیستم
```bash
apt update && apt upgrade -y
```

### 1.2 نصب ابزارهای پایه
```bash
apt install -y curl wget git python3 python3-pip jq bc
```

### 1.3 تنظیم timezone (اختیاری)
```bash
timedatectl set-timezone Asia/Tehran
```

---

## مرحله 2: دریافت اسکریپت نصب

### 2.1 کلون کردن مخزن
```bash
cd /root
git clone https://github.com/SwanFlutter/XHTTP-Installer-UI.git
cd XHTTP-Installer-UI
```

### 2.2 اجرای اسکریپت نصب
```bash
bash install.sh
```

**نکته:** اسکریپت به صورت خودکار از شما درخواست اطلاعات می‌کند.

---

## مرحله 3: پیکربندی نصب

اسکریپت `Deploy-Ubuntu.sh` به صورت خودکار اجرا می‌شود و از شما اطلاعات زیر را می‌خواهد:

### 3.1 انتخاب پلتفرم Relay
```
Choose relay platform:
  1) Vercel
  2) Netlify
```
- **Vercel**: پیشنهاد می‌شود (پایدارتر)
- **Netlify**: گزینه جایگزین

### 3.2 وارد کردن دامنه
```
Enter your domain (e.g., example.com): 
```
- دامنه معتبر وارد کنید
- مثال: `vpn.example.com`

### 3.3 وارد کردن ایمیل
```
Email for Let's Encrypt notifications (must be real): 
```
- ایمیل واقعی برای گواهی SSL
- مثال: `your@email.com`

### 3.4 پیکربندی مسیرها (پیش‌فرض را قبول کنید)
```
RELAY_PATH [/xhttp-relay]: 
PUBLIC_PATH [/api]: 
```
- پیش‌فرض‌ها مناسب هستند
- فقط Enter بزنید

---

## مرحله 4: فرآیند نصب خودکار

اسکریپت به صورت خودکار مراحل زیر را انجام می‌دهد:

### Phase 1: بررسی سیستم
- بررسی دسترسی root
- بررسی پورت‌های آزاد
- بررسی نصب بودن ابزارها

### Phase 2: نصب Xray
- دانلود و نصب Xray-core
- پیکربندی سرویس systemd

### Phase 3: دریافت SSL
- نصب Certbot
- دریافت گواهی SSL رایگان از Let's Encrypt
- تمدید خودکار SSL

### Phase 4: پیکربندی Xray
- ایجاد UUID اصلی (admin)
- ایجاد 4 کاربر پیش‌فرض با محدودیت حجم:
  - `user_10gb` - 10 GB
  - `user_50gb` - 50 GB
  - `user_100gb` - 100 GB
  - `user_unlimited` - بدون محدودیت
- پیکربندی VLESS + XHTTP + TLS
- فعال‌سازی ردیابی مصرف

### Phase 5: تست اتصال
- تست E2E اتصال
- بررسی پینگ و کیفیت

### Phase 6: نمایش خلاصه
- نمایش لینک کانفیگ اصلی
- نمایش اطلاعات نصب
- نمایش آدرس User Management UI

### Phase 7: نصب پنل مدیریت
- نصب پنل CLI (`xhttp`)
- نصب User Management UI (پورت 8080)
- نصب Stats Tracker (cron job هر 5 دقیقه)

---

## مرحله 5: پس از نصب

### 5.1 اطلاعات نمایش داده شده
پس از اتمام نصب، اطلاعات زیر نمایش داده می‌شود:

```
╔══════════════════════════════════════════════════════════╗
║             INSTALLATION COMPLETE  ✔                   ║
╚══════════════════════════════════════════════════════════╝

Platform         : vercel
Relay URL        : https://your-vercel-app.vercel.app
Inbound UUID     : xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
Domain           : vpn.example.com
RELAY_PATH       : /xhttp-relay
PUBLIC_PATH      : /api

Client Config (copy into your v2ray/xray client):
vless://uuid@host:443?...

Management Panel
Type xhttp anytime to open the panel

User Management UI
Web interface available at: http://YOUR_SERVER_IP:8080
```

### 5.2 کپی لینک کانفیگ
لینک VLESS نمایش داده شده را کپی کنید و در کلاینت خود وارد کنید:
- v2rayN
- v2rayNG
- Xray-core
- یا هر کلاینت VLESS

---

## مرحله 6: استفاده از پنل مدیریت

### 6.1 پنل CLI (دستور `xhttp`)
```bash
xhttp
```

منوی اصلی:
```
── Menu ──
  1) Show client config
  2) Show detailed status
  3) User Management UI (web interface)
  4) Restart xray
  5) View logs
  6) Renew SSL certificate
  7) Update / Re-deploy (keeps existing SSL)
  8) Uninstall
  0) Exit
```

### 6.2 User Management UI (وب)
به آدرس زیر بروید:
```
http://YOUR_SERVER_IP:8080
```

امکانات:
- نمایش تمام کاربران
- نمایش مصرف حجم هر کاربر
- کپی لینک کانفیگ هر کاربر
- نمایش QR Code

### 6.3 اضافه کردن کاربر جدید
از پنل CLI:
```bash
xhttp
# گزینه 3 را انتخاب کنید
# سپس گزینه 1 (Add user with custom data limit)
```

اطلاعات مورد نیاز:
- نام کاربر (مثلاً `user_ali`)
- محدودیت حجم به GB (0 برای نامحدود)

---

## مرحله 7: ردیابی مصرف

### 7.1 Stats Tracker
یک cron job به صورت خودکار نصب می‌شود که هر 5 دقیقه مصرف را از Xray API می‌خواند و در فایل‌های JSON کاربران ذخیره می‌کند.

### 7.2 مشاهده مصرف
- از طریق Web UI (پورت 8080)
- از طریق پنل CLI (گزینه 3 > گزینه 2)

---

## فایل‌های مهم

### فایل‌های پیکربندی
```
/usr/local/etc/xray/config.json          - پیکربندی Xray
/etc/xhttp-installer/info.env            - اطلاعات نصب
/etc/xhttp-users/*.json                  - اطلاعات کاربران
```

### سرویس‌ها
```
systemctl status xray                    - سرویس Xray
systemctl status xhttp-ui                 - User Management UI
```

### اسکریپت‌ها
```
/usr/local/bin/xhttp                      - پنل CLI
/usr/local/bin/xhttp-ui.py               - Web UI
/usr/local/bin/xhttp-stats.py            - Stats Tracker
```

---

## عیب‌یابی

### مشکل: SSL دریافت نشد
```bash
# بررسی پورت 80
netstat -tlnp | grep :80

# بررسی DNS
dig +short your-domain.com

# تلاش مجدد
xhttp
# گزینه 6 (Renew SSL)
```

### مشکل: Xray استارت نمی‌شود
```bash
# بررسی لاگ
journalctl -u xray -n 50

# بررسی config
xray -test -config /usr/local/etc/xray/config.json

# ریستارت
systemctl restart xray
```

### مشکل: Web UI قابل دسترسی نیست
```bash
# بررسی سرویس
systemctl status xhttp-ui

# شروع مجدد
systemctl restart xhttp-ui

# بررسی پورت
netstat -tlnp | grep :8080
```

### مشکل: مصرف ردیابی نمی‌شود
```bash
# بررسی cron
crontab -l

# اجرای دستی
python3 /usr/local/bin/xhttp-stats.py

# بررسی Xray API
curl http://127.0.0.1:10085
```

---

## حذف نصب

```bash
xhttp
# گزینه 8 (Uninstall)
```

یا دستی:
```bash
systemctl stop xray
systemctl disable xray
systemctl stop xhttp-ui
systemctl disable xhttp-ui
rm -rf /usr/local/etc/xray
rm -rf /etc/xhttp-installer
rm -rf /etc/xhttp-users
rm /usr/local/bin/xhttp
rm /usr/local/bin/xhttp-ui.py
rm /usr/local/bin/xhttp-stats.py
rm /etc/systemd/system/xhttp-ui.service
systemctl daemon-reload
```

---

## امنیت

### 1. فایروال
```bash
ufw allow 22/tcp    # SSH
ufw allow 443/tcp   # HTTPS
ufw allow 80/tcp    # HTTP (برای SSL)
ufw allow 8080/tcp  # User Management UI (اختیاری)
ufw enable
```

### 2. محدود کردن دسترسی به Web UI
برای محدود کردن دسترسی به پورت 8080 فقط به IP خودتان:
```bash
iptables -A INPUT -p tcp --dport 8080 -s YOUR_IP -j ACCEPT
iptables -A INPUT -p tcp --dport 8080 -j DROP
```

### 3. تغییر پورت Web UI
ویرایش فایل `/usr/local/bin/xhttp-ui.py`:
```python
server = ThreadedHTTPServer(('0.0.0.0', 8080), UserManagementHandler)
# تغییر 8080 به پورت دلخواه
```

---

## پشتیبانی

برای گزارش مشکلات:
- GitHub Issues: https://github.com/SwanFlutter/XHTTP-Installer-UI/issues

---

## نکات مهم

1. **دامنه باید معتبر باشد** - Let's Encrypt فقط دامنه‌های واقعی را قبول می‌کند
2. **پورت 80 باید باز باشد** - برای دریافت SSL
3. **DNS باید کامل شده باشد** - قبل از شروع نصب صبر کنید
4. **زمان سرور باید صحیح باشد** - برای SSL
5. **مصرف ردیابی می‌شود** - هر 5 دقیقه به‌روزرسانی می‌شود
6. **کاربران پیش‌فرض ایجاد می‌شوند** - 4 کاربر با محدودیت‌های مختلف

---

## ساختار کاربران

### کاربران پیش‌فرض
| نام | محدودیت | توضیح |
|-----|---------|-------|
| admin | نامحدود | کاربر اصلی |
| user_10gb | 10 GB | کاربر با محدودیت کم |
| user_50gb | 50 GB | کاربر با محدودیت متوسط |
| user_100gb | 100 GB | کاربر با محدودیت زیاد |
| user_unlimited | نامحدود | کاربر بدون محدودیت |

### اضافه کردن کاربر جدید
```bash
xhttp
# گزینه 3
# گزینه 1
# وارد کردن نام و محدودیت
```

---

## لینک‌های مفید

- [Xray-core Documentation](https://xtls.github.io/)
- [VLESS Protocol](https://xtls.github.io/config/transports/vless.html)
- [Let's Encrypt](https://letsencrypt.org/)
