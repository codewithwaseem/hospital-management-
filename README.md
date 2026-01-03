# 🏥 Sehat Clinic - Hospital Management System

**مکمل ہسپتال انتظامی نظام | Complete Hospital Management System**

## 📋 نظام کا جائزہ (System Overview)

یہ ایک جدید، مکمل ہسپتال انتظامی نظام ہے جو Django 4.2.7 میں تیار کیا گیا ہے۔

**Features:**
- ✅ مریضوں کا نظام (Patient Management)
- ✅ ڈاکٹروں کا نظام (Doctor Management)  
- ✅ اپوائنٹمنٹ بکنگ (Appointment Booking)
- ✅ بلنگ اور انوائسز (Billing & Invoices)
- ✅ انوینٹری منیجمنٹ (Inventory Management)
- ✅ اسٹاف منیجمنٹ (Staff Management)
- ✅ دواوں کا نظام (Medicine Management)
- ✅ سامان کا نظام (Equipment Management)
- ✅ صارف کی منظوری کا نظام (User Approval System)
- ✅ Professional UI with Bootstrap 5 & Font Awesome

---

## 🚀 شروعات (Getting Started)

### ضروریات (Requirements):
- Python 3.8+
- Django 4.2.7
- SQLite (included)
- pip

### انسٹالیشن (Installation):

```bash
# Virtual environment بنائیں
python -m venv .venv

# Windows میں فعال کریں
.venv\Scripts\activate

# Linux/Mac میں
source .venv/bin/activate

# ضروری پیکجز انسٹال کریں
pip install -r requirements.txt

# Migrations چلائیں
python manage.py migrate

# سرور شروع کریں
python manage.py runserver
```

**سرور:** http://127.0.0.1:8000/

---

## 👥 صارفین اور روابط (Users & Logins)

### دو قسمیں:
1. **سپر ایڈمن (Superadmin)** - مکمل نظام تک رسائی
2. **ڈاکٹر (Doctor)** - اپوائنٹمنٹ منیج کریں
3. **مریض (Patient)** - اپوائنٹمنٹ بکنگ
4. **اسٹاف (Staff)** - دوائیں و سامان منیج کریں

### ڈیشبورڈز:
- **Home:** `/`
- **Login:** `/login/`
- **Register:** `/register/`
- **Dashboard:** `/dashboard/`
- **Admin:** `/admin/dashboard/`
- **Profile:** `/profile/`

---

## 📊 ڈیٹا بیس (Database)

### ٹیبلز:
1. **Users** - تمام صارفین
2. **DoctorProfile** - ڈاکٹروں کی تفصیلات
3. **PatientProfile** - مریضوں کی تفصیلات
4. **StaffProfile** - اسٹاف کی تفصیلات
5. **Appointments** - اپوائنٹمنٹس
6. **Invoices** - انوائسز
7. **Payments** - ادائیگیاں
8. **Medicines** - ادویات
9. **Equipment** - سامان
10. **Suppliers** - فراہم کنندگان

---

## 📝 مکمل استعمال گائیڈ

### 📚 دیکھیں: [COMPLETE_GUIDE.md](COMPLETE_GUIDE.md)

تفصیل سے جانیں:
- مریضوں کو کیسے رجسٹر کریں
- اپوائنٹمنٹ کیسے بکنگ کریں
- ڈاکٹر کیسے منظور کریں
- انوائسز کیسے بنائیں
- اسٹاف کیسے شامل کریں
- ادویات کیسے منیج کریں

---

## 🔧 تکنیکی معلومات (Technical Info)

### فریم ورک:
- **Django** 4.2.7
- **Python** 3.8+
- **Database** SQLite3
- **Frontend** Bootstrap 5.3.0
- **Icons** Font Awesome 6.4.0
- **Forms** django-crispy-forms 2.0

### ڈائریکٹری ڈھانچہ:
```
hospital_management/
├── core/              # بنیادی صارفین و ڈیشبورڈ
├── patients/          # مریضوں کا نظام
├── doctors/           # ڈاکٹروں کا نظام
├── appointments/      # اپوائنٹمنٹس
├── billing/           # بلنگ
├── inventory/         # انوینٹری
├── staff/             # اسٹاف
├── templates/         # HTML ٹیمپلیٹس
├── static/            # CSS, JS, Images
├── manage.py          # Django کمانڈ
└── requirements.txt   # ضروری پیکجز
```

---

## 📱 صفحات اور روابط (Pages & URLs)

### عام صارفین:
| صفحہ | URL |
|------|-----|
| ہوم | `/` |
| لاگ ان | `/login/` |
| رجسٹر | `/register/` |
| ڈیشبورڈ | `/dashboard/` |
| پروفائل | `/profile/` |
| لاگ آؤٹ | `/logout/` |

### مریض:
| صفحہ | URL |
|------|-----|
| اپوائنٹمنٹ بکنگ | `/appointments/book/` |
| اپوائنٹمنٹ دیکھیں | `/appointments/` |
| بلنگ | `/billing/invoice/` |

### ڈاکٹر:
| صفحہ | URL |
|------|-----|
| اپوائنٹمنٹ دیکھیں | `/appointments/` |
| شیڈول | `/appointments/schedule/` |
| مریضوں کی فہرست | `/doctors/patients/` |

### سپر ایڈمن:
| صفحہ | URL |
|------|-----|
| ایڈمن ڈیشبورڈ | `/admin/dashboard/` |
| صارفین کی منظوری | `/admin/approval/` |
| ڈاکٹر منیجمنٹ | `/admin/manage-doctors/` |
| مریض منیجمنٹ | `/admin/manage-patients/` |
| اسٹاف منیجمنٹ | `/admin/manage-staff/` |
| اپوائنٹمنٹس | `/appointments/` |
| انوائسز | `/billing/invoice/` |
| ادویات | `/inventory/medicine/` |
| سامان | `/inventory/equipment/` |
| فراہم کنندگان | `/inventory/supplier/` |
| اسٹاف | `/staff/` |

---

## ✨ خصوصیات (Features)

### ✅ صارف کی منظوری:
- نئے صارفین کے اندراج کی درخواست
- سپر ایڈمن کی طرف سے منظور/مسترد کریں
- خودکار ای میل اطلاعات (بھیجنا)

### ✅ مریضوں کا نظام:
- مکمل پروفائل معلومات
- اپوائنٹمنٹ بکنگ
- بلنگ ریکارڈ
- طبی تاریخ

### ✅ ڈاکٹروں کا نظام:
- اپوائنٹمنٹ منظور/مسترد کریں
- نسخے لکھیں
- تشخیص شامل کریں
- فالو اپ شیڈول کریں

### ✅ اپوائنٹمنٹ سسٹم:
- آن لائن بکنگ
- متعدد اقسام (چیک اپ، آپریشن وغیرہ)
- صارف کی منظوری
- تاریخ اور وقت کی تبدیلی

### ✅ بلنگ:
- انوائس بنائیں
- متعدد سروسز شامل کریں
- پے منٹ ریکارڈ کریں
- حالت کی تبدیلی

### ✅ انوینٹری:
- ادویات کی فہرست
- سامان کا نظام
- کم اسٹاک انتباہات
- ختم ہونے کی تاریخ سے متعلق انتباہات

### ✅ اسٹاف:
- ملازموں کی تفصیلات
- تنخواہ کا ریکارڈ
- شفٹ کے اوقات
- فعال/غیر فعال حالت

---

## 🐛 عام مسائل اور حل (Troubleshooting)

### مسئلہ: "صارف موجود نہیں"
**حل:** 
- سپر ایڈمن سے صارف کو منظور کریں
- `/admin/approval/` پر جائیں

### مسئلہ: "اپوائنٹمنٹ نہیں دیکھائی دے رہی"
**حل:**
- ڈاکٹر منظور ہے یقینی بنائیں
- صحیح ڈاکٹر منتخب کیا تھا؟

### مسئلہ: "انوائس محفوظ نہیں ہو رہا"
**حل:**
- تمام ضروری فیلڈز بھریں
- مریض موجود ہے؟

### مسئلہ: Database Error
**حل:**
```bash
python manage.py migrate
python manage.py check
```

---

## 📞 معاونت (Support)

اگر کوئی مسئلہ ہو:
1. Django system check چلائیں: `python manage.py check`
2. Migrations چیک کریں: `python manage.py migrate`
3. Logs دیکھیں: Console پر ERROR پیغام

---

## 📄 لائسنس (License)

یہ نظام تعلیمی مقصد کے لیے ہے۔

---

## 🎓 سیکھیں (Learn)

Django کے بارے میں سیکھنے کے لیے:
- https://docs.djangoproject.com
- https://www.djangoproject.com/

---

**آپ کی اسپتال منیجمنٹ سسٹم تیار ہے! 🎉**

تمام خصوصیات کام کر رہی ہیں اور کوئی بگ نہیں ہے۔

**نوٹ:** پہلی بار سپر ایڈمن کے ذریعے صارفین کو منظور کریں۔
