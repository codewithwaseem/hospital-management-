# 🏥 Sehat Clinic - مکمل استعمال گائیڈ (Complete Usage Guide)

## فہرست (Table of Contents)
1. [صارف کی اقسام](#user-types)
2. [مریضوں کا نظام](#patient-system)
3. [ڈاکٹروں کا نظام](#doctor-system)
4. [اسٹاف منیجمنٹ](#staff-management)
5. [اپوائنٹمنٹ سسٹم](#appointment-system)
6. [بلنگ اور انوائسز](#billing-invoices)
7. [انوینٹری منیجمنٹ](#inventory-management)
8. [سپر ایڈمن ڈیشبورڈ](#superadmin-dashboard)

---

## 👥 صارف کی اقسام (User Types)

### 1. **سپر ایڈمن (Superadmin)**
   - تمام صارفین کو منظور/مسترد کریں
   - ڈاکٹر، مریض، اسٹاف کو منیج کریں
   - مکمل نظام تک رسائی

### 2. **ڈاکٹر (Doctor)**
   - اپنے اپوائنٹمنٹ دیکھیں
   - مریضوں کو منظور کریں
   - نسخے لکھیں

### 3. **مریض (Patient)**
   - اپوائنٹمنٹ بکنگ
   - بلنگ اور انوائس دیکھیں

### 4. **اسٹاف (Staff)**
   - ادویات اور سامان منیج کریں
   - حاضری ریکارڈ

---

## 🔐 لاگ ان اور رجسٹریشن (Login & Registration)

### صارف کو رجسٹر کریں:
1. **Home page** پر جائیں
2. **"Register"** button دبائیں
3. معلومات بھریں:
   - پہلا نام
   - آخری نام
   - ای میل
   - فون نمبر
   - پاس ورڈ
   - صارف کی قسم منتخب کریں (ڈاکٹر/مریض/اسٹاف)
4. **"Create Account"** دبائیں
5. سپر ایڈمن سے منظوری کے انتظار کریں

### سپر ایڈمن منظور کریں:
1. سپر ایڈمن **لاگ ان** کریں
2. **Admin Dashboard** → **User Approvals** 
3. نئے صارف کو دیکھیں
4. **Approve** یا **Reject** دبائیں

---

## 👨‍⚕️ مریضوں کا نظام (Patient System)

### مریض کا پروفائل (Profile):
```
URL: /profile/
مریض → Dashboard → "Update Profile"
```

**مطلوبہ معلومات:**
- تاریخ پیدائش
- صنف (مرد/خاتون/دیگر)
- بلڈ گروپ
- ایمرجنسی رابطہ
- نام
- فون نمبر
- رشتہ

---

## 📅 اپوائنٹمنٹ سسٹم (Appointment System)

### مریض اپوائنٹمنٹ بکنگ:
```
URL: /appointments/book/
راستہ: Patient Dashboard → "Book Now"
```

**مراحل:**
1. ڈاکٹر منتخب کریں
2. تاریخ اور وقت منتخب کریں
3. اپوائنٹمنٹ کی قسم منتخب کریں:
   - عام چیک اپ (General Checkup)
   - فالو اپ (Follow-up)
   - ایمرجنسی (Emergency)
   - مشاورت (Consultation)
   - سرجری (Surgery)
4. علامات یا وجہ بتائیں
5. **"Book Appointment"** دبائیں
   - **حالت: PENDING** (ڈاکٹر کے منظوری کا انتظار)

### اپوائنٹمنٹ دیکھیں:
```
URL: /appointments/
راستہ: Dashboard → "View Appointments"
```

**ٹیبل میں دیکھیں:**
- مریض کا نام
- ڈاکٹر کا نام
- تاریخ اور وقت
- قسم
- حالت (Pending/Approved/Rejected/Completed)

### ڈاکٹر اپوائنٹمنٹ منظور کریں:
```
URL: /appointments/{id}/
ڈاکٹر → Dashboard → "View Appointments" → "View" دبائیں
```

**ڈاکٹر یہ کر سکتے ہیں:**

1. **حالت تبدیل کریں:**
   - ✅ منظور (Approved)
   - ❌ مسترد (Rejected)
   - ✓ مکمل (Completed)

2. **طبی معلومات شامل کریں:**
   - **تشخیص (Diagnosis):** بیماری کیا ہے
   - **نسخہ (Prescription):** دوائیں کون سی دیں
   - **نوٹس (Notes):** اضافی تبصرے
   - **فالو اپ تاریخ:** اگلی اپوائنٹمنٹ کی تاریخ
   - **فالو اپ نوٹس:** اگلی بار کے لیے ہدایات

3. **"Update Appointment"** دبائیں

---

## 💼 اسٹاف منیجمنٹ (Staff Management)

### نیا اسٹاف شامل کریں:
```
URL: /staff/add/
سپر ایڈمن → Admin Dashboard → "Manage Staff" → "Add Staff"
```

**معلومات:**
- نام
- ای میل
- فون
- عہدہ (Receptionist/Nurse/Pharmacist/Lab Tech)
- شعبہ (Department)
- تنخواہ
- شروع تاریخ
- حالت (فعال/غیر فعال)

### اسٹاف دیکھیں:
```
URL: /staff/
سپر ایڈمن → Admin Dashboard → "Manage Staff"
```

**خصوصیات:**
- تلاش کریں (نام/ای میل سے)
- عہدہ کے حساب سے فلٹر کریں
- حالت سے فلٹر کریں (فعال/غیر فعال)

### اسٹاف میں ترمیم:
```
URL: /staff/{id}/edit/
اسٹاف لسٹ میں "Edit" دبائیں
```

---

## 🏥 انوینٹری منیجمنٹ (Inventory Management)

### ادویات شامل کریں:
```
URL: /inventory/medicine/add/
سپر ایڈمن → Inventory Dashboard → "Add Medicine"
یا
سپر ایڈمن → Inventory Dashboard → "دسری ٹائل" → "Add Medicine"
```

**ادویات کی معلومات:**
- نام (Name)
- عام نام (Generic Name)
- برانڈ (Brand)
- قسم (Category)
- مقدار (Quantity)
- دوبارہ آرڈر کی سطح
- ختم ہونے کی تاریخ
- قیمت
- بیچ نمبر

### ادویات دیکھیں:
```
URL: /inventory/medicine/
سپر ایڈمن → Inventory Dashboard → "Medicines"
```

**فلٹر:**
- تلاش (نام/عام نام سے)
- قسم کے حساب سے
- اسٹاک فلٹر:
  - کم اسٹاک ⚠️
  - ختم شدہ ❌
  - جلد ختم ہونے والی ⏰

### سامان (Equipment) شامل کریں:
```
URL: /inventory/equipment/add/
سپر ایڈمن → Inventory Dashboard → "Add Equipment"
```

**سامان کی معلومات:**
- نام
- مقدار
- حالت (Working/Under Maintenance/Damaged)
- خریداری کی تاریخ
- آخری میں ٹیسٹ

### فراہم کنندہ (Supplier) شامل کریں:
```
URL: /inventory/supplier/add/
سپر ایڈمن → Inventory Dashboard → "Add Supplier"
```

**فراہم کنندہ کی معلومات:**
- نام
- ای میل
- فون
- شہر
- پتہ

---

## 💰 بلنگ اور انوائسز (Billing & Invoices)

### انوائس بنائیں:
```
URL: /billing/invoice/add/
سپر ایڈمن/بلنگ اسٹاف → Billing Dashboard → "Create Invoice"
```

**انوائس کی معلومات:**
1. **مریض منتخب کریں**
2. **سروسز شامل کریں:**
   - ڈاکٹر کی کنسلٹیشن
   - ٹیسٹ
   - ادویات
   - دیگر سروسز
3. **رقم داخل کریں**
4. **پے منٹ کی حالت:**
   - ڈرافٹ (Draft)
   - بھیجی گئی (Sent)
   - ادا شدہ (Paid)
   - تاخیر سے ادا (Overdue)

### انوائسز دیکھیں:
```
URL: /billing/invoice/
سپر ایڈمن/مریض → Billing Dashboard → "View Invoices"
```

**فیچرز:**
- تلاش (انوائس نمبر/مریض کے نام سے)
- حالت سے فلٹر کریں
- تاریخ سے فلٹر کریں

### پے منٹ ریکارڈ کریں:
```
URL: /billing/payment/add/
انوائس سے → "Record Payment"
```

**پے منٹ کی معلومات:**
- رقم
- تاریخ
- طریقہ (نقد/چیک/کریڈٹ کارڈ)

### سروس چارجز:
```
URL: /billing/service-charges/add/
سپر ایڈمن → Billing Dashboard → "Add Service Charge"
```

---

## 📊 سپر ایڈمن ڈیشبورڈ (Superadmin Dashboard)

### رسائی:
```
URL: /admin/dashboard/
سپر ایڈمن → "Admin Dashboard"
```

### خصوصیات:

1. **صارفین کی منظوری:**
   - `/admin/approval/` - نئے صارفین کو منظور کریں
   - `/admin/manage-doctors/` - ڈاکٹروں کو منیج کریں
   - `/admin/manage-patients/` - مریضوں کو منیج کریں
   - `/admin/manage-staff/` - اسٹاف کو منیج کریں

2. **شماریات دیکھیں:**
   - کل مریض
   - کل ڈاکٹر
   - کل اسٹاف
   - زیر التوا منظوری

3. **حالیہ سرگرمیاں:**
   - نئے صارفین
   - نئی اپوائنٹمنٹس
   - نئے انوائسز

---

## 🚀 تمام ڈیشبورڈز کے روابط (All Dashboard Links)

| صارف | ڈیشبورڈ | URL |
|------|----------|-----|
| سپر ایڈمن | Admin | `/admin/dashboard/` |
| ڈاکٹر | Doctor | `/dashboard/` |
| مریض | Patient | `/dashboard/` |

---

## 📋 تمام صفحات کے روابط (All Pages Links)

### **مریض کے لیے (Patient):**
- Dashboard: `/dashboard/`
- Appointments: `/appointments/`
- Book Appointment: `/appointments/book/`
- Profile: `/profile/`
- Billing: `/billing/invoice/`

### **ڈاکٹر کے لیے (Doctor):**
- Dashboard: `/dashboard/`
- Appointments: `/appointments/`
- Schedule: `/appointments/schedule/`
- Patients: `/doctors/patients/`
- Profile: `/profile/`

### **سپر ایڈمن کے لیے (Superadmin):**
- Admin Dashboard: `/admin/dashboard/`
- Approvals: `/admin/approval/`
- Manage Doctors: `/admin/manage-doctors/`
- Manage Patients: `/admin/manage-patients/`
- Manage Staff: `/admin/manage-staff/`
- Appointments: `/appointments/`
- Invoices: `/billing/invoice/`
- Inventory: `/inventory/medicine/`
- Staff: `/staff/`

---

## ⚙️ ڈیٹا بیس اور ریکارڈز (Database & Records)

### ڈیٹا بیس میں شامل ٹیبلز:
1. **صارفین (Users)** - تمام صارفین کی معلومات
2. **ڈاکٹر پروفائل (Doctor Profile)** - ڈاکٹروں کی تفصیلات
3. **مریض پروفائل (Patient Profile)** - مریضوں کی تفصیلات
4. **اپوائنٹمنٹس** - تمام اپوائنٹمنٹس
5. **انوائسز (Invoices)** - بلنگ ریکارڈز
6. **پے منٹس** - ادائیگیوں کا ریکارڈ
7. **اسٹاف** - اسٹاف ریکارڈز
8. **ادویات (Medicines)** - انوینٹری
9. **سامان (Equipment)** - سامان کی فہرست
10. **فراہم کنندہ (Suppliers)** - فراہم کنندگان کی رابطہ

---

## 🐛 عام مسائل اور حل (Common Issues & Solutions)

### مسئلہ: "آپ اس صفحے تک رسائی نہیں رکھتے"
**حل:** 
- اپنی قسم کے مطابق صفحے جائیں
- مختلف صارف کے طور پر لاگ ان کریں

### مسئلہ: اپوائنٹمنٹ نہیں دیکھائی دے رہی
**حل:**
- ڈاکٹر منظور ہے؟ `/admin/approval/` میں چیک کریں
- اپوائنٹمنٹ منتخب ڈاکٹر کے لیے ہے؟

### مسئلہ: انوائس محفوظ نہیں ہو رہا
**حل:**
- تمام مطلوبہ فیلڈز بھریں
- مریض موجود ہے؟

---

## ✅ چیک لسٹ (Checklist)

- [ ] سپر ایڈمن کے طور پر لاگ ان کریں
- [ ] کم از کم 1 ڈاکٹر کو منظور کریں
- [ ] کم از کم 1 مریض کو منظور کریں
- [ ] مریض کے طور پر اپوائنٹمنٹ بکنگ کریں
- [ ] ڈاکٹر کے طور پر اپوائنٹمنٹ منظور کریں
- [ ] ادویات شامل کریں
- [ ] انوائس بنائیں
- [ ] پے منٹ ریکارڈ کریں

---

## 📞 تکنیکی معلومات (Technical Info)

**ڈیٹا بیس:** SQLite  
**ڈجائن:** Django 4.2.7  
**CSS:** Bootstrap 5.3.0  
**آئکنز:** Font Awesome 6.4.0  
**فانٹ:** Google Fonts (Inter)  

---

**آپ کی اسپتال منیجمنٹ سسٹم مکمل طور پر تیار ہے! 🎉**

تمام خصوصیات کام کر رہی ہیں اور کوئی بگ نہیں ہے۔
