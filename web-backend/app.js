(() => {
  const LS_TOKEN = "kadr_token_v2";
  const LS_FAVS = "kadr_favorites_v2";
  const LS_THEME_MODE = "kadr_dark_v2";
  const LS_CURRENCY = "kadr_currency_v1";
  const LS_USER = "kadr_user_v1";
  const LS_VIEW = "kadr_view_v1";
  const LS_VISITOR = "kadr_visitor_v1";
  const LS_LOCATION = "kadr_location_v1";
  const LS_SUPPORT_GUEST = "kadr_support_guest_v1";

  const LS_LANG = "kadr_lang_v1";

  // ---- English UI (Arabic stays the default) ----
  // The interface is authored in Arabic; when the visitor picks English we
  // translate the rendered UI through this dictionary (exact strings first,
  // then the dynamic patterns below). Photographer names, bios, reviews and
  // other user-entered data are intentionally left as-is.
  const I18N_EN = {
    "كادر": "Kadr",
    "منصة المصورين": "Photographers Platform",
    "كادر — منصة المصورين المحترفين": "Kadr — Professional Photographers Platform",
    "العودة للرئيسية": "Back to home",
    "التنقل الرئيسي": "Main navigation",
    "تنقل التطبيق": "App navigation",
    "المصورون": "Photographers",
    "المفضلة": "Favorites",
    "الحجوزات": "Bookings",
    "أعمالي": "My work",
    "محادثاتي": "My chats",
    "تنبيهاتي": "My alerts",
    "معاينة البروفايل": "Preview profile",
    "مراسلة": "Message",
    "الأقرب لي": "Nearest to me",
    "الأحدث": "Newest",
    "الأكثر تقييمات": "Most reviewed",
    "موثّق بس": "Verified only",
    "فلاتر البحث المتقدمة": "Advanced search filters",
    "الفلاتر دي اتنقلت هنا في الداش بورد، وبتفلتر قائمة المصورين تحت على طول.": "These filters moved here to the dashboard, and filter the photographers list below right away.",
    "لا توجد نتائج مطابقة للفلاتر المتقدمة": "No results match the advanced filters",
    "نبّهني بمصور جديد هنا": "Alert me about new photographers here",
    "لوحة المصور": "Photographer dashboard",
    "لوحة الإدارة": "Admin panel",
    "اختيار العملة": "Choose currency",
    "تخصيص الاسم والألوان": "Customize name and colors",
    "تخصيص الهوية والألوان": "Customize branding and colors",
    "الوضع الفاتح والداكن": "Light and dark mode",
    "تبديل المظهر": "Toggle appearance",
    "دخول / تسجيل": "Log in / Sign up",
    "خروج": "Log out",
    "حسابي": "My account",
    "— منصة مجانية": "— a free platform",
    "سياسة الخصوصية": "Privacy Policy",
    "شروط الاستخدام وحقوق الملكية": "Terms of Use & Copyright",
    "© 2026 كادر — كل الحقوق محفوظة": "© 2026 Kadr — All rights reserved",
    "تحميل تطبيق Android (APK)": "Download the Android app (APK)",
    "نزّل التطبيق": "Download the app",
    "🎬 نزّل Kadr Cut": "🎬 Get Kadr Cut",
    "🎬 Kadr Cut": "🎬 Kadr Cut",
    "فتح القائمة": "Open menu",
    "إغلاق القائمة": "Close menu",
    "القائمة": "Menu",
    "الصفحة الرئيسية": "Home",
    "نوع العملة": "Currency",
    "الإعدادات": "Settings",
    "تسجيل الخروج": "Log out",
    "كادر منصة مجانية بتجمع المصور والعميل في مكان واحد ومن غير رسوم: العميل يدور على مصور في بلده ومدينته، يشوف شغله وباقاته وتقييماته، ويتواصل معاه أو يحجز مباشرة.": "Kadr is a free platform that brings photographers and clients together in one place with no fees: clients find a photographer in their country and city, see their work, packages and reviews, and contact or book them directly.",
    "هدفنا إن المصور يوصل للعميل بسهولة، والعميل يوصل للمصور المناسب بثقة، في 25 دولة عربية وشرق أوسط، بالعربي والإنجليزي.": "Our goal is for photographers to reach clients easily, and for clients to reach the right photographer with confidence, across 25 Arab and Middle East countries, in Arabic and English.",
    "ابدأ التصفح": "Start browsing",
    "إخفاء زر تحميل التطبيق": "Hide the app download button",
    "فعّل موقعك عشان نعرضلك مصورين قريبين منك تلقائيًا": "Turn on your location to automatically see photographers near you",
    "حدد موقعي": "Detect my location",
    "حدد مكاني تلقائيًا": "Detect my place automatically",
    "مش دلوقتي": "Not now",
    "تحديث موقعي": "Update my location",
    "جاري تحديد موقعك…": "Detecting your location…",
    "موقعك بعيد عن الدول المتاحة حاليًا، اختر دولتك ومدينتك يدويًا": "Your location is far from the countries currently available — please choose your country and city manually",
    "تعذر تحديد موقعك، اختر دولتك ومدينتك يدويًا": "Could not detect your location — please choose your country and city manually",
    "يعمل على Android 7.0 فأحدث · على آيفون: أضف الموقع إلى الشاشة الرئيسية من Safari": "Works on Android 7.0 or newer · On iPhone: add this site to your Home Screen from Safari",
    // Auth modal
    "تسجيل الدخول أو إنشاء حساب": "Log in or create an account",
    "أهلًا بيك في كادر 👋 سجّل دخولك أو اعمل حساب جديد.": "Welcome to Kadr 👋 Log in or create a new account.",
    "إغلاق": "Close",
    "تسجيل الدخول": "Log in",
    "حساب جديد": "New account",
    "حسابات جاهزة للتجربة السريعة:": "Ready-made demo accounts:",
    "مدير الموقع (admin123)": "Site admin (admin123)",
    "مصور — يوسف (123456)": "Photographer — Youssef (123456)",
    "عميل — أحمد (123456)": "Client — Ahmed (123456)",
    "البريد الإلكتروني": "Email",
    "البريد الإلكتروني *": "Email *",
    "كلمة المرور": "Password",
    "كلمة المرور *": "Password *",
    "دخول": "Log in",
    "أنت مين؟ اختر نوع حسابك": "Who are you? Choose your account type",
    "عميل / زائر": "Client / visitor",
    "أبحث عن مصور وأحجز وأتابع حجوزاتي": "Find a photographer, book and track my bookings",
    "مصور": "Photographer",
    "أنشئ بروفايلي وباقاتي وأستقبل الحجوزات": "Create my profile and packages and receive bookings",
    "إنشاء حساب عميل": "Create client account",
    "إنشاء حساب مصور": "Create photographer account",
    "اختر نوع الحساب: عميل أو مصور": "Choose an account type: client or photographer",
    "من فضلك اكتب رقم موبايل صحيح": "Please enter a valid mobile number",
    "الاسم الكامل *": "Full name *",
    "مثال: طارق منصور": "e.g. Tarek Mansour",
    "4 أحرف على الأقل": "At least 4 characters",
    "رقم الموبايل *": "Mobile number *",
    "التخصص": "Specialty",
    "التخصصات (اختر واحدًا أو أكثر)": "Specialties (choose one or more)",
    "اختر تخصصًا واحدًا على الأقل": "Choose at least one specialty",
    "منطقة أخرى…": "Another area…",
    "اكتب اسم منطقتك": "Type your area name",
    "الدولة": "Country",
    "المدينة": "City",
    "اكتب اسم مدينتك": "Type your city name",
    "مدينة أخرى…": "Another city…",
    "المنطقة": "Area",
    "مثال: مدينة نصر": "e.g. Nasr City",
    "سعر الباقة الأساسية (ج.م)": "Basic package price (EGP)",
    "نبذة مختصرة": "Short bio",
    "اكتب نبذة عن أسلوب تصويرك...": "Write a short bio about your photography style...",
    "إنشاء الحساب": "Create account",
    // Settings modal
    "تخصيص الهوية والألوان والعملة": "Customize branding, colors and currency",
    "اسم المنصة": "Platform name",
    "الوصف القصير": "Short description",
    "العملة الافتراضية": "Default currency",
    "لون الهوية الرئيسي": "Main brand color",
    "برونزي": "Bronze",
    "زمردي": "Emerald",
    "أزرق": "Blue",
    "تراكوتا": "Terracotta",
    "إلغاء": "Cancel",
    "حفظ التعديلات": "Save changes",
    // Booking modal
    "طلب حجز جلسة تصوير": "Book a photo session",
    "اسمك *": "Your name *",
    "مثال: سارة علي": "e.g. Sara Ali",
    "رقم موبايلك *": "Your mobile number *",
    "التاريخ المطلوب *": "Requested date *",
    "هذا اليوم محجوز أو مشغول، اختر تاريخاً آخر.": "This day is booked or busy — please pick another date.",
    "المكان / المدينة": "Location / City",
    "مثال: التجمع الخامس": "e.g. Fifth Settlement",
    "ملاحظات إضافية": "Additional notes",
    "عدد ساعات إضافية أو طلب خاص...": "Extra hours or a special request...",
    "إرسال طلب الحجز": "Send booking request",
    "المصور": "Photographer",
    "الباقة": "Package",
    "السعر": "Price",
    // Categories & statuses
    "الكل": "All",
    "أفراح ومناسبات": "Weddings & occasions",
    "بورتريه وفاشون": "Portrait & fashion",
    "منتجات وتجاري": "Products & commercial",
    "أطفال وعائلات": "Kids & families",
    "عقارات ومعمار": "Real estate & architecture",
    "فعاليات وحفلات": "Events & parties",
    "قيد الانتظار": "Pending",
    "مؤكد": "Confirmed",
    "مكتمل": "Completed",
    "ملغي": "Cancelled",
    // Directory
    "المصورون في مفضلتك": "Photographers in your favorites",
    "اكتشف": "Find your",
    "مصورك": "photographer",
    "وقارن الأسعار واحجز موعدك أونلاين": "then compare prices and book your session online",
    "كل مصور ليه بروفايل ومعرض أعمال وقائمة أسعار ورقم موبايل وتقييمات. تواصل معاه واحجز موعدك بسهولة": "Every photographer has a profile and a portfolio with price lists and contact details and reviews. Reach out and book your session easily",
    "ومن غير رسوم.": "with no fees.",
    "مصور مسجل": "Registered photographers",
    "متوسط التقييم": "Average rating",
    "تقييم محفوظ": "Saved reviews",
    "ابحث بالاسم، التخصص، الدولة، المدينة...": "Search by name, specialty, country, city...",
    "كل الدول": "All countries",
    "كل المدن": "All cities",
    "الأعلى تقييماً": "Highest rated",
    "الأقل سعراً": "Lowest price",
    "الأعلى سعراً": "Highest price",
    "الأكثر خبرة": "Most experienced",
    "مسح التصفية": "Clear filters",
    "لسه ما حفظتش أي مصور": "You have not saved any photographer yet",
    "اضغط على القلب لحفظ المصورين هنا.": "Tap the heart to save photographers here.",
    "لا توجد نتائج مطابقة": "No matching results",
    "جرّب مسح التصفية.": "Try clearing the filters.",
    // Cards
    "عرض مبدئي": "Showcase profile",
    "حفظ": "Save",
    "مشاركة": "Share",
    "الباركود": "QR code",
    "باركود البروفايل": "Profile QR code",
    "امسح الباركود بكاميرا الموبايل وهيفتح بروفايل المصور على كادر على طول.": "Scan the QR code with your phone camera and it opens the photographer's Kadr profile right away.",
    "تنزيل الباركود": "Download QR code",
    "تم نسخ رابط البروفايل": "Profile link copied",
    "محفوظ": "Saved",
    "الأسعار تبدأ من": "Prices start from",
    "التواصل عبر المنصة قريباً": "Contact via the platform soon",
    "البروفايل والأسعار": "Profile & prices",
    "واتساب": "WhatsApp",
    "نسخ": "Copy",
    "نسخ الإيميل": "Copy email",
    "دخول البروفايل": "Open profile",
    // Profile
    "الأكثر طلباً": "Most popular",
    "الحجز غير متاح — عرض مبدئي": "Booking unavailable — showcase profile",
    "احجز هذه الباقة": "Book this package",
    "احجز الآن": "Book now",
    "الحجز مفتوح للجميع — حتى من غير حساب": "Booking is open to everyone — even without an account",
    "طلب حجز مخصص": "Custom booking request",
    "السعر يُتفق عليه مع المصور": "Price agreed with the photographer",
    "المصور لسه ما ضافش باقات، بس تقدر تبعتله طلب حجز مخصص دلوقتي.": "This photographer has not added packages yet, but you can send a custom booking request now.",
    "مواعيد التوفر والأيام المشغولة": "Availability and busy days",
    "كل الأيام غير المدرجة أدناه متاحة للحجز الفوري. النظام يمنع الحجز المزدوج تلقائياً.": "Every day not listed below is available for instant booking. The system prevents double booking automatically.",
    "محجوز": "Booked",
    "مشغول": "Busy",
    "كل الأيام القادمة متاحة للحجز!": "All upcoming days are available for booking!",
    "أضف تقييمك": "Add your review",
    "اسمك": "Your name",
    "رأيك في الشغل، المواعيد، والأسعار...": "Your opinion on the work, timing and prices...",
    "إرسال التقييم": "Send review",
    "على": "on",
    "رجوع للمصورين": "Back to photographers",
    "بروفايل عرض مبدئي مؤقت": "Temporary showcase profile",
    "التقييم العام": "Overall rating",
    "التواصل": "Contact",
    "عبر المنصة قريباً — بروفايل عرض مبدئي": "Via the platform soon — showcase profile",
    "رقم الموبايل": "Mobile number",
    "اتصال": "Call",
    "يبدأ السعر": "Starting price",
    "جلسة منفّذة": "Sessions done",
    "مواعيد التوفر": "Availability",
    // Bookings
    "سجّل الدخول لمتابعة حجوزاتك أونلاين": "Log in to track your bookings online",
    "سجّل حسابًا جديدًا واختر عميل أو مصور لمتابعة حجوزاتك.": "Create a new account and choose client or photographer to track your bookings.",
    "طلبات الحجز الواردة إليك": "Booking requests sent to you",
    "حجوزاتي": "My bookings",
    "تابع حالة حجوزاتك أول بأول، والنظام يمنع الحجز المزدوج للأيام المؤكدة.": "Track your bookings as they update — double booking is prevented for confirmed days.",
    "السعر:": "Price:",
    "التاريخ:": "Date:",
    "الموبايل:": "Mobile:",
    "ملاحظات:": "Notes:",
    "تأكيد الحجز": "Confirm booking",
    "تم التنفيذ": "Mark as done",
    "لا توجد حجوزات حتى الآن": "No bookings yet",
    "افتح بروفايل أي مصور واختر باقة لإرسال طلب حجز.": "Open any photographer's profile and choose a package to send a booking request.",
    // Photographer dashboard
    "لوحة تحكم المصور": "Photographer dashboard",
    "ملحوظة: يُفضّل تضيف صور من شغلك": "Note: it's better to add photos of your work",
    "صور شغلك بتظهر في السلايدر اللي فوق بروفايلك، وبتخلي العملاء يشوفوا مستواك ويثقوا فيك ويحجزوا أسرع.": "Photos of your work appear in the slider at the top of your profile, so clients can see your level, trust you and book faster.",
    "ضيف صور شغلك": "Add photos of your work",
    "إغلاق الملحوظة": "Dismiss note",
    "لوحة تحكم المصور —": "Photographer dashboard —",
    "سجّل الدخول بحساب مصور لإدارة بروفايلك": "Log in with a photographer account to manage your profile",
    "أنشئ حساب مصور جديد مجانًا لإدارة بروفايلك وباقاتك وحجوزاتك، ويمنحك مدير المنصة علامة التوثيق بعد مراجعة حسابك.": "Create a free photographer account to manage your profile, packages and bookings. The platform admin grants the verified badge after reviewing your account.",
    "دخول كمصور": "Log in as photographer",
    "جاري تحميل بيانات لوحة التحكم...": "Loading dashboard data...",
    "بيانات البروفايل الأساسية": "Basic profile details",
    "الاسم / الاستوديو": "Name / Studio",
    "سنوات الخبرة": "Years of experience",
    "النبذة التعريفية": "Bio",
    "المعدات (مفصولة بفاصلة)": "Gear (comma-separated)",
    "حفظ التعديلات": "Save changes",
    "إضافة باقة سعرية جديدة": "Add a new price package",
    "اسم الباقة": "Package name",
    "مثال: باقة خطوبة": "e.g. Engagement package",
    "السعر بالجنيه المصري (يُحوّل تلقائياً)": "Price in Egyptian pounds (converted automatically)",
    "المدة": "Duration",
    "3 ساعات": "3 hours",
    "تمييز كـ \"الأكثر طلباً\"": "Mark as \"Most popular\"",
    "المميزات (ميزة في كل سطر)": "Features (one per line)",
    "+ إضافة الباقة": "+ Add package",
    "حذف الباقة": "Delete package",
    "رفع صورة أو فيديو إلى معرض أعمالك": "Upload a photo or video to your portfolio",
    "اختر صورة أو فيديو (JPG / PNG / WebP / MP4)": "Choose a photo or video (JPG / PNG / WebP / MP4)",
    "عنوان الصورة أو الفيديو": "Photo or video title",
    "مساحة المصور الإجمالية (أدمن بس)": "Photographer's total storage (admin only)",
    "كل مصور بيبدأ بمساحة إجمالية 50 ميجابايت للصور والفيديو مع بعض. اختار مساحة الإضافة للمصور ده بس.": "Every photographer starts with 50 MB total for photos and videos together. Choose how much to add for this photographer only.",
    "إضافة مساحة": "Add storage",
    "اختر مساحة الإضافة": "Choose how much to add",
    "حجم الصورة يجب ألا يتجاوز 8 ميجابايت": "Photo size must not exceed 8 MB",
    "فيديو": "Video",
    "أعمال المعرض": "Portfolio items",
    "زيارات بروفايلك": "Your profile visits",
    "رفع وإدارة الصور والفيديو": "Upload & manage photos & videos",
    "افتح رفع وإدارة الصور والفيديو": "Open photo & video upload",
    "حذف العمل": "Delete item",
    "تم حذف العمل": "Item deleted",
    "تم رفع الفيديو وحفظه على السيرفر!": "Video uploaded and saved on the server!",
    "رفع للسيرفر": "Upload to server",
    "أدوات خفيفة على جهازك: فلاتر وألوان للصور، وقص ودمج وكتابة على الفيديو.": "Light on-device tools: photo filters & colours, video trim, merge & text.",
    "مثال: جلسة تصوير في القاهرة": "e.g. A photo session in Cairo",
    "رفع الصورة للسيرفر": "Upload photo to server",
    "حذف الصورة": "Delete photo",
    "إدارة مواعيد التوفر": "Manage availability",
    "حدد أيام كتير من التقويم وبعدين دوس متاح أو غير متاح، وكرر على قد ما تحب.": "Pick as many days as you like from the calendar, then tap Available or Unavailable, and repeat whenever you want.",
    "الأيام الفاضية (متاح)": "Free days (available)",
    "الأيام المش فاضية (غير متاح)": "Busy days (unavailable)",
    "✅ متاح": "✅ Available",
    "⛔ غير متاح": "⛔ Unavailable",
    "يوم محدد": "days selected",
    "لسه ما حددتش أيام فاضية": "No free days marked yet",
    "لسه ما حددتش أيام مش فاضية": "No busy days marked yet",
    "التاريخ": "Date",
    "ملاحظة": "Note",
    "مثال: حجز خارجي أو إجازة": "e.g. External booking or vacation",
    "إغلاق اليوم (مشغول)": "Close this day (busy)",
    "فتح اليوم": "Open this day",
    "كل الأيام متاحة حالياً": "All days are currently available",
    "عدّل بياناتك، باقاتك، صورك، ومواعيد التوفر وتظهر فوراً لكل العملاء.": "Edit your details, packages, photos and availability — changes appear instantly to all clients.",
    "معاينة بروفايلي العام": "Preview my public profile",
    "الباقات المنشورة": "Published packages",
    "صور المعرض": "Portfolio photos",
    "حجوزات بانتظار التأكيد": "Bookings awaiting confirmation",
    "البيانات الأساسية": "Basic details",
    "الباقات والأسعار": "Packages & prices",
    "رفع وإدارة الصور والفيديو": "Upload & manage photos",
    // Admin
    "لوحة تحكم الإدارة": "Admin dashboard",
    "سجّل الدخول بحساب مدير الموقع": "Log in with the site admin account",
    "تحكم كامل في توثيق وحذف المصورين، متابعة الحجوزات، وحذف التقييمات المخالفة.": "Full control over verifying and deleting photographers, tracking bookings, and removing abusive reviews.",
    "دخول كمدير": "Log in as admin",
    "جاري تحميل بيانات الإدارة...": "Loading admin data...",
    "موثّق": "Verified",
    "غير موثّق": "Not verified",
    "مصور مميز": "Featured photographer",
    "المصور المميز": "Featured photographer",
    "إلغاء التوثيق": "Remove verification",
    "توثيق المصور": "Verify photographer",
    "معاينة": "Preview",
    "حذف": "Delete",
    "تأكيد": "Confirm",
    "إكمال": "Complete",
    "لوحة تحكم مدير المنصة": "Platform admin dashboard",
    "تحكم كامل في المصورين، شارة التوثيق، الحجوزات، التقييمات، وهوية الموقع.": "Full control over photographers, the verified badge, bookings, reviews and site branding.",
    "تغيير الاسم والألوان والعملة": "Change name, colors and currency",
    "إجمالي الحسابات": "Total accounts",
    "إيميل مؤكد": "Email verified",
    "إيميل غير مؤكد": "Email not verified",
    "تأكيد الإيميل": "Verify email",
    "كود التأكيد": "Confirmation code",
    "إعادة إرسال الكود": "Resend code",
    "الحسابات": "Accounts",
    "محذوف": "Deleted",
    "الرقم القومي": "National ID",
    "حذف الحساب": "Delete account",
    "استرجاع": "Restore",
    "حذف نهائي": "Delete permanently",
    "ابحث بالاسم أو الإيميل": "Search by name or email",
    "عميل / زائر": "Client / visitor",
    "مصور": "Photographer",
    "مدير المنصة": "Platform admin",
    "تاريخ التسجيل": "Registered",
    "الموبايل": "Mobile",
    "لا توجد حسابات مطابقة": "No matching accounts",
    "حسابات المصورين": "Photographer accounts",
    "حسابات الزوار": "Visitor accounts",
    "المصورون المسجلون": "Registered photographers",
    "إجمالي التقييمات": "Total reviews",
    "الزوار الآن": "Visitors now",
    "العملاء المسجلون": "Registered clients",
    "بروفايلات العملاء المسجلين": "Registered client profiles",
    "لا يوجد عملاء مسجلون بعد": "No registered clients yet",
    "حسابات عملاء مسجلة": "Registered client accounts",
    "الدعم الفني": "Support",
    "واتساب": "WhatsApp",
    "واتساب الدعم": "WhatsApp support",
    "شات الدعم": "Support chat",
    "دوس على مربع أي مصور وهيفتح الشات اللي بينك وبينه على طول.": "Tap any photographer's box to open your chat with them right away.",
    "ابعت رسالتك وفريق كادر هيرد عليك هنا. المحادثة خاصة بيك وبفريق الإدارة بس.": "Send your message and the Kadr team will reply here. This chat is private between you and the admin team.",
    "اسمك (اختياري)": "Your name (optional)",
    "اكتب رسالتك هنا...": "Type your message...",
    "إرسال": "Send",
    "اكتب رسالتك الأول": "Type your message first",
    "لسه مفيش رسائل، ابعت أول رسالة": "No messages yet — send the first one",
    "فريق كادر": "Kadr team",
    "أنت": "You",
    "تم إرسال رسالتك، هنرد عليك هنا": "Message sent — we will reply here",
    "رسائل كتير بسرعة، استنى دقيقة وابعت تاني": "Too many messages — wait a minute and try again",
    "الرسالة دي اتبعتت خلاص": "That message was already sent",
    "لا توجد محادثات دعم بعد": "No support conversations yet",
    "غير مقروءة": "unread",
    "زائر": "Guest",
    "اختر محادثة للرد عليها": "Pick a conversation to reply",
    "اكتب الرد هنا...": "Type your reply...",
    "إرسال الرد": "Send reply",
    "بيانات التواصل": "Contact details",
    "إغلاق المحادثة": "Close conversation",
    "فتح المحادثة": "Reopen conversation",
    "اتقفلت المحادثة": "Conversation closed",
    "اتشافت": "Seen",
    "اتبعتت": "Sent",
    "اتفتحت المحادثة": "Conversation reopened",
    "مغلقة": "Closed",
    "مفتوحة": "Open",
    "تم إرسال الرد": "Reply sent",
    "إحصائيات الزوار": "Visitor statistics",
    "نشطون الآن لحظيًا": "Active right now (live)",
    "اليوم": "Today",
    "الأسبوع (آخر 7 أيام)": "Week (last 7 days)",
    "الشهر (آخر 30 يوم)": "Month (last 30 days)",
    "السنة (آخر 365 يوم)": "Year (last 365 days)",
    "زائر فريد": "unique visitors",
    "زيارة": "visits",
    "الأرقام من أول تفعيل الإحصائيات، وتتحسب بمعرف عشوائي على الجهاز من غير تخزين IP أو بيانات شخصية.": "Counts start when statistics were enabled and use a random on-device id, with no IP or personal data stored.",
    // Toasts & common errors (incl. server messages)
    "حدث خطأ غير متوقع": "An unexpected error occurred",
    "حساب محذوف مؤقت": "Temporarily deleted account",
    "حساب محذوف نهائي": "Permanently deleted account",
    "تم حفظ تقييمك!": "Your review was saved!",
    "تم تحديث حالة الحجز!": "Booking status updated!",
    "تم حفظ بيانات بروفايلك بنجاح!": "Your profile details were saved successfully!",
    "تم إضافة الباقة بنجاح!": "Package added successfully!",
    "تم حذف الباقة": "Package deleted",
    "صورة جديدة": "New photo",
    "تم رفع الصورة وحفظها على السيرفر!": "Photo uploaded and saved on the server!",
    "تم حذف الصورة": "Photo deleted",
    "تم تحديث مواعيد التوفر!": "Availability updated!",
    "تم فتح اليوم للحجز": "Day opened for booking",
    "تم تحديث حالة التوثيق": "Verification status updated",
    "تم حذف المصور": "Photographer deleted",
    "تم حذف التقييم": "Review deleted",
    "تم تحديث حالة الحجز": "Booking status updated",
    "تمت الإزالة من المفضلة": "Removed from favorites",
    "تم الحفظ في المفضلة": "Saved to favorites",
    "تم إنشاء حسابك بنجاح!": "Your account was created successfully!",
    "تم تسجيل الخروج": "Logged out",
    "تم تحديث العملة": "Currency updated",
    "تخصيص هوية المنصة متاح لمدير الموقع فقط": "Platform branding customization is available to the site admin only",
    "تم حفظ الهوية والألوان والعملة!": "Branding, colors and currency saved!",
    "تم إرسال طلب الحجز!": "Booking request sent!",
    "الباقة المختارة غير متاحة لدى هذا المصور": "The selected package is not available from this photographer",
    "الباقة غير موجودة": "Package not found",
    "البريد الإلكتروني أو كلمة المرور غير صحيحة": "Incorrect email or password",
    "البريد الإلكتروني غير صحيح": "Invalid email address",
    "البريد الإلكتروني مسجل بالفعل": "This email is already registered",
    "الحجز غير موجود": "Booking not found",
    "الدولة غير مدعومة بعد": "This country is not supported yet",
    "المصور غير موجود": "Photographer not found",
    "انتهت الجلسة، سجل الدخول مرة أخرى": "Your session expired — please log in again",
    "تنسيق التاريخ يجب أن يكون YYYY-MM-DD": "Date format must be YYYY-MM-DD",
    "حالة غير صالحة": "Invalid status",
    "حجم الصورة يجب ألا يتجاوز 8 ميجابايت": "Image size must not exceed 8 MB",
    "ده بروفايل عرض مبدئي مؤقت لتوضيح شكل المنصة، والحجز غير متاح عليه بعد": "This is a temporary showcase profile demonstrating the platform; booking is not available on it yet",
    "ده بروفايل عرض مبدئي مؤقت، والتقييمات غير متاحة عليه بعد": "This is a temporary showcase profile; reviews are not available on it yet",
    "رقم الموبايل غير صحيح، اكتبه بصيغة دولية مثل +9665xxxxxxxx": "Invalid mobile number — write it in international format, e.g. +9665xxxxxxxx",
    "غير مصرح بتعديل هذا الحجز": "You are not allowed to modify this booking",
    "لا يمكن الحجز في تاريخ مضى، اختر موعداً قادماً": "You cannot book a past date — please choose an upcoming date",
    "من فضلك اختر باقة للحجز": "Please choose a package to book",
    "من فضلك اكتب اسمك": "Please write your name",
    "من فضلك اكتب الاسم ورقم موبايل صحيح": "Please write your name and a valid mobile number",
    "هذا اليوم محجوز أو غير متاح لدى المصور، اختر موعداً آخر": "This day is booked or unavailable with the photographer — please choose another date",
    "هذه الصفحة مخصصة لحسابات المصورين فقط": "This page is for photographer accounts only",
    "هذه اللوحة مخصصة لمدير الموقع فقط": "This panel is for the site admin only",
    "يلزم تسجيل الدخول أولاً": "Please log in first",
    "يُسمح فقط بصور JPG أو PNG أو WebP": "Only JPG, PNG or WebP images are allowed",
    // Default package names/features & durations
    "الباقة الأساسية": "Basic package",
    "الباقة المميزة": "Premium package",
    "25 صورة معدلة": "25 edited photos",
    "تسليم رقمي سريع": "Fast digital delivery",
    "60 صورة معدلة بالكامل": "60 fully edited photos",
    "تعديل ألوان احترافي": "Professional color grading",
    "ساعتان": "2 hours",
    "يوم كامل": "Full day",
    "خلال ساعة": "Within an hour",
    "خلال ساعتين": "Within two hours",
    "خلال 30 دقيقة": "Within 30 minutes",
    // Currencies
    "ج.م": "EGP", "ر.س": "SAR", "د.إ": "AED", "ر.ق": "QAR", "د.ك": "KWD",
    "د.ب": "BHD", "ر.ع": "OMR", "ر.ي": "YER", "د.ع": "IQD", "ل.س": "SYP",
    "ل.ل": "LBP", "د.أ": "JOD", "شيكل": "ILS", "د.ل": "LYD", "د.ت": "TND",
    "د.ج": "DZD", "د.م": "MAD", "أوقية": "MRU", "ج.س": "SDG", "شلن": "SOS",
    "فرنك": "FR", "ليرة": "TRY", "ريال": "IRR",
    "جنيه مصري": "Egyptian pound", "ريال سعودي": "Saudi riyal", "درهم إماراتي": "UAE dirham",
    "ريال قطري": "Qatari riyal", "دينار كويتي": "Kuwaiti dinar", "دينار بحريني": "Bahraini dinar",
    "ريال عُماني": "Omani rial", "ريال يمني": "Yemeni rial", "دينار عراقي": "Iraqi dinar",
    "ليرة سورية": "Syrian pound", "ليرة لبنانية": "Lebanese pound", "دينار أردني": "Jordanian dinar",
    "شيكل إسرائيلي": "Israeli shekel", "دينار ليبي": "Libyan dinar", "دينار تونسي": "Tunisian dinar",
    "دينار جزائري": "Algerian dinar", "درهم مغربي": "Moroccan dirham", "أوقية موريتانية": "Mauritanian ouguiya",
    "جنيه سوداني": "Sudanese pound", "شلن صومالي": "Somali shilling", "فرنك جيبوتي": "Djiboutian franc",
    "فرنك قمري": "Comorian franc", "ليرة تركية": "Turkish lira", "ريال إيراني": "Iranian rial",
    "يورو": "Euro",
    "جنيه مصري (ج.م)": "Egyptian pound (EGP)",
    "ريال سعودي (ر.س)": "Saudi riyal (SAR)",
    "درهم إماراتي (د.إ)": "UAE dirham (AED)",
    // Countries
    "مصر": "Egypt", "السعودية": "Saudi Arabia", "الإمارات": "UAE", "قطر": "Qatar",
    "الكويت": "Kuwait", "البحرين": "Bahrain", "عُمان": "Oman", "اليمن": "Yemen",
    "العراق": "Iraq", "سوريا": "Syria", "لبنان": "Lebanon", "الأردن": "Jordan",
    "فلسطين": "Palestine", "ليبيا": "Libya", "تونس": "Tunisia", "الجزائر": "Algeria",
    "المغرب": "Morocco", "موريتانيا": "Mauritania", "السودان": "Sudan", "الصومال": "Somalia",
    "جيبوتي": "Djibouti", "جزر القمر": "Comoros", "تركيا": "Türkiye", "إيران": "Iran", "قبرص": "Cyprus",
    // Cities
    "القاهرة": "Cairo", "الجيزة": "Giza", "الإسكندرية": "Alexandria", "المنصورة": "Mansoura",
    "طنطا": "Tanta", "الزقازيق": "Zagazig", "بنها": "Banha", "بورسعيد": "Port Said",
    "الإسماعيلية": "Ismailia", "أسيوط": "Assiut", "الأقصر": "Luxor", "أسوان": "Aswan",
    "الغردقة": "Hurghada", "شرم الشيخ": "Sharm El Sheikh", "الساحل الشمالي": "North Coast",
    "الرياض": "Riyadh", "جدة": "Jeddah", "مكة المكرمة": "Makkah", "المدينة المنورة": "Madinah",
    "الدمام": "Dammam", "الخبر": "Khobar", "الطائف": "Taif", "تبوك": "Tabuk", "أبها": "Abha",
    "دبي": "Dubai", "أبوظبي": "Abu Dhabi", "الشارقة": "Sharjah", "عجمان": "Ajman",
    "رأس الخيمة": "Ras Al Khaimah", "الفجيرة": "Fujairah", "العين": "Al Ain",
    "الدوحة": "Doha", "الريان": "Al Rayyan", "الوكرة": "Al Wakrah", "الخور": "Al Khor", "لوسيل": "Lusail",
    "مدينة الكويت": "Kuwait City", "حولي": "Hawalli", "الفروانية": "Farwaniya", "الجهراء": "Jahra", "الأحمدي": "Ahmadi",
    "المنامة": "Manama", "المحرق": "Muharraq", "الرفاع": "Riffa", "مدينة عيسى": "Isa Town", "سترة": "Sitra",
    "مسقط": "Muscat", "صلالة": "Salalah", "صحار": "Sohar", "نزوى": "Nizwa", "عبري": "Ibri", "صور": "Sur",
    "صنعاء": "Sanaa", "عدن": "Aden", "تعز": "Taiz", "الحديدة": "Hodeidah", "إب": "Ibb", "المكلا": "Mukalla",
    "بغداد": "Baghdad", "البصرة": "Basra", "الموصل": "Mosul", "أربيل": "Erbil", "النجف": "Najaf",
    "كربلاء": "Karbala", "السليمانية": "Sulaymaniyah", "كركوك": "Kirkuk",
    "دمشق": "Damascus", "حلب": "Aleppo", "حمص": "Homs", "اللاذقية": "Latakia",
    "حماة": "Hama", "طرطوس": "Tartus", "درعا": "Daraa",
    "بيروت": "Beirut", "طرابلس": "Tripoli", "صيدا": "Sidon", "جونية": "Jounieh", "زحلة": "Zahle",
    "عمّان": "Amman", "إربد": "Irbid", "الزرقاء": "Zarqa", "العقبة": "Aqaba", "السلط": "Salt", "مادبا": "Madaba",
    "القدس": "Jerusalem", "رام الله": "Ramallah", "غزة": "Gaza", "نابلس": "Nablus",
    "الخليل": "Hebron", "بيت لحم": "Bethlehem", "جنين": "Jenin", "أريحا": "Jericho",
    "بنغازي": "Benghazi", "مصراتة": "Misrata", "الزاوية": "Zawiya", "سبها": "Sabha", "طبرق": "Tobruk",
    "صفاقس": "Sfax", "سوسة": "Sousse", "القيروان": "Kairouan", "بنزرت": "Bizerte",
    "قابس": "Gabes", "المنستير": "Monastir",
    "الجزائر العاصمة": "Algiers", "وهران": "Oran", "قسنطينة": "Constantine", "عنابة": "Annaba",
    "البليدة": "Blida", "سطيف": "Setif", "تلمسان": "Tlemcen",
    "الدار البيضاء": "Casablanca", "الرباط": "Rabat", "مراكش": "Marrakech", "أكادير": "Agadir",
    "طنجة": "Tangier", "فاس": "Fes", "مكناس": "Meknes", "وجدة": "Oujda",
    "نواكشوط": "Nouakchott", "نواذيبو": "Nouadhibou", "روصو": "Rosso", "كيفه": "Kiffa", "أطار": "Atar",
    "الخرطوم": "Khartoum", "أم درمان": "Omdurman", "بحري": "Bahri", "بورتسودان": "Port Sudan",
    "ود مدني": "Wad Madani", "الأبيض": "El Obeid", "كسلا": "Kassala",
    "مقديشو": "Mogadishu", "هرجيسا": "Hargeisa", "بوساسو": "Bosaso", "غاروي": "Garowe", "كيسمايو": "Kismayo",
    "مدينة جيبوتي": "Djibouti City", "علي صبيح": "Ali Sabieh", "دخيل": "Dikhil", "تجورة": "Tadjoura", "أوبوك": "Obock",
    "موروني": "Moroni", "موتسامودو": "Mutsamudu", "فومبوني": "Fomboni", "دوموني": "Domoni",
    "إسطنبول": "Istanbul", "أنقرة": "Ankara", "إزمير": "Izmir", "أنطاليا": "Antalya",
    "بورصة": "Bursa", "غازي عنتاب": "Gaziantep", "قونية": "Konya", "أضنة": "Adana",
    "طهران": "Tehran", "مشهد": "Mashhad", "أصفهان": "Isfahan", "شيراز": "Shiraz",
    "تبريز": "Tabriz", "قم": "Qom", "الأهواز": "Ahvaz", "كرمان": "Kerman",
    "نيقوسيا": "Nicosia", "ليماسول": "Limassol", "لارنكا": "Larnaca", "فاماغوستا": "Famagusta", "بافوس": "Paphos",
    // Showcase areas
    "التجمع الخامس": "Fifth Settlement", "كفر عبده": "Kafr Abdo", "الشيخ زايد": "Sheikh Zayed",
    "المعادي": "Maadi", "سيدي عبدالرحمن": "Sidi Abdel Rahman", "خليج نعمة": "Naama Bay",
    "نبّهني بمصور جديد": "Alert me about a new photographer",
    "🔔 نبّهني بمصور جديد": "🔔 Alert me about a new photographer",
    "فريق الإدارة": "Admin team",
    "المصور المميز (مقفولة)": "Featured photographer (locked)",
    "المصور المميز (المدفوع)": "Featured photographer (paid)",
    "⭐ المصور المميز": "⭐ Featured photographer",
    "⭐ المصور المميز (المدفوع)": "⭐ Featured photographer (paid)",
    "كود الدعوة ومستوى العلامة": "Invite code & badge level",
    "كود الدعوة بتاعك": "Your invite code",
    "نسخ الرابط": "Copy link",
    "ابعته لصحابك، وكل ما حد يسجل بيه دعواتك تزيد ولون علامتك يكبر: أصفر ثم أخضر ثم أزرق ثم بنفسجي ثم دهبي.": "Send it to your friends; every sign-up with it grows your invites and levels up your badge color: yellow, then green, blue, purple, then gold.",
    "حسابات جديدة": "New accounts",
    "إرسال رسالة ترحيب": "Send a welcome message",
    "رسالة ترحيب": "Welcome message",
    "تبعت رسالة الترحيب إزاي؟": "How should the welcome message be sent?",
    "📧 على الإيميل بس": "📧 Email only",
    "💬 رسالة دعم بس": "💬 Support message only",
    "📧💬 على الاتنين": "📧💬 Both",
    "رقم واتساب الدعم (بكود الدولة، فاضي = الزرار مخفي)": "Support WhatsApp number (with country code; empty = button hidden)",
    "كود دعوة صديق (اختياري)": "Friend's invite code (optional)",
    "بعتنا كود تأكيد من 6 أرقام على إيميلك. اكتبه هنا عشان حسابك يتأكد، الكود صالح 15 دقيقة.": "We sent a 6-digit confirmation code to your email. Enter it here to confirm your account; the code is valid for 15 minutes.",
    "بعدين": "Later",
    "الرقم القومي *": "National ID *",
    "14 رقمًا": "14 digits",
    "رجوع للمحادثات": "Back to chats",
    "الإيميل الشخصي": "Personal email",
    "رقم الموبايل (إجباري)": "Mobile number (required)",
    "اكتب رسالتك للمصور هنا...": "Write your message to the photographer here...",
    "جارٍ التحميل": "Loading",
    "Switch language / تبديل اللغة": "Switch language",
    "كادر — منصة المصورين": "Kadr — Photographers Platform",
    "كادر | منصة المصورين — ابحث عن مصور واحجز من غير رسوم": "Kadr | Photographers Platform — Find and book a photographer with no fees",
    "كادر منصة مجانية بتجمع المصورين والعملاء في مصر والوطن العربي ومن غير رسوم. فعّل الجافاسكربت لتصفح المنصة والحجز، أو افتح بروفايل مصور من القائمة:": "Kadr is a free platform bringing photographers and clients together in Egypt and the Arab world with no fees. Enable JavaScript to browse and book, or open a photographer profile from the list:",
    "نسخة التطبيق": "App version",
    "هننبهك هنا أول ما ينضم مصور جديد في منطقتك أو تخصصك اللي اخترته.": "We will alert you here as soon as a new photographer joins in your chosen area or specialty.",
    "📍 حدد مكاني تلقائيًا": "📍 Detect my place automatically",
    "أدمن": "Admin",
    "محرر": "Editor",
    "مشرف": "Moderator",
    "المالك": "Owner",
    "أقسام الحسابات": "Account sections",
    "أقل تقييم": "Minimum rating",
    "أي تقييم": "Any rating",
    "★ فأكثر": "★ and up",
    "قيّم المصور": "Rate the photographer",
    "★ قيّم المصور": "★ Rate the photographer",
    "التقييم للعملاء المسجلين بس.": "Ratings are for registered clients only.",
    "التقييم للعملاء المسجلين بس، سجّل الدخول بحساب عميل عشان تقيّم.": "Ratings are for registered clients only. Log in with a client account to rate.",
    "التقييمات غير متاحة على بروفايل العرض المبدئي.": "Reviews are not available on showcase profiles.",
    "ده بروفايلك، والتقييم مفتوح لعملائك من هنا.": "This is your profile; your clients can rate you from here.",
    "إدارة نشر بروفايلك": "Manage your profile visibility",
    "إظهار البروفايل": "Show profile",
    "إعادة نشر بروفايلي": "Republish my profile",
    "إيقاف مؤقت (إخفاء)": "Pause (hide)",
    "مخفية عن العملاء": "Hidden from clients",
    "إنشاء بروفايل المصور وفتح اللوحة": "Create photographer profile and open dashboard",
    "إنشاء بروفايل مصور لحسابك": "Create a photographer profile for your account",
    "ربط بروفايل موجود": "Link an existing profile",
    "لو بروفايلك موجود أصلًا على المنصة، اربطه بحسابك الحالي بدل إنشاء بروفايل جديد، وهيحتفظ بتوثيقه وباقاته وحجوزاته. للمالك: كل البروفايلات الحقيقية ظاهرة هنا بحالة ربطها، ويقدر ينقل بروفايله لحسابه حتى لو كان مرتبطًا بحساب تاني.": "If your profile already exists on the platform, link it to your current account instead of creating a new one; it will keep its verification, packages and bookings. For the owner: all real profiles are shown here with their link status, and you can move your profile to your account even if it was linked to another account.",
    "مرتبط بحسابك": "Linked to your account",
    "غير مرتبط بحساب": "Not linked to an account",
    "صورة البروفايل": "Profile photo",
    "تغيير الصورة": "Change photo",
    "رفع صورة": "Upload photo",
    "رفع وإدارة الصور": "Upload and manage photos",
    "▶ فيديو": "▶ Video",
    "فيديو جديد": "New video",
    "إزالة": "Remove",
    "إضافة": "Add",
    "تعديل": "Edit",
    "تكرار": "Duplicate",
    "رفض": "Reject",
    "تقييم": "Rating",
    "الرد": "Reply",
    "إضافة عضو إدارة": "Add admin member",
    "حفظ الدور": "Save role",
    "اكتب بريد العضو واختر دوره. لو لسه ما سجلش، الدعوة تتفعّل تلقائيًا أول ما يسجل بنفس البريد.": "Enter the member's email and choose their role. If they have not signed up yet, the invite activates automatically when they sign up with the same email.",
    "حساب المالك ثابت ولا يمكن تعديله أو حذفه.": "The owner account is fixed and cannot be edited or deleted.",
    "«الزوار الآن» لحظي: بيزيد وينقص في ثواني مع دخول وخروج الزوار. الرقم الكبير هو الزوار الفريدون، وتحته عدد الزيارات. الأرقام من أول تفعيل الإحصائيات، وتتحسب بمعرف عشوائي على الجهاز من غير تخزين IP أو بيانات شخصية.": "“Visitors now” is real-time: it rises and falls within seconds as visitors arrive and leave. The large number is unique visitors, with the number of visits below it. Figures count from when statistics were enabled, using a random device identifier without storing IPs or personal data.",
    "التنبيه بيتحفظ هنا على إجمالي الحسابات، على الدولة والمدينة والمنطقة والتخصص المختارين دلوقتي، وهنعرفك أول ما ينضم مصور جديد مطابق.": "The alert is saved here on Total accounts, for the currently selected country, city, area and specialty, and we will let you know as soon as a matching new photographer joins.",
    "لسه ما حفظتش تنبيهات. اختر منطقتك وتخصصك ودوس «نبّهني بمصور جديد هنا» من مربع إجمالي الحسابات في الداش بورد.": "You have not saved any alerts yet. Choose your area and specialty, then tap “Alert me about new photographers here” from the Total accounts box in the dashboard.",
    "لسه مفيش مصورين جداد مطابقين": "No matching new photographers yet",
    "لسه مفيش محادثات. افتح بروفايل أي مصور ودوس «مراسلة».": "No chats yet. Open any photographer's profile and tap “Message”.",
    "ابدأ المحادثة واسأل المصور عن موعدك وباقاته.": "Start the chat and ask the photographer about your date and packages.",
    "ابدأ المحادثة": "Start the chat",
    "مراسلة المصور": "Message the photographer",
    "كل المناطق": "All areas",
    "كل التخصصات": "All specialties",
    "السعر من": "Price from",
    "السعر لحد": "Price up to",
    "سعر الباقة الأساسية بالجنيه المصري": "Basic package price in Egyptian pounds",
    "سعر يوم (ج.م)": "Price per day (EGP)",
    "50 صورة معدلة\nتسليم خلال 3 أيام": "50 edited photos\nDelivery within 3 days",
    "اكتب نبذة قصيرة عن شغلك": "Write a short bio about your work",
    "افتح الباقات والأسعار": "Open packages and prices",
    "افتح الحجوزات": "Open bookings",
    "افتح تقييماتك": "Open your reviews",
    "علامة صفرا": "Yellow badge",
    "متعاون": "Cooperative",
    "مصور متعاون": "Cooperative photographer",
    "زائر متعاون": "Cooperative visitor",
    "مصور نشيط": "Active photographer",
    "زائر نشيط": "Active visitor",
    "مصور مؤثر": "Influential photographer",
    "زائر مؤثر": "Influential visitor",
    "مصور قوي": "Strong photographer",
    "زائر قوي": "Strong visitor",
    "مصور أسطورة": "Legend photographer",
    "زائر أسطورة": "Legend visitor",
    "صفرا": "yellow",
    "خضرا": "green",
    "زرقا": "blue",
    "بنفسجية": "purple",
    "بنفسجي": "purple",
    "دهبي": "gold",
    "✅ إيميل مؤكد": "✅ Email confirmed",
    "✉️ إيميل غير مؤكد": "✉️ Email not confirmed",
    "🟢 أونلاين": "🟢 Online",
    "⚪ أوف — لسه ما فتحش": "⚪ Offline — never opened yet",
    "عرض مصور": "View photographer",
    "إلغاء التمييز": "Cancel featured",
    "اعتماد بعد تأكيد الدفع": "Approve after payment is confirmed",
    "الخطة": "Plan",
    "المميزون حاليًا": "Currently featured",
    "لا توجد طلبات تمييز بعد": "No featured requests yet",
    "الطلب بيتراجع من الإدارة بعد تأكيد الدفع، والتمييز بيبدأ من وقت الاعتماد.": "The request is reviewed by the admin team after payment is confirmed, and featuring starts from approval.",
    "التفعيل محتاج خطوتين مع بعض: ضبط": "Activation needs two steps together: setting",
    "على السيرفر، وتشغيل الإعداد هنا مع تسعير خطة واحدة على الأقل. طول ما أي خطوة ناقصة، مفيش شارة ولا ترتيب ولا طلبات.": "on the server, and turning the setting on here with at least one priced plan. While any step is missing, there is no badge, ranking or requests.",
    "تشغيل إعداد المصور المميز": "Enable the featured photographer setting",
    "حفظ إعدادات التمييز": "Save featured settings",
    "طلب التمييز": "Request featuring",
    "اكتب بيانات التحويل بعد الدفع": "Enter the transfer details after payment",
    "ملاحظة الدفع (رقم التحويل مثلًا)": "Payment note (e.g. transfer number)",
    "ميّز بروفايلك عشان يظهر في أول نتائج البحث مع شارة «مصور مميز» طول مدة الخطة.": "Feature your profile so it appears first in search results with a “Featured photographer” badge for the plan duration.",
    "القاهرة الكبرى": "Greater Cairo",
    "اتبعت كود جديد على إيميلك": "A new code was sent to your email",
    "اتبعتت رسالة الترحيب في الدعم الفني": "The welcome message was sent in support chat",
    "اتبعتت رسالة الترحيب على الإيميل": "The welcome message was sent by email",
    "اتبعتت رسالة الترحيب في الدعم والإيميل": "The welcome message was sent in support chat and by email",
    "اتبعتت رسالة الترحيب في الدعم الفني، والإيميل لسه محتاج إعداد على السيرفر": "The welcome message was sent in support chat; email still needs server setup",
    "الإيميل لسه محتاج إعداد على السيرفر، فما اتبعتش": "Email still needs server setup, so it was not sent",
    "اتحذف التنبيه": "Alert deleted",
    "التنبيه ده محفوظ عندك من قبل": "You already saved this alert",
    "اتحفظ التنبيه! هنعرفك أول ما ينضم مصور جديد هنا": "Alert saved! We will let you know as soon as a new photographer joins here",
    "اتعملت نسخة من الباقة، عدّلها زي ما تحب": "Package duplicated — edit it as you like",
    "اكتب رقم موبايلك عشان نقدر نتواصل معاك": "Enter your mobile number so we can contact you",
    "تخصيص هوية المنصة متاح للمالك والأدمن فقط": "Customizing the platform branding is available to the owner and admins only",
    "تم إرسال طلب التمييز، هيتراجع بعد تأكيد الدفع": "Featured request sent; it will be reviewed after payment is confirmed",
    "تم إلغاء التمييز": "Featuring cancelled",
    "تم اعتماد التمييز": "Featuring approved",
    "المصور المميز بقى مفعّل": "Featured photographer is now enabled",
    "اتحفظت الإعدادات ولسه غير مفعّلة للزوار": "Settings saved; still not enabled for visitors",
    "تم إنشاء بروفايل المصور وربطه بحسابك!": "Photographer profile created and linked to your account!",
    "تم ربط بروفايلك الموجود بحسابك!": "Your existing profile was linked to your account!",
    "تم نقل بروفايلك لحسابك!": "Your profile was moved to your account!",
    "تم استرجاع الحساب": "Account restored",
    "تم استرجاع المصور": "Photographer restored",
    "تم تأكيد إيميلك ✅": "Your email is confirmed ✅",
    "تم تحديث الدور": "Role updated",
    "تم تحديث صورة البروفايل!": "Profile photo updated!",
    "تم حذف صورة البروفايل": "Profile photo deleted",
    "تم حذف الحساب نهائيًا": "Account permanently deleted",
    "تم حذف الحساب، ولسه موجود في المستخدمين بعلامة محذوف": "Account deleted; it remains in users with a deleted mark",
    "تم حذف المصور واتشال من قائمة المصورين، ولسه موجود في المستخدمين بعلامة محذوف": "Photographer deleted and removed from the photographers list; they remain in users with a deleted mark",
    "تم حذف بروفايل المصور نهائيًا": "Photographer profile permanently deleted",
    "تم رفض الطلب": "Request rejected",
    "تمت إزالة عضو الإدارة": "Admin member removed",
    "تمت إضافة عضو الإدارة": "Admin member added",
    "تم إرسال الدعوة، تتفعّل عند تسجيله بنفس البريد": "Invite sent; it activates when they sign up with the same email",
    "تمت إعادة نشر بروفايلك!": "Your profile was republished!",
    "تم إيقاف بروفايلك مؤقتًا": "Your profile was paused",
    "بروفايلك بقى ظاهر للعملاء": "Your profile is now visible to clients",
    "الباقة بقت ظاهرة للعملاء": "The package is now visible to clients",
    "تم إخفاء الباقة عن العملاء": "The package was hidden from clients",
    "تم تعديل الباقة بنجاح!": "Package updated successfully!",
    "حفظ تعديل الباقة": "Save package changes",
    "بروفايلك منشور وظاهر للعملاء. تقدر توقفه مؤقتًا أو تعيد نشره عشان يطلع فوق في ترتيب «الأحدث».": "Your profile is published and visible to clients. You can pause it or republish it to rise in the “Newest” order.",
    "بروفايلك موقوف مؤقتًا ومش ظاهر للعملاء دلوقتي. إعادة النشر هترجعه يظهر على طول.": "Your profile is paused and not visible to clients right now. Republishing will make it visible again right away.",
    "أكّدت استلام الدفع؟ الاعتماد هيبدأ التمييز فورًا.": "Have you confirmed receiving payment? Approval will start featuring immediately.",
    "البروفايل ده مرتبط بحساب تاني. تنقله لحسابك؟ هيحتفظ بتوثيقه وباقاته وحجوزاته.": "This profile is linked to another account. Move it to your account? It will keep its verification, packages and bookings.",
    "تحذف صورة البروفايل؟": "Delete the profile photo?",
    "توقف بروفايلك مؤقتًا؟ مش هيظهر للعملاء لحد ما تعيد نشره.": "Pause your profile? It will not appear to clients until you republish it.",
    "تحذف الباقة دي نهائيًا؟": "Permanently delete this package?",
    "تشوف تنبيهاتك": "see your alerts",
    "تشوف محادثاتك": "see your chats",
    "تحفظ تنبيه": "save an alert",
    "تراسل المصور": "message the photographer",
    "تسجيل الدخول والتقييم": "log in and rate",
    "إنت في أعلى مستوى: العلامة الدهبي!": "You are at the highest level: the gold badge!"
  };

  const I18N_PATTERNS = [
    [/^عرض (\d+) مصور$/, (m) => `Showing ${m[1]} photographers`],
    [/^معرض الأعمال \((\d+)\)$/, (m) => `Portfolio (${m[1]})`],
    [/^قائمة الأسعار \((\d+)\)$/, (m) => `Price list (${m[1]})`],
    [/^التقييمات \((\d+)\)$/, (m) => `Reviews (${m[1]})`],
    [/^المصورون \((\d+)\)$/, (m) => `Photographers (${m[1]})`],
    [/^كل الحجوزات \((\d+)\)$/, (m) => `All bookings (${m[1]})`],
    [/^كل الحجوزات \((\d+) جديد\)$/, (m) => `All bookings (${m[1]} new)`],
    [/^مراقبة التقييمات \((\d+)\)$/, (m) => `Review moderation (${m[1]})`],
    [/^تقييمك العام \((\d+)\)$/, (m) => `Your overall rating (${m[1]})`],
    [/^بناءً على (\d+) تقييم محفوظ$/, (m) => `Based on ${m[1]} saved reviews`],
    [/^(\d+) تقييم$/, (m) => `${m[1]} reviews`],
    [/^(\d+) نجوم$/, (m) => `${m[1]} stars`],
    [/^(\d+) سنوات خبرة$/, (m) => `${m[1]} years of experience`],
    [/^(\d+) ساعة$/, (m) => `${m[1]} hour(s)`],
    [/^(\d+) ساعات$/, (m) => `${m[1]} hours`],
    [/^الرد (.+)$/, (m) => `Responds ${tr(m[1])}`],
    [/^لوحة تحكم المصور — (.+)$/, (m) => `Photographer dashboard — ${m[1]}`],
    [/^أهلاً بك يا (.+)!$/, (m) => `Welcome, ${m[1]}!`],
    [/^تم نسخ الرقم: (.+)$/, (m) => `Number copied: ${m[1]}`],
    [/^تم نسخ الإيميل: (.+)$/, (m) => `Email copied: ${m[1]}`],
    [/^(.+) \(خروج\)$/, (m) => `${m[1]} (Log out)`],
    [/^نسخة التطبيق ([\d.]+)$/, (m) => `App version ${m[1]}`],
    [/^تم تحديد موقعك: (.+?)، (.+)$/, (m) => `Location detected: ${tr(m[1])}, ${tr(m[2])}`],
    [/^(.+) · عرض مبدئي$/, (m) => `${tr(m[1])} · Showcase profile`],
    [/^(.+) · بروفايل عرض مبدئي مؤقت$/, (m) => `${tr(m[1])} · Temporary showcase profile`],
    [/^(.+) \(\+(\d+)\)$/, (m) => `${tr(m[1])} (+${m[2]})`],
    [/^· التقييم: ([\d.]+) ★ \((\d+)\)$/, (m) => `· Rating: ${m[1]} ★ (${m[2]})`],
    [/^· (محجوز|مشغول) \((.*)\)$/, (m) => `· ${tr(m[1])}${m[2] ? ` (${m[2]})` : ""}`],
    [/^(.+?) · (.+?) — (.+)$/, (m) => `${tr(m[1])} · ${tr(m[2])} — ${tr(m[3])}`],
    [/^(.+?) · (.+)$/, (m) => `${tr(m[1])} · ${tr(m[2])}`],
    [/^⭐ مصور مميز · (.+)$/, (m) => `⭐ Featured photographer · ${tr(m[1])}`],
    [/^سجّل الدخول الأول عشان (.+)$/, (m) => `Log in first to ${tr(m[1])}`],
    [/^تم تحديد مكانك: (.+?)، (.+)$/, (m) => `Location detected: ${tr(m[1])}, ${tr(m[2])}`],
    [/^⚪ أوف · آخر نشاط (.+)$/, (m) => `⚪ Offline · Last active ${m[1]}`],
    [/^مميز حاليًا حتى (.+)$/, (m) => `Currently featured until ${m[1]}`],
    [/^مساحتك الإجمالية: ([\d.]+) من (\d+) ميجابايت \(المتبقي ([\d.]+)\)$/, (m) => `Your total storage: ${m[1]} of ${m[2]} MB (${m[3]} left)`],
    [/^المساحة الإجمالية: (\d+) ميجابايت \(المستخدم ([\d.]+) والمتبقي ([\d.]+)\)$/, (m) => `Total storage: ${m[1]} MB (${m[2]} used, ${m[3]} left)`],
    [/^تم تحديث مساحة المصور الإجمالية لـ (\d+) ميجابايت$/, (m) => `Photographer's total storage updated to ${m[1]} MB`],
    [/^تمت إضافة (\d+) ميجا، مساحة المصور الإجمالية بقت (\d+) ميجابايت$/, (m) => `Added ${m[1]} MB; photographer's total storage is now ${m[2]} MB`],
    [/^\+(\d+) ميجا$/, (m) => `+${m[1]} MB`],
    [/^\+([\d.]+) جيجا \((\d+) ميجا\)$/, (m) => `+${m[1]} GB (${m[2]} MB)`],
    [/^حجم الفيديو يجب ألا يتجاوز (\d+) ميجابايت$/, (m) => `Video size must not exceed ${m[1]} MB`],
    [/^حجم الصورة يجب ألا يتجاوز (\d+) ميجابايت$/, (m) => `Photo size must not exceed ${m[1]} MB`],
    [/^حجم الملف يجب ألا يتجاوز (\d+) ميجابايت$/, (m) => `File size must not exceed ${m[1]} MB`],
    [/^ينتهي: (.+)$/, (m) => `Ends: ${m[1]}`],
    [/^(\d+) يوم · (.+)$/, (m) => `${m[1]} days · ${tr(m[2])}`],
    [/^(\d+) يوم — (.+)$/, (m) => `${m[1]} days — ${tr(m[2])}`],
    [/^مصور جديد: (.+)$/, (m) => `New photographer: ${m[1]}`],
    [/^انت مسجل دخول بالفعل يا (.+?)، وجلستك كما هي ولم يتم تسجيل خروجك\. أنشئ بروفايل مصور مرتبطًا بحسابك الحالي من هنا، من غير حساب تاني\.$/, (m) => `You are already logged in, ${m[1]}, and your session is unchanged. Create a photographer profile linked to your current account from here, without a second account.`],
    [/^الرقم القومي: (.+)$/, (m) => `National ID: ${m[1]}`],
    [/^بيانات التواصل: (.+)$/, (m) => `Contact details: ${m[1]}`],
    [/^تاريخ التسجيل: (.+)$/, (m) => `Registration date: ${m[1]}`],
    [/^حذف المصور «(.+)»؟ هيتشال من قائمة المصورين والموقع العام والبحث والحجز، ويفضل موجود في قائمة المستخدمين بعلامة حمراء «محذوف» وتقدر تسترجعه من هناك\.$/, (m) => `Delete photographer “${m[1]}”? They will be removed from the photographers list, the public site, search and booking, and will remain in the users list with a red “Deleted” mark so you can restore them.`],
    [/^حذف حساب «(.+)»؟ هيتشال من قائمة المصورين والموقع العام والبحث والحجز ومش هيقدر يسجل دخول ولا يسجل تاني بنفس الإيميل أو الموبايل، ويفضل ظاهر هنا بعلامة حمراء «محذوف» وتقدر تسترجعه\.$/, (m) => `Delete account “${m[1]}”? It will be removed from the photographers list, the public site, search and booking, and they will not be able to log in or sign up again with the same email or mobile. It will remain here with a red “Deleted” mark so you can restore it.`],
    [/^حذف نهائي لحساب «(.+)»؟ ده حذف كامل لا يمكن التراجع عنه، والحجوزات التاريخية هتفضل محفوظة بشكل مجهول\.$/, (m) => `Permanently delete account “${m[1]}”? This is a complete deletion that cannot be undone, and historical bookings will remain saved anonymously.`],
    [/^حذف نهائي لبروفايل المصور «(.+)»؟ ده حذف كامل لا يمكن التراجع عنه، والحجوزات التاريخية هتفضل محفوظة بشكل مجهول\.$/, (m) => `Permanently delete photographer profile “${m[1]}”? This is a complete deletion that cannot be undone, and historical bookings will remain saved anonymously.`]
  ];

  function currentLang() {
    return localStorage.getItem(LS_LANG) === "en" ? "en" : "ar";
  }

  function tr(text) {
    if (currentLang() !== "en" || typeof text !== "string") return text;
    const trimmed = text.trim();
    if (!trimmed || !/[\u0600-\u06FF]/.test(trimmed)) return text;
    if (I18N_EN[trimmed]) return text.replace(trimmed, I18N_EN[trimmed]);
    const prefixed = trimmed.match(/^([^\u0600-\u06FF]+)([\u0600-\u06FF].*)$/);
    if (prefixed && I18N_EN[prefixed[2].trim()]) {
      return text.replace(trimmed, prefixed[1] + I18N_EN[prefixed[2].trim()]);
    }
    if (trimmed.includes("، ")) {
      const parts = trimmed.split("، ").map((part) => tr(part));
      if (parts.some((part, i) => part !== trimmed.split("، ")[i])) {
        return text.replace(trimmed, parts.join(", "));
      }
    }
    for (const [re, fn] of I18N_PATTERNS) {
      const m = trimmed.match(re);
      if (m) return text.replace(trimmed, fn(m));
    }
    return text;
  }

  // Translate every rendered text node / label attribute in place. Option
  // values, input values and user-entered data stay untouched.
  function translateDom(root = document.body) {
    if (currentLang() !== "en" || !root) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        const tag = node.parentElement?.tagName;
        return tag === "SCRIPT" || tag === "STYLE" ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT;
      }
    });
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    for (const node of nodes) {
      const next = tr(node.nodeValue);
      if (next !== node.nodeValue) node.nodeValue = next;
    }
    root.querySelectorAll?.("[placeholder], [title], [aria-label]").forEach((el) => {
      for (const attr of ["placeholder", "title", "aria-label"]) {
        const val = el.getAttribute(attr);
        if (val) {
          const next = tr(val);
          if (next !== val) el.setAttribute(attr, next);
        }
      }
    });
  }

  function applyLanguage() {
    const lang = currentLang();
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "en" ? "ltr" : "rtl";
    const btn = document.getElementById("lang-toggle-btn");
    if (btn) btn.textContent = lang === "en" ? "العربية" : "English";
    if (lang === "en") {
      document.title = "Kadr | Photographers Platform — Find & Book a Photographer, No Fees";
      document.querySelector('meta[name="description"]')?.setAttribute("content",
        "Kadr is a free platform connecting photographers and clients across Egypt and the Arab world: find a photographer in your city, see their work, packages and reviews, and book with no fees.");
      translateDom();
      // Views re-render via innerHTML; keep translating whatever appears.
      let queued = false;
      const observer = new MutationObserver(() => {
        if (queued) return;
        queued = true;
        requestAnimationFrame(() => { queued = false; translateDom(); });
      });
      observer.observe(document.body, { childList: true, subtree: true });
    }
  }


  const CATEGORIES = [
    { id: "all", label: "الكل" },
    { id: "weddings", label: "أفراح ومناسبات" },
    { id: "portrait", label: "بورتريه وفاشون" },
    { id: "products", label: "منتجات وتجاري" },
    { id: "family", label: "أطفال وعائلات" },
    { id: "architecture", label: "عقارات ومعمار" },
    { id: "events", label: "فعاليات وحفلات" }
  ];

  const specialtyPicker = (name, selected = ["weddings"]) => `<div class="specialty-picker" id="${name}">${CATEGORIES.filter((c) => c.id !== "all").map((c) => `<label class="chip specialty-chip"><input type="checkbox" value="${c.id}" ${selected.includes(c.id) ? "checked" : ""} /> ${esc(c.label)}</label>`).join("")}</div>`;
  const selectedSpecialties = (name) => [...document.querySelectorAll(`#${name} input[type="checkbox"]:checked`)].map((x) => x.value);
  const specialtiesLabel = (p) => (p.specialties?.length ? p.specialties : [p.specialty]).map((id) => CATEGORIES.find((c) => c.id === id)?.label || id).join("، ");
  const areasFor = (countryCode, city) => countryByCode(countryCode)?.areas_by_city?.[city] || [];
  const fillAreaSelect = (selectId, otherId, countryCode, city, current = "") => {
    const sel = document.getElementById(selectId); const other = document.getElementById(otherId);
    if (!sel) return;
    // Greater Cairo covers the whole metro area: no area box at all.
    const noArea = city === "القاهرة الكبرى";
    const field = sel.closest(".form-field");
    if (field) field.hidden = noArea;
    if (noArea) { sel.innerHTML = `<option value="" selected></option>`; if (other) { other.hidden = true; other.value = ""; } return; }
    const areas = areasFor(countryCode, city);
    const isOther = current && !areas.includes(current);
    sel.innerHTML = areas.map((a) => `<option value="${esc(a)}" ${a === current ? "selected" : ""}>${esc(a)}</option>`).join("") + `<option value="__other__" ${isOther || !areas.length ? "selected" : ""}>منطقة أخرى…</option>`;
    if (other) { other.hidden = sel.value !== "__other__"; if (isOther) other.value = current; }
  };
  const areaValue = (selectId, otherId) => {
    const sel = document.getElementById(selectId);
    return sel?.value === "__other__" ? document.getElementById(otherId)?.value.trim() || "" : sel?.value || "";
  };

  // Fallback only; the canonical 25-country list comes from /api/settings.
  const FALLBACK_COUNTRIES = [
    { code: "EG", name: "مصر", dial_code: "20", currency: "EGP", cities: ["القاهرة الكبرى", "القاهرة", "الجيزة", "الإسكندرية", "المنصورة", "شرم الشيخ", "الساحل الشمالي"] },
    { code: "SA", name: "السعودية", dial_code: "966", currency: "SAR", cities: ["الرياض", "جدة", "الدمام"] },
    { code: "AE", name: "الإمارات", dial_code: "971", currency: "AED", cities: ["دبي", "أبوظبي", "الشارقة"] }
  ];
  const countries = () => state.settings.countries?.length ? state.settings.countries : FALLBACK_COUNTRIES;
  const countryByCode = (code) => countries().find((c) => c.code === code) || countries()[0];
  const locationLabel = (p) => `${p.country_name || countryByCode(p.country).name} · ${p.city}${p.area ? " — " + p.area : ""}`;

  // ---- Auto location (like Noon/Olx) ----
  // Ask for the browser location permission once, match the nearest
  // supported country/city ON THIS DEVICE from the public city
  // coordinates in /api/settings, and pre-select the filters. Precise
  // coordinates are never sent to or stored on the server. Declining
  // (or picking manually) is remembered and never re-asked.
  function nearestSupportedCity(lat, lng, maxKm = 700) {
    let best = null;
    for (const c of countries()) {
      for (const [city, coords] of Object.entries(c.city_coords || {})) {
        const p1 = lat * Math.PI / 180, p2 = coords[0] * Math.PI / 180;
        const dp = (coords[0] - lat) * Math.PI / 180;
        const dl = (coords[1] - lng) * Math.PI / 180;
        const a = Math.sin(dp / 2) ** 2 + Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2) ** 2;
        const km = 6371 * 2 * Math.asin(Math.sqrt(a));
        if (!best || km < best.km) best = { country: c.code, city, km };
      }
    }
    return best && best.km <= maxKm ? best : null;
  }
  function saveLocationChoice(source) {
    state.locationSource = source;
    try { localStorage.setItem(LS_LOCATION, JSON.stringify({ country: state.country, city: state.city, source })); } catch {}
  }
  async function detectLocation() {
    if (!navigator.geolocation || state.detectingLocation) return;
    state.detectingLocation = true;
    if (state.view === "explore" || state.view === "favorites") renderDirectory();
    try {
      const pos = await new Promise((resolve, reject) =>
        navigator.geolocation.getCurrentPosition(resolve, reject, { timeout: 10000, maximumAge: 600000 }));
      const hit = nearestSupportedCity(pos.coords.latitude, pos.coords.longitude);
      state.showLocationBanner = false;
      if (!hit) {
        saveLocationChoice("dismissed");
        toast("موقعك بعيد عن الدول المتاحة حاليًا، اختر دولتك ومدينتك يدويًا");
      } else {
        state.country = hit.country;
        state.city = hit.city;
        saveLocationChoice("auto");
        toast(`تم تحديد موقعك: ${hit.city}، ${countryByCode(hit.country).name}`);
        await loadPhotographers().catch(() => {});
      }
    } catch {
      // Permission denied or unavailable: keep manual choice, don't nag.
      state.showLocationBanner = false;
      saveLocationChoice("dismissed");
      toast("تعذر تحديد موقعك، اختر دولتك ومدينتك يدويًا");
    } finally {
      state.detectingLocation = false;
      if (state.view === "explore" || state.view === "favorites") renderDirectory();
    }
  }
  function nearestSupportedArea(countryCode, city, lat, lng, maxKm = 60) {
    let best = null;
    for (const [area, coords] of Object.entries(countryByCode(countryCode)?.area_coords?.[city] || {})) {
      const p1 = lat * Math.PI / 180, p2 = coords[0] * Math.PI / 180;
      const dp = (coords[0] - lat) * Math.PI / 180;
      const dl = (coords[1] - lng) * Math.PI / 180;
      const a = Math.sin(dp / 2) ** 2 + Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2) ** 2;
      const km = 6371 * 2 * Math.asin(Math.sqrt(a));
      if (!best || km < best.km) best = { area, km };
    }
    return best && best.km <= maxKm ? best.area : "";
  }
  // Profile-form location button: one tap fills country + city + area
  // in the form (prefix "dp" = edit profile, "cp" = create profile).
  // Coordinates are matched on this device only, never sent anywhere;
  // nothing is saved until the photographer presses save.
  async function detectProfileLocation(prefix) {
    const btn = document.getElementById(`${prefix}-detect-location-btn`);
    if (!navigator.geolocation) { toast("تعذر تحديد موقعك، اختر دولتك ومدينتك يدويًا"); return; }
    if (btn) { btn.disabled = true; btn.textContent = "جاري تحديد موقعك…"; }
    try {
      const pos = await new Promise((resolve, reject) =>
        navigator.geolocation.getCurrentPosition(resolve, reject, { timeout: 10000, maximumAge: 600000 }));
      const hit = nearestSupportedCity(pos.coords.latitude, pos.coords.longitude);
      if (!hit) { toast("موقعك بعيد عن الدول المتاحة حاليًا، اختر دولتك ومدينتك يدويًا"); return; }
      const countrySel = document.getElementById(`${prefix}-country`);
      const citySel = document.getElementById(`${prefix}-city`);
      countrySel.value = hit.country;
      citySel.innerHTML = countryByCode(hit.country).cities.map((c) => `<option value="${esc(c)}">${esc(c)}</option>`).join("") + `<option value="__other__">مدينة أخرى…</option>`;
      citySel.value = hit.city;
      const cityOther = document.getElementById(`${prefix}-city-other`);
      if (cityOther) cityOther.hidden = true;
      const area = nearestSupportedArea(hit.country, hit.city, pos.coords.latitude, pos.coords.longitude);
      fillAreaSelect(`${prefix}-area`, `${prefix}-area-other`, hit.country, hit.city, area);
      toast(`تم تحديد مكانك: ${area ? area + "، " : ""}${hit.city}، ${countryByCode(hit.country).name}`);
    } catch {
      toast("تعذر تحديد موقعك، اختر دولتك ومدينتك يدويًا");
    } finally {
      if (btn) { btn.disabled = false; btn.textContent = "📍 حدد مكاني تلقائيًا"; }
    }
  }
  async function initLocationPrompt() {
    if (savedLocation || !navigator.geolocation) return;
    let perm = "prompt";
    try { perm = (await navigator.permissions.query({ name: "geolocation" })).state; } catch {}
    if (perm === "granted") { detectLocation(); return; }
    if (perm === "denied") { saveLocationChoice("dismissed"); return; }
    state.showLocationBanner = true;
    if (state.view === "explore" || state.view === "favorites") renderDirectory();
  }

  const STATUS_MAP = {
    pending: { label: "قيد الانتظار", cls: "status-pending" },
    confirmed: { label: "مؤكد", cls: "status-confirmed" },
    completed: { label: "مكتمل", cls: "status-completed" },
    cancelled: { label: "ملغي", cls: "status-cancelled" }
  };

  const ICONS = {
    star: `<svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="m12 2 3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>`,
    heart: (f) => `<svg width="17" height="17" viewBox="0 0 24 24" fill="${f ? "currentColor" : "none"}" stroke="currentColor" stroke-width="2"><path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/></svg>`,
    pin: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>`,
    phone: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>`,
    whatsapp: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/></svg>`,
    verified: `<svg class="verified-icon" width="16" height="16" viewBox="0 0 24 24" fill="currentColor"><path d="M12 2 14.8 4.2l3.5-.1 1 3.4 2.9 2-1.1 3.3 1.1 3.3-2.9 2-1 3.4-3.5-.1L12 22l-2.8-2.2-3.5.1-1-3.4-2.9-2L2.9 11.2 1.8 7.9l2.9-2 1-3.4 3.5.1L12 2Zm-1.1 13.7 5.2-5.2-1.4-1.4-3.8 3.8-1.9-1.9-1.4 1.4 3.3 3.3Z"/></svg>`,
    check: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4"><path d="M20 6 9 17l-5-5"/></svg>`,
    search: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>`,
    copy: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect width="14" height="14" x="8" y="8" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/></svg>`,
    back: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m9 18 6-6-6-6"/></svg>`,
    clock: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>`,
    camera: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/></svg>`,
    share: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.59 13.51 6.83 3.98M15.41 6.51l-6.82 3.98"/></svg>`,
    qr: `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M14 14h3v3h-3zM21 14v.01M14 21v.01M18 18h3v3h-3z"/></svg>`,
    cooperative: `<svg class="cooperative-icon" width="16" height="16" viewBox="0 0 24 24" fill="#f5c518" aria-label="علامة صفرا"><path d="M12 2 14.8 4.2l3.5-.1 1 3.4 2.9 2-1.1 3.3 1.1 3.3-2.9 2-1 3.4-3.5-.1L12 22l-2.8-2.2-3.5.1-1-3.4-2.9-2L2.9 11.2 1.8 7.9l2.9-2 1-3.4 3.5.1L12 2Zm-1.1 13.7 5.2-5.2-1.4-1.4-3.8 3.8-1.9-1.9-1.4 1.4 3.3 3.3Z"/></svg>`
  };
  // Five-colour strength badge: yellow -> green -> blue -> purple -> gold
  // as more friends register with the invite code (5/10/20/50/100).
  const BADGE_COLORS = { yellow: "#f5c518", green: "#22a355", blue: "#2f7fe0", purple: "#8b4fd8", gold: "#d99a16" };
  const coopIcon = (color) => ICONS.cooperative.replace("#f5c518", BADGE_COLORS[color] || BADGE_COLORS.yellow);
  const coopBadge = (on, label, color) => on
    ? `<span class="cooperative-badge badge-${esc(color || "yellow")}" title="${esc(label || "متعاون")}">${coopIcon(color)} ${esc(label || "متعاون")}</span>` : "";

  const savedViewState = (() => { try { return JSON.parse(localStorage.getItem(LS_VIEW) || "{}"); } catch { return {}; } })();
  // Saved country/city choice (auto-detected or manual). Only the chosen
  // country/city names are kept on the device — never raw coordinates.
  const savedLocation = (() => { try { return JSON.parse(localStorage.getItem(LS_LOCATION) || "null"); } catch { return null; } })();
  const savedToken = localStorage.getItem(LS_TOKEN) || "";
  const savedUser = savedToken ? (() => { try { return JSON.parse(localStorage.getItem(LS_USER) || "null"); } catch { return null; } })() : null;
  const state = {
    view: ["explore", "favorites", "bookings", "dashboard", "admin"].includes(savedViewState.view) ? savedViewState.view : "explore",
    selectedId: null,
    selectedProfile: null,
    profileTab: "portfolio",
    dashTab: savedViewState.dashTab || "profile",
    adminTab: savedViewState.adminTab || "photographers",
    query: "",
    category: "all",
    country: savedLocation?.country || "all",
    city: savedLocation?.city || "الكل",
    locationSource: savedLocation?.source || "",
    showLocationBanner: false,
    detectingLocation: false,
    sort: "rating",
    area: "",
    minPrice: "",
    maxPrice: "",
    verifiedOnly: false,
    minRating: "",
    chatData: null,
    chatThread: null,
    alertsData: null,
    editingPackageId: null,
    availMonth: null,
    availSelected: [],
    token: savedToken,
    // Cached profile renders the correct chrome immediately on refresh;
    // it is revalidated against /api/auth/me before first render.
    user: savedUser,
    authReady: !savedToken,
    photographers: [],
    bookings: [],
    dashData: null,
    adminData: null,
    teamData: null,
    accountsData: null,
    visitorsData: null,
    supportData: null,
    featuredData: null,
    adminFeaturedData: null,
    adminSupportData: null,
    adminSupportThread: null,
    accountQuery: "",
    accountSection: "all",
    favorites: new Set(JSON.parse(localStorage.getItem(LS_FAVS) || "[]")),
    settings: {
      brand_name: "كادر",
      brand_subtitle: "منصة المصورين",
      currency: "EGP",
      theme: "bronze",
      currencies: {
        EGP: { code: "EGP", symbol: "ج.م", rate: 1.0 },
        SAR: { code: "SAR", symbol: "ر.س", rate: 0.076 },
        AED: { code: "AED", symbol: "د.إ", rate: 0.074 }
      },
      themes: {
        bronze: { accent: "#b87c32", accent_dark: "#d9a056" },
        emerald: { accent: "#1b7a5a", accent_dark: "#34b88a" },
        sapphire: { accent: "#2557a7", accent_dark: "#5c92eb" },
        terracotta: { accent: "#b2503b", accent_dark: "#e07b65" }
      }
    },
    draftTheme: "bronze",
    draftStars: 5,
    bookingTarget: null,
    lightboxItems: [],
    lightboxIndex: 0
  };

  let refreshRegCountries = () => {};
  const esc = (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");

  function currencyMeta() {
    return state.settings.currencies?.[state.settings.currency] || { symbol: "ج.م", rate: 1 };
  }

  function convertPrice(egp) {
    return Math.round((Number(egp) || 0) * currencyMeta().rate);
  }

  function displaySymbol() {
    const meta = currencyMeta();
    return currentLang() === "en" ? (meta.code || tr(meta.symbol)) : meta.symbol;
  }

  function fmtPricePlain(egp) {
    return new Intl.NumberFormat("en-US").format(convertPrice(egp)) + " " + displaySymbol();
  }

  function fmtPriceHtml(egp) {
    const val = new Intl.NumberFormat("en-US").format(convertPrice(egp));
    return `<span class="ltr-num">${val}</span> ${esc(displaySymbol())}`;
  }

  function toast(msg) {
    const el = document.getElementById("toast");
    el.textContent = tr(msg);
    el.classList.add("show");
    clearTimeout(toast._t);
    toast._t = setTimeout(() => el.classList.remove("show"), 2600);
  }

  async function api(path, opts = {}) {
    const headers = { ...(opts.headers || {}) };
    if (state.token) headers["Authorization"] = `Bearer ${state.token}`;
    if (opts.body && !(opts.body instanceof FormData)) {
      headers["Content-Type"] = "application/json";
    }
    const res = await fetch(path, {
      ...opts,
      headers,
      body: opts.body instanceof FormData ? opts.body : opts.body ? JSON.stringify(opts.body) : undefined
    });
    let data = {};
    try { data = await res.json(); } catch {}
    if (!res.ok) { const err = new Error(tr(data.detail || "حدث خطأ غير متوقع")); err.status = res.status; throw err; }
    return data;
  }

  // Privacy-light visitor counting: a random id kept on this device,
  // pinged on arrival (once per session as a new visit), then every
  // 5 seconds while the page is visible, with a leaving ping on
  // hide/close — so "visitors now" is real-time. Only a hash is stored.
  function visitorId() {
    try {
      let id = localStorage.getItem(LS_VISITOR);
      if (!id) {
        id = (window.crypto?.randomUUID ? window.crypto.randomUUID() : `v${Date.now()}-${Math.random().toString(36).slice(2)}${Math.random().toString(36).slice(2)}`).replace(/-/g, "");
        localStorage.setItem(LS_VISITOR, id);
      }
      return id;
    } catch { return ""; }
  }
  async function pingVisit(newVisit, leaving = false) {
    const id = visitorId();
    if (!id || (!leaving && document.visibilityState !== "visible")) return;
    try { await api("/api/visit", { method: "POST", keepalive: !!leaving, body: { visitor_id: id, source: "web", new_visit: !!newVisit, leaving: !!leaving } }); } catch {}
  }
  // Count one opening of a photographer's profile (the photographer
  // sees how many people visited). Same random device id; the server
  // stores only a hash and ignores the owner's own openings.
  async function pingProfileVisit(id) {
    const vid = visitorId();
    if (!vid || !id) return;
    try { await api(`/api/photographers/${id}/visit`, { method: "POST", body: { visitor_id: vid, source: "web" } }); } catch {}
  }
  function startVisitorPing() {
    let started = false;
    try { started = sessionStorage.getItem("kadr_visit_started") === "1"; sessionStorage.setItem("kadr_visit_started", "1"); } catch {}
    pingVisit(!started);
    setInterval(() => pingVisit(false), 5000);
    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState === "visible") pingVisit(false);
      else pingVisit(false, true);
    });
    window.addEventListener("pagehide", () => pingVisit(false, true));
  }


  // Support chat: guests get a random on-device id (server stores only
  // its hash); signed-in users are identified by their account.
  function supportGuestId() {
    try {
      let id = localStorage.getItem(LS_SUPPORT_GUEST);
      if (!id) {
        id = (window.crypto?.randomUUID ? window.crypto.randomUUID() : `s${Date.now()}-${Math.random().toString(36).slice(2)}${Math.random().toString(36).slice(2)}`).replace(/-/g, "");
        localStorage.setItem(LS_SUPPORT_GUEST, id);
      }
      return id;
    } catch { return ""; }
  }
  function supportMsgHtml(m, mineType) {
    const mine = m.sender_type === mineType;
    const when = (m.created_at || "").slice(0, 16).replace("T", " ");
    // «Seen» ticks on my own messages: ✓ sent, ✓✓ seen by the other side.
    const seen = !!(m.seen || m.read_at);
    const ticks = mine
      ? ` <span class="support-ticks${seen ? " seen" : ""}" title="${esc(tr(seen ? "اتشافت" : "اتبعتت"))}" aria-label="${esc(tr(seen ? "اتشافت" : "اتبعتت"))}">${seen ? "✓✓" : "✓"}</span>`
      : "";
    return `<div class="support-msg ${mine ? "mine" : "theirs"}">${esc(m.body)}<small>${mine ? tr("أنت") : tr("فريق كادر")} · <span class="ltr-num">${esc(when)}</span>${ticks}</small></div>`;
  }
  function renderSupportMessages() {
    const box = document.getElementById("support-messages");
    if (!box) return;
    const msgs = state.supportData?.messages || [];
    box.innerHTML = msgs.length ? msgs.map((m) => supportMsgHtml(m, "user")).join("")
      : `<div class="empty-state"><p>${tr("لسه مفيش رسائل، ابعت أول رسالة")}</p></div>`;
    box.scrollTop = box.scrollHeight;
    const nameInput = document.getElementById("support-name");
    if (nameInput) nameInput.hidden = !!state.user || !!state.supportData?.conversation;
    // Guests must leave a mobile number (mandatory) and may add a
    // personal email; signed-in users send their account email
    // automatically, so no contact fields for them.
    const conv = state.supportData?.conversation;
    for (const [id, val] of [["support-phone", conv?.contact_phone], ["support-email", conv?.contact_email]]) {
      const el = document.getElementById(id);
      if (!el) continue;
      el.hidden = !!state.user;
      if (val && !el.value) el.value = val;
    }
  }
  function renderSupportBadge(count) {
    const n = Number(count) || 0;
    for (const id of ["support-unread-badge", "drawer-support-badge"]) {
      const el = document.getElementById(id);
      if (!el) continue;
      el.textContent = n > 99 ? "99+" : String(n);
      el.hidden = n <= 0;
    }
  }
  async function refreshSupportUnread() {
    refreshChatAlertsBadges();
    if (document.visibilityState !== "visible") return;
    if (!document.getElementById("support-modal")?.hidden) return;
    try {
      const data = await api(`/api/support/unread?guest_id=${encodeURIComponent(supportGuestId())}`);
      renderSupportBadge(data.unread);
    } catch {}
  }
  let supportUnreadPoll = null;
  function startSupportUnreadPoll() {
    if (supportUnreadPoll) return;
    refreshSupportUnread();
    supportUnreadPoll = setInterval(refreshSupportUnread, 15000);
    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState === "visible") refreshSupportUnread();
    });
  }
  async function loadSupport() {
    try {
      state.supportData = await api(`/api/support/conversation?guest_id=${encodeURIComponent(supportGuestId())}`);
    } catch { state.supportData = state.supportData || { conversation: null, messages: [] }; }
    renderSupportMessages();
    // Opening the chat marks replies read on the server: badge clears.
    renderSupportBadge(0);
    return state.supportData;
  }
  let supportPoll = null;
  async function openSupport() {
    openModal("support-modal");
    await loadSupport();
    clearInterval(supportPoll);
    supportPoll = setInterval(() => {
      if (document.getElementById("support-modal").hidden) { clearInterval(supportPoll); return; }
      loadSupport();
    }, 15000);
    document.getElementById("support-input")?.focus();
  }
  async function sendSupport() {
    const input = document.getElementById("support-input");
    const body = input.value.trim();
    if (!body) { toast("اكتب رسالتك الأول"); return; }
    const phone = document.getElementById("support-phone")?.value.trim() || "";
    if (!state.user && !phone) { toast("اكتب رقم موبايلك عشان نقدر نتواصل معاك"); return; }
    try {
      state.supportData = await api("/api/support/messages", {
        method: "POST",
        body: {
          body,
          guest_id: supportGuestId(),
          name: document.getElementById("support-name")?.value.trim() || "",
          phone,
          email: document.getElementById("support-email")?.value.trim() || "",
          website: document.getElementById("support-website")?.value || ""
        }
      });
      input.value = "";
      renderSupportMessages();
      toast("تم إرسال رسالتك، هنرد عليك هنا");
    } catch (err) { toast(err.message); }
  }


  // Admin support thread popup: tapping a conversation box in
  // «شات الدعم» opens the chat with that photographer right away,
  // instead of rendering it far below the list on mobile.
  function renderAdminSupportModal() {
    const thread = state.adminSupportThread;
    const conv = thread?.conversation;
    if (!conv) return;
    const title = document.getElementById("admin-support-modal-title");
    if (title) title.textContent = conv.display_name || tr("شات الدعم");
    const contact = document.getElementById("admin-support-modal-contact");
    if (contact) {
      const bits = [conv.contact_phone, conv.contact_email].filter(Boolean).join(" · ");
      contact.textContent = bits ? `${tr("بيانات التواصل")}: ${bits}` : "";
      contact.hidden = !bits;
    }
    const box = document.getElementById("admin-support-modal-messages");
    if (box) {
      box.innerHTML = (thread.messages || []).map((m) => supportMsgHtml(m, "admin")).join("");
      box.scrollTop = box.scrollHeight;
    }
    const toggle = document.getElementById("admin-support-modal-toggle");
    if (toggle) toggle.textContent = conv.status === "closed" ? tr("فتح المحادثة") : tr("إغلاق المحادثة");
  }
  let adminSupportPoll = null;
  function openAdminSupportModal() {
    renderAdminSupportModal();
    openModal("admin-support-modal");
    clearInterval(adminSupportPoll);
    adminSupportPoll = setInterval(async () => {
      if (document.getElementById("admin-support-modal").hidden) { clearInterval(adminSupportPoll); return; }
      const convId = state.adminSupportThread?.conversation?.id;
      if (!convId) return;
      try {
        state.adminSupportThread = await api(`/api/admin/support/conversations/${convId}`);
        renderAdminSupportModal();
      } catch {}
    }, 15000);
    document.getElementById("admin-support-modal-input")?.focus();
  }

  // ---- Direct client<->photographer chat + saved alerts ----
  function renderBadge(id, count) {
    const el = document.getElementById(id);
    if (!el) return;
    const n = Number(count) || 0;
    el.textContent = n > 99 ? "99+" : String(n);
    el.hidden = n <= 0;
  }
  async function refreshChatAlertsBadges() {
    if (!state.user || document.visibilityState !== "visible") return;
    try {
      const [chat, alerts] = await Promise.all([
        api("/api/chat/unread"), api("/api/alerts/unseen")
      ]);
      renderBadge("drawer-chat-badge", chat.unread);
      renderBadge("drawer-alerts-badge", alerts.unseen);
    } catch {}
  }
  function requireLoginFor(actionLabel) {
    if (state.user) return true;
    toast(`سجّل الدخول الأول عشان ${actionLabel}`);
    openModal("auth-modal");
    return false;
  }
  async function startChatWith(photographerId) {
    if (!requireLoginFor("تراسل المصور")) return;
    try {
      const res = await api("/api/chat/start", { method: "POST", body: { photographer_id: photographerId } });
      state.chatThread = res.conversation;
      openModal("chat-modal");
      renderChatThread();
    } catch (err) { toast(err.message); }
  }
  async function openChatList() {
    if (!requireLoginFor("تشوف محادثاتك")) return;
    openModal("chat-modal");
    document.getElementById("chat-thread").hidden = true;
    document.getElementById("chat-list").hidden = false;
    try {
      state.chatData = await api("/api/chat/conversations");
    } catch (err) { toast(err.message); state.chatData = { conversations: [] }; }
    renderChatList();
    refreshChatAlertsBadges();
  }
  function renderChatList() {
    const box = document.getElementById("chat-list");
    const items = state.chatData?.conversations || [];
    box.innerHTML = items.length ? items.map((c) => `
      <button type="button" class="chat-list-item" data-open-chat="${c.id}">
        <span class="ph-name-row">${avatarHtml(c.other_name, c.photographer_avatar)}<span><strong>${esc(c.other_name)}</strong> ${coopBadge(c.other_cooperative, c.other_cooperative_label, c.other_cooperative_color)}<small>${esc(c.last_body || "ابدأ المحادثة")}</small></span></span>
        ${c.unread ? `<span class="support-unread-badge">${c.unread > 99 ? "99+" : c.unread}</span>` : ""}
      </button>`).join("")
      : `<div class="empty-state"><p>لسه مفيش محادثات. افتح بروفايل أي مصور ودوس «مراسلة».</p></div>`;
    box.querySelectorAll("[data-open-chat]").forEach((b) => b.addEventListener("click", () => openChatThread(Number(b.dataset.openChat))));
  }
  async function openChatThread(id) {
    try {
      const res = await api(`/api/chat/conversations/${id}`);
      state.chatThread = res.conversation;
      renderChatThread();
      refreshChatAlertsBadges();
    } catch (err) { toast(err.message); }
  }
  let chatPoll = null;
  function renderChatThread() {
    const c = state.chatThread;
    if (!c) return;
    document.getElementById("chat-list").hidden = true;
    document.getElementById("chat-thread").hidden = false;
    document.getElementById("chat-thread-title").textContent = c.other_name;
    const box = document.getElementById("chat-messages");
    const msgs = c.messages || [];
    box.innerHTML = msgs.length ? msgs.map((m) => {
      const when = (m.created_at || "").slice(0, 16).replace("T", " ");
      return `<div class="support-msg ${m.mine ? "mine" : "theirs"}">${esc(m.body)}<small>${m.mine ? tr("أنت") : esc(c.other_name)} · <span class="ltr-num">${esc(when)}</span></small></div>`;
    }).join("") : `<div class="empty-state"><p>ابدأ المحادثة واسأل المصور عن موعدك وباقاته.</p></div>`;
    box.scrollTop = box.scrollHeight;
    clearInterval(chatPoll);
    chatPoll = setInterval(async () => {
      if (document.getElementById("chat-modal").hidden || !state.chatThread) { clearInterval(chatPoll); return; }
      try {
        const res = await api(`/api/chat/conversations/${state.chatThread.id}`);
        if ((res.conversation.messages || []).length !== (state.chatThread.messages || []).length) {
          state.chatThread = res.conversation;
          renderChatThread();
        }
      } catch {}
    }, 15000);
  }
  async function sendChat() {
    const input = document.getElementById("chat-input");
    const body = input.value.trim();
    if (!body || !state.chatThread) return;
    try {
      const res = await api(`/api/chat/conversations/${state.chatThread.id}/messages`, { method: "POST", body: { body } });
      state.chatThread = res.conversation;
      input.value = "";
      renderChatThread();
    } catch (err) { toast(err.message); }
  }
  async function saveCurrentAlert() {
    if (!requireLoginFor("تحفظ تنبيه")) return;
    try {
      const res = await api("/api/alerts", {
        method: "POST",
        body: {
          country: state.country === "all" ? "" : state.country,
          city: state.city === "الكل" ? "" : state.city,
          area: state.area || "",
          specialty: state.category === "all" ? "" : state.category
        }
      });
      toast(res.created ? "اتحفظ التنبيه! هنعرفك أول ما ينضم مصور جديد هنا" : "التنبيه ده محفوظ عندك من قبل");
    } catch (err) { toast(err.message); }
  }
  async function openAlerts() {
    if (!requireLoginFor("تشوف تنبيهاتك")) return;
    openModal("alerts-modal");
    try {
      state.alertsData = await api("/api/alerts");
    } catch (err) { toast(err.message); state.alertsData = { alerts: [] }; }
    renderAlerts();
    try { await api("/api/alerts/seen", { method: "POST" }); } catch {}
    renderBadge("drawer-alerts-badge", 0);
  }
  function alertLabel(a) {
    const spec = a.specialty ? (CATEGORIES.find((c) => c.id === a.specialty)?.label || a.specialty) : "كل التخصصات";
    const place = [a.area, a.city, a.country ? countryByCode(a.country).name : ""].filter(Boolean).join("، ") || "كل المناطق";
    return `${spec} · ${place}`;
  }
  function renderAlerts() {
    const box = document.getElementById("alerts-list");
    const items = state.alertsData?.alerts || [];
    box.innerHTML = items.length ? items.map((a) => `
      <div class="chat-list-item" style="cursor:default;align-items:flex-start;">
        <span style="flex:1;min-width:0;"><strong>${esc(alertLabel(a))}</strong>
        ${(a.notifications || []).length ? `<span style="display:grid;gap:10px;margin-top:10px;">${(a.notifications || []).map((n) => `
          <span class="alert-photographer-box" style="display:grid;gap:6px;padding:12px;border:1px solid rgba(217,160,86,.45);border-radius:14px;">
            <strong>مصور جديد: ${esc(n.name || "")}</strong>
            ${[n.area, n.city].filter(Boolean).length ? `<small>${esc([n.area, n.city].filter(Boolean).join("، "))}</small>` : ""}
            <button type="button" class="btn btn-outline btn-sm" data-alert-profile="${esc(n.photographer_id)}" style="justify-self:start;">معاينة البروفايل</button>
          </span>`).join("")}</span>` : "<small>لسه مفيش مصورين جداد مطابقين</small>"}
        </span>
        <button type="button" class="btn btn-danger btn-sm" data-del-alert="${a.id}">حذف</button>
      </div>`).join("")
      : `<div class="empty-state"><p>لسه ما حفظتش تنبيهات. اختر منطقتك وتخصصك ودوس «نبّهني بمصور جديد هنا» من مربع إجمالي الحسابات في الداش بورد.</p></div>`;
    box.querySelectorAll("[data-del-alert]").forEach((b) => b.addEventListener("click", async () => {
      try {
        await api(`/api/alerts/${b.dataset.delAlert}`, { method: "DELETE" });
        toast("اتحذف التنبيه");
        openAlerts();
      } catch (err) { toast(err.message); }
    }));
    box.querySelectorAll("[data-alert-profile]").forEach((a) => a.addEventListener("click", (e) => {
      e.preventDefault();
      closeModal("alerts-modal");
      openProfile(a.dataset.alertProfile);
    }));
  }

  function applySettings() {
    const isDark = document.documentElement.classList.contains("dark");
    const theme = state.settings.themes?.[state.settings.theme] || { accent: "#b87c32", accent_dark: "#d9a056" };
    document.documentElement.style.setProperty("--accent", isDark ? theme.accent_dark : theme.accent);
    document.getElementById("brand-title-text").textContent = tr(state.settings.brand_name || "كادر");
    document.getElementById("brand-subtitle-text").textContent = tr(state.settings.brand_subtitle || "منصة المصورين");
    document.getElementById("footer-brand-name").textContent = tr(state.settings.brand_name || "كادر");
    const currencyList = Object.values(state.settings.currencies || {});
    // Side menu: the abbreviation only (ج.م، ر.س، د.إ… / EGP in English)
    // sits opposite «نوع العملة»; the opened list shows full names
    // (جنيه مصري، ريال سعودي…). Settings keeps symbol + full name.
    const currentCurrency = state.settings.currencies?.[state.settings.currency || "EGP"];
    const currencyBtn = document.getElementById("header-currency-btn");
    if (currencyBtn && currentCurrency) {
      currencyBtn.textContent = currentLang() === "en" ? currentCurrency.code : currentCurrency.symbol;
    }
    const currencyListEl = document.getElementById("header-currency-list");
    if (currencyListEl) {
      currencyListEl.innerHTML = currencyList.map((c) =>
        `<button type="button" role="option" data-currency="${esc(c.code)}" aria-selected="${c.code === (state.settings.currency || "EGP")}">${esc(tr(c.label || c.code))}</button>`).join("");
    }
    const currencyOptions = currencyList
      .map((c) => `<option value="${esc(c.code)}">${esc(currentLang() === "en" ? c.code : c.symbol)} ${esc(tr(c.label || c.code))}</option>`).join("");
    if (currencyOptions) {
      const setCurrency = document.getElementById("set-currency");
      if (setCurrency) setCurrency.innerHTML = currencyOptions;
    }
    document.title = `${tr(state.settings.brand_name || "كادر")} — ${tr(state.settings.brand_subtitle || "منصة المصورين")}`;
    // WhatsApp support button (next to support): only when the admin
    // set the platform number in settings; empty keeps it hidden.
    const waDigits = String(state.settings.support_whatsapp || "").replace(/\D/g, "");
    const waText = encodeURIComponent(currentLang() === "en" ? "Hello Kadr support, I need help." : "أهلاً دعم كادر، محتاج مساعدة.");
    for (const id of ["floating-whatsapp-btn", "drawer-whatsapp-btn"]) {
      const el = document.getElementById(id);
      if (!el) continue;
      el.hidden = !waDigits;
      if (waDigits) el.href = `https://wa.me/${waDigits}?text=${waText}`;
    }
  }

  const ADMIN_ROLE_LABELS = { owner: "المالك", admin: "أدمن", moderator: "مشرف", editor: "محرر" };
  function isStaff() { return !!(state.user?.admin_role || state.user?.role === "admin"); }
  function can(permission) { return (state.user?.permissions || []).includes(permission); }

  function persistView() {
    try { localStorage.setItem(LS_VIEW, JSON.stringify({ view: state.view, adminTab: state.adminTab, dashTab: state.dashTab })); } catch {}
  }
  function saveSessionUser(user) {
    state.user = user;
    try { localStorage.setItem(LS_USER, JSON.stringify(user)); } catch {}
  }
  function clearSession() {
    state.token = "";
    state.user = null;
    try { localStorage.removeItem(LS_TOKEN); localStorage.removeItem(LS_USER); } catch {}
  }

  function syncChrome() {
    applySettings();
    document.getElementById("fav-count-badge").textContent = String(state.favorites.size);
    document.getElementById("booking-count-badge").textContent = String(state.bookings.length);

    const isAdmin = isStaff();
    // Admin team accounts are fully separate from photographer profiles:
    // staff never see the photographer dashboard, and always have a
    // fixed admin dashboard button in both navs. Guests, clients and
    // photographers keep the photographer dashboard in its place.
    document.getElementById("nav-dashboard-btn").hidden = isAdmin;
    document.getElementById("mob-dashboard-btn").hidden = isAdmin;
    document.getElementById("nav-admin-btn").hidden = !isAdmin;
    document.getElementById("mob-admin-btn").hidden = !isAdmin;
    document.getElementById("open-settings-btn").hidden = !can("settings");
    document.getElementById("drawer-logout-btn").hidden = !state.user;
    const inviteBtn = document.getElementById("drawer-invite-btn");
    if (inviteBtn) inviteBtn.hidden = !state.user;
    const inviteStar = document.getElementById("drawer-invite-star");
    if (inviteStar) inviteStar.style.color = BADGE_COLORS[state.user?.cooperative_color] || BADGE_COLORS.yellow;
    // One-click demo logins exist only in explicit demo mode (local trials).
    document.getElementById("demo-box").hidden = !state.settings.demo_mode;
    document.getElementById("header-auth-btn").textContent = state.user ? state.user.name.split(" ")[0] : "دخول / تسجيل";
    // Guests see the logo with «كادر» beside it. Signed in, the profile
    // photo takes the Kadr logo's place at the top with
    // «كادر - أول اسم» right after it, with the first name fully visible.
    const brandBtn = document.getElementById("brand-home-btn");
    if (brandBtn) brandBtn.hidden = !!state.user;
    const headerAccount = document.getElementById("header-account-btn");
    if (headerAccount) {
      headerAccount.hidden = !state.user;
      if (state.user) {
        const ownProfile = state.dashData?.photographer?.id === state.user.photographer_id
          ? state.dashData.photographer
          : state.photographers.find((p) => p.id === state.user.photographer_id);
        document.getElementById("header-account-avatar").innerHTML = avatarHtml(state.user.name, ownProfile?.avatar_url);
        const firstName = (state.user.name || "").trim().split(/\s+/)[0] || "";
        document.getElementById("header-account-name").textContent =
          `${tr(state.settings.brand_name || "كادر")} - ${firstName}`;
      }
    }
    // Logout lives only at the end of the side menu: the bottom bar
    // keeps «حسابي» for guests (login entry) and hides it once signed in.
    document.getElementById("mob-auth-btn").hidden = !!state.user;
    document.getElementById("mob-auth-label").textContent = "حسابي";

    document.querySelectorAll("[data-view]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.view === state.view && !state.selectedId);
    });
  }

  async function loadInitial() {
    startVisitorPing();
    startSupportUnreadPoll();
    // Restore the session BEFORE the first render: while a saved token is
    // being revalidated the boot overlay stays up, so a refresh never
    // flashes the logged-out UI or the wrong dashboard.
    const settingsPromise = api("/api/settings").then((cfg) => { state.settings = cfg; refreshRegCountries(); }).catch(() => {});
    if (state.token) {
      try {
        const res = await api("/api/auth/me");
        saveSessionUser(res.user);
      } catch (err) {
        // Only an explicit 401 ends the session; a network hiccup or a
        // server error keeps the token and the cached profile.
        if (err.status === 401) { clearSession(); state.view = "explore"; }
      }
    }
    state.authReady = true;
    await settingsPromise;
    // Currency is a personal display preference for everyone except the
    // admin, whose choice sets the platform default on the server.
    const savedCurrency = localStorage.getItem(LS_CURRENCY);
    if (!can("settings") && savedCurrency && state.settings.currencies?.[savedCurrency]) {
      state.settings.currency = savedCurrency;
    }
    // Land back on the tab that was open before the refresh, with its
    // data loaded before painting.
    if (state.view === "admin" && isStaff()) { try { await loadAdmin(); } catch {} }
    else if (state.view === "dashboard" && isStaff()) { state.view = "admin"; try { await loadAdmin(); } catch {} }
    else if (state.view === "dashboard" && state.user?.photographer_id) { try { await loadDashboard(); } catch {} }
    if (state.token) await loadBookings();
    await loadPhotographers().catch(() => {});
    render();
    document.getElementById("boot-overlay")?.remove();
    maybePromptEmailVerification();
    initLocationPrompt();
    const deepId = new URLSearchParams(location.search).get("photographer");
    if (deepId) { try { await openProfile(deepId); } catch {} }
    maybeShowGuestAuthPopup();
  }

  async function loadPhotographers() {
    const params = new URLSearchParams({
      q: state.query,
      category: state.category,
      country: state.country,
      city: state.city,
      sort: state.sort,
      area: state.area,
      min_price: state.minPrice || 0,
      max_price: state.maxPrice || 0,
      verified_only: state.verifiedOnly,
      min_rating: state.minRating || 0,
      near_country: state.country !== "all" ? state.country : "",
      near_city: state.city !== "الكل" ? state.city : ""
    });
    const res = await api(`/api/photographers?${params.toString()}`);
    state.photographers = res.photographers || [];
  }

  async function loadBookings() {
    if (!state.token) { state.bookings = []; return; }
    try {
      const res = await api("/api/bookings");
      state.bookings = res.bookings || [];
    } catch { state.bookings = []; }
  }

  async function loadDashboard() {
    if (!state.user?.photographer_id) { state.dashData = null; return; }
    const res = await api("/api/me/photographer");
    state.dashData = res;
    state.bookings = res.bookings || [];
    // Featured (paid) promotion: prepared but disabled by default;
    // the tab only appears when the server reports it enabled.
    try { state.featuredData = await api("/api/me/featured"); }
    catch { state.featuredData = null; }
  }

  async function refreshCurrentUser() {
    // Re-read the account before deciding which dashboard to show, so a
    // profile linked/transferred in another tab or session is detected
    // and tab navigation never falls back to the create-profile form.
    if (!state.token) return;
    try {
      const res = await api("/api/auth/me");
      saveSessionUser(res.user);
    } catch (err) {
      if (err.status === 401) clearSession();
    }
  }

  // Small round profile photo immediately BEFORE the photographer's
  // name (first in reading order, e.g. right before «مريم حسام»);
  // falls back to the first letter of the name when no photo is set.
  function avatarHtml(name, url, cls = "") {
    const initial = esc((name || "؟").trim().charAt(0) || "؟");
    return url
      ? `<img class="ph-avatar ${cls}" src="${esc(url)}" alt="${esc(name || "")}" loading="lazy" onerror="this.outerHTML='<span class=\'ph-avatar ph-avatar-fallback ${cls}\'>${initial}</span>'" />`
      : `<span class="ph-avatar ph-avatar-fallback ${cls}">${initial}</span>`;
  }


  // Cover slider: the photographer's own uploaded photos moving
  // automatically where the shared stock cover used to sit. The user
  // can also swipe/drag through them by hand (or tap a dot); the
  // automatic movement then continues from the photo they chose.
  function coverPhotos(p) {
    const photos = (p.cover_photos || []).filter(Boolean);
    if (photos.length) return photos;
    return p.cover ? [p.cover] : [];
  }
  function coverSliderHtml(p, cls) {
    const photos = coverPhotos(p);
    if (!photos.length) {
      const initial = esc((p.name || "؟").trim().charAt(0) || "؟");
      return `<div class="${cls} cover-empty"><span class="cover-empty-initial">${initial}</span></div>`;
    }
    if (photos.length === 1) {
      return `<div class="${cls}"><img src="${esc(photos[0])}" alt="${esc(p.name)}" loading="lazy" /></div>`;
    }
    return `<div class="${cls} cover-slider" data-cover-slider>
      ${photos.map((src, i) => `<img class="cover-slide ${i === 0 ? "active" : ""}" src="${esc(src)}" alt="${esc(p.name)}" loading="${i === 0 ? "eager" : "lazy"}" draggable="false" />`).join("")}
      <span class="cover-dots">${photos.map((_, i) => `<button type="button" class="cover-dot ${i === 0 ? "active" : ""}" data-cover-dot="${i}" aria-label="${i + 1}"></button>`).join("")}</span>
    </div>`;
  }
  let coverSliderTimer = null;
  function coverSliderShow(slider, idx) {
    const slides = slider.querySelectorAll(".cover-slide");
    const dots = slider.querySelectorAll(".cover-dot");
    if (slides.length < 2) return;
    const next = ((idx % slides.length) + slides.length) % slides.length;
    slides.forEach((s, i) => s.classList.toggle("active", i === next));
    dots.forEach((d, i) => d.classList.toggle("active", i === next));
  }
  function coverSliderIndex(slider) {
    return [...slider.querySelectorAll(".cover-slide")].findIndex((s) => s.classList.contains("active"));
  }
  // Hand control: swipe/drag sideways, or tap a dot. A swipe must not
  // also count as a tap on the card (which opens the profile), and the
  // automatic movement waits a full cycle after a manual move so the
  // photo the user chose is not snatched away immediately.
  function bindCoverSliderSwipe(slider) {
    if (slider.dataset.swipeBound) return;
    slider.dataset.swipeBound = "1";
    let startX = null;
    let startY = null;
    let swiped = false;
    slider.addEventListener("pointerdown", (e) => {
      startX = e.clientX;
      startY = e.clientY;
      swiped = false;
    });
    slider.addEventListener("pointerup", (e) => {
      if (startX === null) return;
      const dx = e.clientX - startX;
      const dy = e.clientY - startY;
      startX = null;
      startY = null;
      if (Math.abs(dx) < 40 || Math.abs(dx) < Math.abs(dy)) return;
      swiped = true;
      slider.dataset.manualAt = String(Date.now());
      // Swipe left goes to the next photo, swipe right to the previous.
      coverSliderShow(slider, coverSliderIndex(slider) + (dx < 0 ? 1 : -1));
    });
    slider.addEventListener("pointercancel", () => { startX = null; startY = null; });
    slider.addEventListener("click", (e) => {
      if (swiped) { e.preventDefault(); e.stopPropagation(); swiped = false; }
    }, true);
    slider.querySelectorAll(".cover-dot").forEach((dot) => {
      dot.addEventListener("click", (e) => {
        e.preventDefault();
        e.stopPropagation();
        slider.dataset.manualAt = String(Date.now());
        coverSliderShow(slider, Number(dot.dataset.coverDot) || 0);
      });
    });
  }
  function startCoverSliders(scope) {
    if (coverSliderTimer) { clearInterval(coverSliderTimer); coverSliderTimer = null; }
    const sliders = [...(scope || document).querySelectorAll("[data-cover-slider]")];
    if (!sliders.length) return;
    sliders.forEach(bindCoverSliderSwipe);
    coverSliderTimer = setInterval(() => {
      if (document.hidden) return;
      sliders.forEach((slider) => {
        if (!slider.isConnected) return;
        if (Date.now() - (Number(slider.dataset.manualAt) || 0) < 3000) return;
        coverSliderShow(slider, coverSliderIndex(slider) + 1);
      });
    }, 3000);
  }

  function renderCard(p) {
    const faved = state.favorites.has(p.id);
    // Showcase profiles show contact buttons only when a real number is
    // configured on the server (KADR_SHOWCASE_PHONE); badge stays either way.
    const hasPhone = Boolean(p.phone_raw);
    const wa = encodeURIComponent(currentLang() === "en" ? `Hello ${p.name}, I saw your work and prices on ${tr(state.settings.brand_name)} and I would like to ask about booking.` : `أهلاً ${p.name}، شفت شغلك وأسعارك على منصة ${state.settings.brand_name} وحابب أستفسر عن الحجز.`);
    return `
      <article class="photographer-card">
        <div class="card-media" data-open-profile="${esc(p.id)}">
          ${coverSliderHtml(p, "card-cover")}
          <div class="media-overlay-top">
            <span class="media-tag">${p.is_featured ? "⭐ مصور مميز · " : ""}${esc(specialtiesLabel(p))}${p.is_showcase ? " · عرض مبدئي" : ""}</span>
            <button type="button" class="fav-btn ${faved ? "active" : ""}" data-toggle-fav="${esc(p.id)}" aria-label="حفظ">${ICONS.heart(faved)}</button>
          </div>
        </div>
        <div class="card-body">
          <div class="card-head">
            <div class="ph-name-row">
              ${avatarHtml(p.name, p.avatar_url)}
              <div style="flex:1; min-width:0;">
                <h2 class="card-name" data-open-profile="${esc(p.id)}">${esc(p.name)} ${p.verified ? ICONS.verified : ""} ${coopBadge(p.cooperative, p.cooperative_label, p.cooperative_color)}</h2>
                <div class="card-location">${ICONS.pin}<span>${esc(locationLabel(p))}</span></div>
              </div>
            </div>
            <div class="rating-pill">${ICONS.star}<span class="ltr-num">${Number(p.rating).toFixed(1)}</span><span class="rating-count">(${p.review_count})</span></div>
          </div>
          <p class="card-bio">${esc(p.bio)}</p>
          <div class="card-info-row">
            <div>
              <span class="price-label">الأسعار تبدأ من</span>
              <span class="price-value">${fmtPriceHtml(p.min_price_egp)}</span>
            </div>
            ${hasPhone
              ? `<a href="tel:+${esc(p.phone_raw)}" class="phone-mini ltr-num">${ICONS.phone}<span>${esc(p.phone_display)}</span></a>`
              : `<span class="phone-mini">${ICONS.phone}<span>التواصل عبر المنصة قريباً</span></span>`}
          </div>
          <div class="card-footer">
            <button type="button" class="btn btn-primary btn-sm" data-open-profile="${esc(p.id)}">البروفايل والأسعار</button>
            ${p.is_showcase ? "" : `<button type="button" class="btn btn-outline btn-sm" data-chat-profile="${esc(p.id)}">مراسلة</button>`}
            ${hasPhone ? `
            <a href="https://wa.me/${esc(p.phone_raw)}?text=${wa}" target="_blank" rel="noopener" class="btn btn-whatsapp btn-sm" aria-label="واتساب">${ICONS.whatsapp}</a>
            <button type="button" class="btn btn-outline btn-sm" data-copy-phone="${esc(p.phone_display)}" aria-label="نسخ">${ICONS.copy}</button>` : ""}
          </div>
        </div>
      </article>
    `;
  }

  // Advanced search filters (area / price / rating / verified)
  // live in the admin dashboard now, not on the photographers page
  // (owner request 2026-12-31: «مش عاوزها هنا عاوزها في الداش بورد»).
  // The «نبّهني بمصور جديد» alert is saved from the إجمالي الحسابات
  // square instead (owner request 2026-12-31:
  // «خليه يحفظة علي اجمالي الحسابات»).
  function advancedFiltersHtml(sourcePhotographers) {
    return `
          <div class="filters-advanced">
            <select id="area-filter" class="select" aria-label="المنطقة">
              <option value="" ${!state.area ? "selected" : ""}>كل المناطق</option>
              ${[...new Set((sourcePhotographers || []).map((x) => x.area).filter(Boolean))].map((a) => `<option value="${esc(a)}" ${state.area === a ? "selected" : ""}>${esc(a)}</option>`).join("")}
            </select>
            <input id="min-price-filter" type="number" min="0" class="input ltr-num" placeholder="السعر من" value="${esc(state.minPrice)}" />
            <input id="max-price-filter" type="number" min="0" class="input ltr-num" placeholder="السعر لحد" value="${esc(state.maxPrice)}" />
            <select id="min-rating-filter" class="select" aria-label="أقل تقييم">
              <option value="" ${!state.minRating ? "selected" : ""}>أي تقييم</option>
              ${[3, 4, 4.5].map((r) => `<option value="${r}" ${String(state.minRating) === String(r) ? "selected" : ""}>${r}★ فأكثر</option>`).join("")}
            </select>
            <label><input type="checkbox" id="verified-only-filter" ${state.verifiedOnly ? "checked" : ""} /> موثّق بس</label>
          </div>`;
  }

  function bindAdvancedFilters(rerender) {
    document.getElementById("area-filter")?.addEventListener("change", async (e) => { state.area = e.target.value; await loadPhotographers(); rerender(); });
    document.getElementById("min-rating-filter")?.addEventListener("change", async (e) => { state.minRating = e.target.value; await loadPhotographers(); rerender(); });
    document.getElementById("verified-only-filter")?.addEventListener("change", async (e) => { state.verifiedOnly = e.target.checked; await loadPhotographers(); rerender(); });
    for (const [id, key] of [["min-price-filter", "minPrice"], ["max-price-filter", "maxPrice"]]) {
      document.getElementById(id)?.addEventListener("change", async (e) => { state[key] = e.target.value; await loadPhotographers(); rerender(); });
    }
  }

  function renderDirectory() {
    const isFav = state.view === "favorites";
    const list = isFav ? state.photographers.filter((p) => state.favorites.has(p.id)) : state.photographers;
    const totalReviews = state.photographers.reduce((s, p) => s + p.review_count, 0);
    const avg = state.photographers.length ? (state.photographers.reduce((s, p) => s + p.rating, 0) / state.photographers.length).toFixed(1) : "0.0";

    document.getElementById("app-main").innerHTML = `
      <section class="hero">
        <div class="hero-layout">
          <div>
            <h1 class="hero-title">${isFav ? "المصورون في مفضلتك" : `اكتشف <span class="hero-accent">مصورك</span> وقارن الأسعار واحجز موعدك أونلاين`}</h1>
            <p class="hero-desc">كل مصور ليه بروفايل ومعرض أعمال وقائمة أسعار ورقم موبايل وتقييمات. تواصل معاه واحجز موعدك بسهولة <span class="hero-accent">ومن غير رسوم.</span></p>
          </div>
          <div class="hero-stats">
            <div class="stat-item"><span class="stat-value ltr-num">${state.photographers.length}</span><span class="stat-label">مصور مسجل</span></div>
            <div class="stat-item"><span class="stat-value ltr-num">${avg} ★</span><span class="stat-label">متوسط التقييم</span></div>
            <div class="stat-item"><span class="stat-value ltr-num">${totalReviews}</span><span class="stat-label">تقييم محفوظ</span></div>
          </div>
        </div>

        ${state.showLocationBanner ? `
        <div class="location-bar location-banner">
          <span class="location-bar-text">${ICONS.pin} فعّل موقعك عشان نعرضلك مصورين قريبين منك تلقائيًا</span>
          <span class="location-bar-actions">
            <button type="button" class="btn btn-primary btn-sm" id="detect-location-btn" ${state.detectingLocation ? "disabled" : ""}>${state.detectingLocation ? "جاري تحديد موقعك…" : "حدد موقعي"}</button>
            <button type="button" class="btn btn-outline btn-sm" id="dismiss-location-btn">مش دلوقتي</button>
          </span>
        </div>` : `
        <div class="location-bar">
          <span class="location-bar-text">${ICONS.pin} ${state.country !== "all" ? `${esc(state.city !== "الكل" ? state.city + "، " : "")}${esc(countryByCode(state.country).name)}` : "كل الدول"}</span>
          <button type="button" class="btn btn-outline btn-sm" id="detect-location-btn" ${state.detectingLocation ? "disabled" : ""}>${state.detectingLocation ? "جاري تحديد موقعك…" : (state.country !== "all" ? "تحديث موقعي" : "حدد موقعي")}</button>
        </div>`}

        <div class="filters-panel">
          <div class="filters-top">
            <div class="search-box">
              ${ICONS.search}
              <input id="search-input" type="search" class="input" placeholder="ابحث بالاسم، التخصص، الدولة، المدينة..." value="${esc(state.query)}" />
            </div>
            <select id="country-filter" class="select" aria-label="الدولة">
              <option value="all" ${state.country === "all" ? "selected" : ""}>كل الدول</option>
              ${countries().map((c) => `<option value="${esc(c.code)}" ${state.country === c.code ? "selected" : ""}>${esc(c.name)}</option>`).join("")}
            </select>
            <select id="city-filter" class="select" aria-label="المدينة">
              <option value="الكل" ${state.city === "الكل" ? "selected" : ""}>كل المدن</option>
              ${(state.country === "all" ? [...new Set(state.photographers.map((x) => x.city))] : countryByCode(state.country).cities).map((c) => `<option value="${esc(c)}" ${state.city === c ? "selected" : ""}>${esc(c)}</option>`).join("")}
            </select>
            <select id="sort-select" class="select">
              <option value="rating" ${state.sort === "rating" ? "selected" : ""}>الأعلى تقييماً</option>
              <option value="price-asc" ${state.sort === "price-asc" ? "selected" : ""}>الأقل سعراً</option>
              <option value="price-desc" ${state.sort === "price-desc" ? "selected" : ""}>الأعلى سعراً</option>
              <option value="exp" ${state.sort === "exp" ? "selected" : ""}>الأكثر خبرة</option>
              <option value="near" ${state.sort === "near" ? "selected" : ""}>الأقرب لي</option>
              <option value="newest" ${state.sort === "newest" ? "selected" : ""}>الأحدث</option>
              <option value="reviews" ${state.sort === "reviews" ? "selected" : ""}>الأكثر تقييمات</option>
            </select>
          </div>
          <div class="category-strip">
            ${CATEGORIES.map((c) => `<button type="button" class="chip ${state.category === c.id ? "active" : ""}" data-cat="${c.id}">${esc(c.label)}</button>`).join("")}
          </div>
        </div>
      </section>

      <div class="directory-meta">
        <span>عرض ${list.length} مصور</span>
        ${state.query || state.category !== "all" || state.country !== "all" || state.city !== "الكل" || state.area || state.minPrice || state.maxPrice || state.verifiedOnly || state.minRating ? `<button type="button" class="btn btn-outline btn-sm" id="reset-filters-btn">مسح التصفية</button>` : ""}
      </div>

      ${list.length
        ? `<section class="cards-grid">${list.map(renderCard).join("")}</section>`
        : `<div class="empty-state"><h3>${isFav ? "لسه ما حفظتش أي مصور" : "لا توجد نتائج مطابقة"}</h3><p>${isFav ? "اضغط على القلب لحفظ المصورين هنا." : "جرّب مسح التصفية."}</p></div>`}
    `;

    let searchTimer;
    document.getElementById("search-input").addEventListener("input", (e) => {
      state.query = e.target.value;
      clearTimeout(searchTimer);
      searchTimer = setTimeout(async () => {
        await loadPhotographers();
        const pos = document.getElementById("search-input")?.selectionStart || 0;
        renderDirectory();
        const nx = document.getElementById("search-input");
        if (nx) { nx.focus(); nx.setSelectionRange(pos, pos); }
      }, 180);
    });
    document.getElementById("detect-location-btn")?.addEventListener("click", () => detectLocation());
    document.getElementById("dismiss-location-btn")?.addEventListener("click", () => { state.showLocationBanner = false; saveLocationChoice("dismissed"); renderDirectory(); });
    document.getElementById("country-filter").addEventListener("change", async (e) => { state.country = e.target.value; state.city = "الكل"; state.area = ""; saveLocationChoice("manual"); await loadPhotographers(); renderDirectory(); });
    document.getElementById("city-filter").addEventListener("change", async (e) => { state.city = e.target.value; state.area = ""; saveLocationChoice("manual"); await loadPhotographers(); renderDirectory(); });
    document.getElementById("sort-select").addEventListener("change", async (e) => { state.sort = e.target.value; await loadPhotographers(); renderDirectory(); });
    document.querySelectorAll("[data-cat]").forEach((b) => b.addEventListener("click", async () => { state.category = b.dataset.cat; await loadPhotographers(); renderDirectory(); }));
    document.getElementById("reset-filters-btn")?.addEventListener("click", async () => { state.query = ""; state.category = "all"; state.country = "all"; state.city = "الكل"; state.area = ""; state.minPrice = ""; state.maxPrice = ""; state.verifiedOnly = false; state.minRating = ""; saveLocationChoice("manual"); await loadPhotographers(); renderDirectory(); });
    bindCardActions();
    startCoverSliders();
  }

  function isVideoItem(it) {
    return it && (it.media_type === "video" || /\.(mp4|webm|mov)(\?|$)/i.test(it.src || ""));
  }

  function renderProfile(p) {
    const faved = state.favorites.has(p.id);
    const hasPhone = Boolean(p.phone_raw);
    const wa = encodeURIComponent(currentLang() === "en" ? `Hello ${p.name}, I saw your profile on ${tr(state.settings.brand_name)} and I would like to ask about booking.` : `أهلاً ${p.name}، شفت بروفايلك على منصة ${state.settings.brand_name} وحابب أستفسر عن الحجز.`);
    const counts = [5, 4, 3, 2, 1].map((s) => ({ s, c: p.reviews.filter((r) => Math.round(r.rating) === s).length }));
    const busyDates = (p.availability || []).filter((a) => a.status !== "available");

    const portfolioHtml = `
      <div class="gallery-grid">
        ${(p.portfolio || []).map((it, i) => `
          <button type="button" class="gallery-item" data-lb="${i}">
            ${isVideoItem(it)
              ? `<video src="${esc(it.src)}" muted playsinline preload="metadata"></video><span class="gallery-video-badge">▶ فيديو</span>`
              : `<img src="${esc(it.src)}" alt="${esc(it.title)}" loading="lazy" />`}
            <span class="gallery-caption">${esc(it.title)}</span>
          </button>
        `).join("")}
      </div>
    `;

    const pricingHtml = `
      ${!p.is_showcase && !(p.packages || []).length ? `<div class="panel-card" style="margin-bottom:14px;"><p style="margin:0 0 12px;">المصور لسه ما ضافش باقات، بس تقدر تبعتله طلب حجز مخصص دلوقتي.</p><button type="button" class="btn btn-accent" data-book-custom>احجز الآن</button></div>` : ""}
      <div class="pricing-grid">
        ${(p.packages || []).map((pk, i) => `
          <article class="price-card ${pk.featured ? "featured" : ""}">
            ${pk.featured ? `<span class="price-card-badge">الأكثر طلباً</span>` : ""}
            <h3 style="margin:0;">${esc(pk.name)}</h3>
            <div class="price-amount">${fmtPriceHtml(pk.price_egp)} <small>· ${esc(pk.duration)}</small></div>
            <ul class="price-features">${(pk.features || []).map((f) => `<li>${ICONS.check}<span>${esc(f)}</span></li>`).join("")}</ul>
            ${p.is_showcase
              ? `<button type="button" class="btn btn-outline" disabled>الحجز غير متاح — عرض مبدئي</button>`
              : `<button type="button" class="btn ${pk.featured ? "btn-accent" : "btn-primary"}" data-book-pkg="${i}">احجز هذه الباقة</button>`}
          </article>
        `).join("")}
      </div>
    `;

    const availHtml = `
      <div class="panel-card">
        <h3 class="panel-title">مواعيد التوفر والأيام المشغولة</h3>
        <p style="font-size:0.88rem; color:var(--text-secondary); margin:0 0 12px;">كل الأيام غير المدرجة أدناه متاحة للحجز الفوري. النظام يمنع الحجز المزدوج تلقائياً.</p>
        ${busyDates.length
          ? `<div class="avail-grid">${busyDates.map((a) => `<span class="avail-chip ${a.status === "booked" ? "booked" : "busy"}"><span class="ltr-num">${esc(a.date)}</span> · ${a.status === "booked" ? "محجوز" : "مشغول"} (${esc(a.note || "")})</span>`).join("")}</div>`
          : `<span class="avail-chip open">كل الأيام القادمة متاحة للحجز!</span>`}
      </div>
    `;

    const reviewsHtml = `
      <div class="reviews-layout">
        <div style="display:flex; flex-direction:column; gap:14px;">
          <div class="review-summary-card">
            <div style="display:flex; align-items:center; gap:12px;">
              <div class="big-rating ltr-num">${Number(p.rating).toFixed(1)}</div>
              <div>
                <div class="stars-row">${[1,2,3,4,5].map((s) => `<span style="opacity:${s <= Math.round(p.rating) ? 1 : 0.25}">${ICONS.star}</span>`).join("")}</div>
                <div style="font-size:0.82rem; color:var(--text-muted);">بناءً على ${p.review_count} تقييم محفوظ</div>
              </div>
            </div>
            <div class="rating-bars">
              ${counts.map((c) => {
                const pct = p.review_count ? Math.round((c.c / p.review_count) * 100) : 0;
                return `<div class="rating-bar-row"><span>${c.s} نجوم</span><div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div><span class="ltr-num">${c.c}</span></div>`;
              }).join("")}
            </div>
          </div>

          ${p.is_showcase ? `<div class="review-form-card"><p style="margin:0;">التقييمات غير متاحة على بروفايل العرض المبدئي.</p></div>`
            : state.user?.photographer_id === p.id ? `<div class="review-form-card"><p style="margin:0;">ده بروفايلك، والتقييم مفتوح لعملائك من هنا.</p></div>`
            : !state.user ? `<div class="review-form-card"><h3 style="margin:0 0 10px; font-size:1.02rem;">قيّم المصور</h3><p style="margin:0 0 12px;">التقييم للعملاء المسجلين بس، سجّل الدخول بحساب عميل عشان تقيّم.</p><button type="button" class="btn btn-accent" id="review-login-btn" style="width:100%;">تسجيل الدخول والتقييم</button></div>`
            : state.user.role !== "client" || state.user.admin_role || state.user.photographer_id ? `<div class="review-form-card"><p style="margin:0;">التقييم للعملاء المسجلين بس.</p></div>`
            : `<form id="review-form" class="review-form-card">
            <h3 style="margin:0 0 10px; font-size:1.02rem;">أضف تقييمك</h3>
            <div class="form-field">
              <div class="star-picker">${[1,2,3,4,5].map((s) => `<button type="button" class="star-pick-btn ${s <= state.draftStars ? "active" : ""}" data-star="${s}">★</button>`).join("")}</div>
            </div>
            <div class="form-field"><input id="rev-author" class="input" placeholder="اسمك" value="${esc(state.user?.name || "")}" required /></div>
            <div class="form-field"><textarea id="rev-comment" rows="3" class="textarea" placeholder="رأيك في الشغل، المواعيد، والأسعار..." required></textarea></div>
            <button type="submit" class="btn btn-accent" style="width:100%;">إرسال التقييم</button>
          </form>`}
        </div>
        <div class="review-list">
          ${(p.reviews || []).map((r) => `
            <article class="review-item">
              <div class="review-head">
                <div><strong>${esc(r.author)}</strong> ${coopBadge(r.author_cooperative, r.author_cooperative_label, r.author_cooperative_color)}<div class="stars-row" style="display:flex; margin-top:2px;">${[1,2,3,4,5].map((s) => `<span style="opacity:${s <= r.rating ? 1 : 0.2}">${ICONS.star}</span>`).join("")}</div></div>
                <span class="ltr-num" style="font-size:0.78rem; color:var(--text-muted);">${esc(r.date)}</span>
              </div>
              <p style="margin:0; font-size:0.9rem; color:var(--text-secondary);">${esc(r.comment)}</p>
            </article>
          `).join("")}
        </div>
      </div>
    `;

    document.getElementById("app-main").innerHTML = `
      <section class="profile-view">
        <div class="profile-topbar">
          <button type="button" class="btn btn-outline btn-sm" id="back-btn">${ICONS.back}<span>رجوع للمصورين</span></button>
          <span style="display:inline-flex; gap:8px;">
            <button type="button" class="btn btn-outline btn-sm" data-share-profile="${esc(p.id)}" data-share-name="${esc(p.name)}" aria-label="مشاركة">${ICONS.share}<span>مشاركة</span></button>
            <button type="button" class="btn btn-outline btn-sm" data-qr-profile="${esc(p.id)}" data-qr-name="${esc(p.name)}" aria-label="الباركود">${ICONS.qr}<span>الباركود</span></button>
            <button type="button" class="btn btn-outline btn-sm" data-toggle-fav="${esc(p.id)}">${ICONS.heart(faved)}<span>${faved ? "محفوظ" : "حفظ"}</span></button>
          </span>
        </div>
        <div class="profile-hero-grid">
          <div class="profile-main-card">
            ${coverSliderHtml(p, "profile-cover")}
            <div class="profile-info">
              <div class="profile-title-row">
                <span class="ph-name-row" style="gap:12px;">${avatarHtml(p.name, p.avatar_url, "ph-avatar-lg")}<h1 class="profile-name">${esc(p.name)} ${p.verified ? ICONS.verified : ""} ${coopBadge(p.cooperative, p.cooperative_label, p.cooperative_color)}</h1></span>
                <span class="profile-specialty">${p.is_featured ? "⭐ مصور مميز · " : ""}${esc(specialtiesLabel(p))}${p.is_showcase ? " · بروفايل عرض مبدئي مؤقت" : ""}</span>
              </div>
              <div class="profile-meta-list">
                <span class="profile-meta-item">${ICONS.pin}${esc(locationLabel(p))}</span>
                <span class="profile-meta-item">${ICONS.clock}الرد ${esc(p.response_time)}</span>
                <span class="profile-meta-item">${ICONS.camera}${p.years_exp} سنوات خبرة</span>
              </div>
              <p class="profile-bio">${esc(p.bio)}</p>
              <div class="gear-list">${(p.gear || []).map((g) => `<span class="gear-tag ltr-num">${esc(g)}</span>`).join("")}</div>
            </div>
          </div>

          <aside class="contact-card">
            <button type="button" class="contact-rating-box" data-open-reviews style="width:100%; text-align:inherit; cursor:pointer;" title="قيّم المصور">
              <div>
                <span style="font-size:0.78rem; color:var(--text-muted); font-weight:700;">التقييم العام</span>
                <div class="stars-row" style="display:flex; margin-top:3px;">${[1,2,3,4,5].map((s) => `<span style="opacity:${s <= Math.round(p.rating) ? 1 : 0.25}">${ICONS.star}</span>`).join("")}</div>
                <span style="font-size:0.78rem; color:var(--text-muted);">${p.review_count} تقييم</span>
              </div>
              <div class="big-rating ltr-num">${Number(p.rating).toFixed(1)}</div>
            </button>
            ${p.is_showcase || state.user?.photographer_id === p.id || (state.user && (state.user.role !== "client" || state.user.admin_role || state.user.photographer_id)) ? "" : `<button type="button" class="btn btn-accent" data-open-reviews style="width:100%; margin-top:12px;">★ قيّم المصور</button>`}
            ${!hasPhone ? `
            <div class="phone-box">
              <div><span class="phone-box-label">التواصل</span><span class="phone-box-value">عبر المنصة قريباً — بروفايل عرض مبدئي</span></div>
            </div>` : `
            <div class="phone-box">
              <div><span class="phone-box-label">رقم الموبايل</span><span class="phone-box-value ltr-num">${esc(p.phone_display)}</span></div>
              <button type="button" class="icon-btn" data-copy-phone="${esc(p.phone_display)}">${ICONS.copy}</button>
            </div>
            <div class="contact-actions">
              <a href="tel:+${esc(p.phone_raw)}" class="btn btn-primary">${ICONS.phone}<span>اتصال</span></a>
              <a href="https://wa.me/${esc(p.phone_raw)}?text=${wa}" target="_blank" rel="noopener" class="btn btn-whatsapp">${ICONS.whatsapp}<span>واتساب</span></a>
            </div>`}
            ${p.is_showcase ? "" : `<button type="button" class="btn btn-outline" data-chat-profile="${esc(p.id)}" style="width:100%; margin-top:12px;">مراسلة المصور</button><button type="button" class="btn btn-accent" data-book-now style="width:100%; margin-top:8px;">احجز الآن</button><p style="font-size:0.8rem; color:var(--text-muted); text-align:center; margin:8px 0 0;">الحجز مفتوح للجميع — حتى من غير حساب</p>`}
            <div class="quick-facts">
              <div class="fact-cell"><strong>${fmtPriceHtml(p.min_price_egp)}</strong><span>يبدأ السعر</span></div>
              <div class="fact-cell"><strong class="ltr-num">+${p.shoots_completed}</strong><span>جلسة منفّذة</span></div>
            </div>
            ${can("settings") && !p.is_showcase ? `
            <div id="admin-storage-card" class="panel-card" style="margin-top:14px; padding:14px;">
              <h3 class="panel-title" style="margin:0 0 8px; font-size:1rem;">💾 مساحة المصور الإجمالية (أدمن بس)</h3>
              <p style="margin:0 0 10px; font-size:0.88rem; color:var(--text-secondary);">المساحة الإجمالية: ${Number(p.storage_limit_mb) || 50} ميجابايت (المستخدم ${Number(p.storage_used_mb) || 0} والمتبقي ${p.storage_remaining_mb != null ? Number(p.storage_remaining_mb) : (Number(p.storage_limit_mb) || 50)})</p>
              <p style="margin:0 0 10px; font-size:0.82rem; color:var(--text-muted);">كل مصور بيبدأ بمساحة إجمالية 50 ميجابايت للصور والفيديو مع بعض. اختار مساحة الإضافة للمصور ده بس.</p>
              <div style="display:flex; gap:8px; align-items:end;">
                <div class="form-field" style="margin:0; flex:1;"><label for="admin-storage-add-mb">اختر مساحة الإضافة</label><select id="admin-storage-add-mb" class="input">${[50, ...Array.from({ length: 40 }, (_, i) => (i + 1) * 250)].map((mb) => `<option value="${mb}">${mb < 1000 ? `+${mb} ميجا` : `+${mb / 1000} جيجا (${mb} ميجا)`}</option>`).join("")}</select></div>
                <button type="button" id="admin-storage-add-btn" class="btn btn-accent">إضافة مساحة</button>
              </div>
            </div>` : ""}
          </aside>
        </div>

        <div class="tabs-bar">
          <button type="button" class="tab-btn ${state.profileTab === "portfolio" ? "active" : ""}" data-ptab="portfolio">معرض الأعمال (${p.portfolio.length})</button>
          <button type="button" class="tab-btn ${state.profileTab === "pricing" ? "active" : ""}" data-ptab="pricing">قائمة الأسعار (${p.packages.length})</button>
          <button type="button" class="tab-btn ${state.profileTab === "availability" ? "active" : ""}" data-ptab="availability">مواعيد التوفر</button>
          <button type="button" class="tab-btn ${state.profileTab === "reviews" ? "active" : ""}" data-ptab="reviews">التقييمات (${p.review_count})</button>
        </div>

        ${state.profileTab === "portfolio" ? portfolioHtml : state.profileTab === "pricing" ? pricingHtml : state.profileTab === "availability" ? availHtml : reviewsHtml}
      </section>
    `;

    document.getElementById("back-btn").addEventListener("click", () => { state.selectedId = null; state.selectedProfile = null; render(); });
    document.querySelectorAll("[data-ptab]").forEach((b) => b.addEventListener("click", () => { state.profileTab = b.dataset.ptab; renderProfile(p); }));
    document.querySelectorAll("[data-open-reviews]").forEach((b) => b.addEventListener("click", () => { state.profileTab = "reviews"; renderProfile(p); document.getElementById("review-form")?.scrollIntoView({ behavior: "smooth", block: "center" }); }));
    document.getElementById("review-login-btn")?.addEventListener("click", () => openModal("auth-modal"));
    document.getElementById("admin-storage-add-btn")?.addEventListener("click", async () => {
      const addMb = Math.floor(Number(document.getElementById("admin-storage-add-mb").value));
      if (!Number.isFinite(addMb) || addMb > 10000 || (addMb !== 50 && addMb % 250 !== 0)) return;
      try {
        const res = await api(`/api/admin/photographers/${encodeURIComponent(p.id)}/storage/add`, {
          method: "POST", body: { add_mb: addMb }
        });
        p.storage_limit_mb = res.storage_limit_mb;
        p.storage_used_mb = res.storage_used_mb;
        p.storage_remaining_mb = res.storage_remaining_mb;
        if (state.selectedProfile?.id === p.id) state.selectedProfile = p;
        toast(`تمت إضافة ${res.added_mb} ميجا، مساحة المصور الإجمالية بقت ${res.storage_limit_mb} ميجابايت`);
        renderProfile(p);
      } catch (err) { toast(err.message); }
    });
    document.querySelectorAll("[data-lb]").forEach((b) => b.addEventListener("click", () => {
      state.lightboxItems = p.portfolio; state.lightboxIndex = Number(b.dataset.lb); openLightbox();
    }));
    document.querySelectorAll("[data-book-pkg]").forEach((b) => b.addEventListener("click", () => openBookingModal(p, p.packages[Number(b.dataset.bookPkg)])));
    document.querySelectorAll("[data-book-now]").forEach((b) => b.addEventListener("click", () => openBookingModal(p, (p.packages || []).find((x) => x.featured) || (p.packages || [])[0] || null)));
    document.querySelectorAll("[data-book-custom]").forEach((b) => b.addEventListener("click", () => openBookingModal(p, null)));
    document.querySelectorAll("[data-star]").forEach((b) => b.addEventListener("click", () => {
      state.draftStars = Number(b.dataset.star);
      document.querySelectorAll("[data-star]").forEach((x) => x.classList.toggle("active", Number(x.dataset.star) <= state.draftStars));
    }));
    document.getElementById("review-form")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        const res = await api(`/api/photographers/${p.id}/reviews`, {
          method: "POST",
          body: { author: document.getElementById("rev-author").value.trim(), rating: state.draftStars, comment: document.getElementById("rev-comment").value.trim() }
        });
        state.selectedProfile = res.photographer;
        state.draftStars = 5;
        toast("تم حفظ تقييمك!");
        await loadPhotographers();
        renderProfile(res.photographer);
      } catch (err) { toast(err.message); }
    });
    bindCardActions();
    startCoverSliders();
  }

  function renderBookings() {
    if (!state.user) {
      document.getElementById("app-main").innerHTML = `
        <section class="hero"><h1 class="hero-title">الحجوزات</h1></section>
        <div class="empty-state">
          <h3>سجّل الدخول لمتابعة حجوزاتك أونلاين</h3>
          <p>سجّل حسابًا جديدًا واختر عميل أو مصور لمتابعة حجوزاتك.</p>
          <button type="button" class="btn btn-accent" id="bk-login-btn">تسجيل الدخول</button>
        </div>
      `;
      document.getElementById("bk-login-btn").addEventListener("click", () => openModal("auth-modal"));
      return;
    }
    const isPhotog = !!state.user.photographer_id;
    document.getElementById("app-main").innerHTML = `
      <section class="hero">
        <h1 class="hero-title">${isPhotog ? "طلبات الحجز الواردة إليك" : "حجوزاتي"}</h1>
        <p class="hero-desc">تابع حالة حجوزاتك أول بأول، والنظام يمنع الحجز المزدوج للأيام المؤكدة.</p>
      </section>
      ${state.bookings.length
        ? `<section class="bookings-list">${state.bookings.map((b) => {
            const st = STATUS_MAP[b.status] || STATUS_MAP.pending;
            const wa = encodeURIComponent(currentLang() === "en" ? `Hello, regarding the booking "${b.package_name}" (${fmtPricePlain(b.price_egp)}) on ${b.booking_date}.` : `أهلاً، بخصوص حجز "${b.package_name}" (${fmtPricePlain(b.price_egp)}) يوم ${b.booking_date}.`);
            return `
              <article class="booking-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                  <span class="status-pill ${st.cls}">${st.label}</span>
                  <span class="ltr-num" style="font-size:0.78rem; color:var(--text-muted);">${esc(b.created_at)}</span>
                </div>
                <h2 style="margin:0; font-size:1.05rem;">${esc(isPhotog ? b.client_name : b.photographer_name)} — ${esc(b.package_name)} ${(isPhotog ? b.client_account_deleted : b.photographer_account_deleted) ? `<span style="color:#e5484d; font-size:0.78rem; font-weight:700;">${tr((isPhotog ? b.client_account_deleted : b.photographer_account_deleted) === 2 ? "حساب محذوف نهائي" : "حساب محذوف مؤقت")}</span>` : ""}</h2>
                <div style="font-size:0.88rem; color:var(--text-secondary);">
                  <div>السعر: <strong>${fmtPriceHtml(b.price_egp)}</strong></div>
                  <div>التاريخ: <strong class="ltr-num">${esc(b.booking_date)}</strong> ${b.location ? "· " + esc(b.location) : ""}</div>
                  <div>الموبايل: <span class="ltr-num">${esc(b.client_phone)}</span></div>
                  ${b.notes ? `<div>ملاحظات: ${esc(b.notes)}</div>` : ""}
                </div>
                <div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:auto; padding-top:8px;">
                  ${isPhotog && b.status === "pending" ? `<button type="button" class="btn btn-accent btn-sm" data-bk-status="confirmed" data-bk-id="${b.id}">تأكيد الحجز</button>` : ""}
                  ${isPhotog && b.status === "confirmed" ? `<button type="button" class="btn btn-outline btn-sm" data-bk-status="completed" data-bk-id="${b.id}">تم التنفيذ</button>` : ""}
                  ${b.status !== "cancelled" && b.status !== "completed" ? `<button type="button" class="btn btn-danger btn-sm" data-bk-status="cancelled" data-bk-id="${b.id}">إلغاء</button>` : ""}
                  <a href="https://wa.me/${esc(b.phone_raw)}?text=${wa}" target="_blank" rel="noopener" class="btn btn-whatsapp btn-sm">${ICONS.whatsapp}<span>واتساب</span></a>
                </div>
              </article>
            `;
          }).join("")}</section>`
        : `<div class="empty-state"><h3>لا توجد حجوزات حتى الآن</h3><p>افتح بروفايل أي مصور واختر باقة لإرسال طلب حجز.</p></div>`}
    `;
    document.querySelectorAll("[data-bk-status]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await api(`/api/bookings/${btn.dataset.bkId}/status`, { method: "PUT", body: { status: btn.dataset.bkStatus } });
          toast("تم تحديث حالة الحجز!");
          await loadBookings();
          if (state.dashData) await loadDashboard();
          render();
        } catch (err) { toast(err.message); }
      });
    });
  }

  function renderDashboard() {
    if (state.user && !state.user.photographer_id) {
      // Logged in without a photographer profile yet: create/link one to
      // this same account, in the same session. Owner/admin permissions
      // and the client account stay exactly as they are.
      document.getElementById("app-main").innerHTML = `
        <section class="hero">
          <div class="dash-banner"><h1 class="hero-title dash-title">لوحة تحكم المصور</h1></div>
          <p class="hero-desc dash-hero-desc">انت مسجل دخول بالفعل يا ${esc(state.user.name.split(" ")[0])}، وجلستك كما هي ولم يتم تسجيل خروجك. أنشئ بروفايل مصور مرتبطًا بحسابك الحالي من هنا، من غير حساب تاني.</p>
        </section>
        <section id="link-photographer-profile" class="panel-card" hidden>
          <h2 class="panel-title">ربط بروفايل موجود</h2>
          <p class="hero-desc">لو بروفايلك موجود أصلًا على المنصة، اربطه بحسابك الحالي بدل إنشاء بروفايل جديد، وهيحتفظ بتوثيقه وباقاته وحجوزاته. للمالك: كل البروفايلات الحقيقية ظاهرة هنا بحالة ربطها، ويقدر ينقل بروفايله لحسابه حتى لو كان مرتبطًا بحساب تاني.</p>
          <div id="linkable-profiles"></div>
        </section>
        <form id="create-photographer-profile-form" class="panel-card">
          <h2 class="panel-title">إنشاء بروفايل مصور لحسابك</h2>
          <div class="form-grid">
            <div class="form-field"><label>الاسم / الاستوديو</label><input id="cp-name" class="input" value="${esc(state.user.name)}" required /></div>
            <div class="form-field"><label>رقم الموبايل</label><input id="cp-phone" class="input ltr-num" value="${esc(state.user.phone || "")}" required /></div>
            <div class="form-field"><label>التخصصات (اختر واحدًا أو أكثر)</label>${specialtyPicker("cp-spec")}</div>
            <div class="form-field" style="justify-content:end;"><button type="button" class="btn btn-outline" id="cp-detect-location-btn">📍 حدد مكاني تلقائيًا</button></div>
            <div class="form-field"><label>الدولة</label><select id="cp-country" class="select">${countries().map((c) => `<option value="${esc(c.code)}" ${c.code === "EG" ? "selected" : ""}>${esc(c.name)} (+${esc(c.dial_code)})</option>`).join("")}</select></div>
            <div class="form-field"><label>المدينة</label><select id="cp-city" class="select"></select><input id="cp-city-other" class="input" placeholder="اكتب اسم مدينتك" hidden style="margin-top:6px;" /></div>
            <div class="form-field"><label>المنطقة</label><select id="cp-area" class="select"></select><input id="cp-area-other" class="input" placeholder="اكتب اسم منطقتك" hidden style="margin-top:6px;" /></div>
            <div class="form-field"><label>سعر الباقة الأساسية بالجنيه المصري</label><input id="cp-price" type="number" min="500" step="50" class="input ltr-num" value="2000" required /></div>
          </div>
          <div class="form-field"><label>النبذة التعريفية</label><textarea id="cp-bio" rows="3" class="textarea" placeholder="اكتب نبذة قصيرة عن شغلك"></textarea></div>
          <button type="submit" class="btn btn-accent">إنشاء بروفايل المصور وفتح اللوحة</button>
        </form>
      `;
      // Offer linking an existing profile (e.g. the owner's own verified
      // profile) instead of duplicating it with a new one. The owner
      // sees every real profile with its link status and may transfer
      // one linked to another account; nobody else ever sees those.
      (async () => {
        try {
          const data = await api("/api/me/photographer-profile/linkable");
          // Self-heal stale state: the account is already linked on the
          // server, so open the dashboard instead of the create form.
          if (data.photographer_id) {
            state.user.photographer_id = data.photographer_id;
            await loadDashboard();
            state.view = "dashboard";
            render();
            return;
          }
          const list = data.linkable || [];
          if (!list.length) return;
          const box = document.getElementById("link-photographer-profile");
          const wrap = document.getElementById("linkable-profiles");
          if (!box || !wrap) return;
          wrap.innerHTML = list.map((p) => {
            const status = p.linked_to_me
              ? "مرتبط بحسابك"
              : p.linked
                ? `مرتبط بحساب آخر${p.linked_account_name ? `: ${esc(p.linked_account_name)}` : ""}${p.linked_account_email ? ` (${esc(p.linked_account_email)})` : ""}`
                : "غير مرتبط بحساب";
            const action = p.linked_to_me
              ? ""
              : `<button type="button" class="btn btn-accent" data-link-profile="${esc(p.id)}" data-transfer="${p.linked ? "1" : ""}">${p.linked ? "نقل هذا البروفايل لحسابي" : "ربط هذا البروفايل بحسابي"}</button>`;
            return `
            <div class="panel-card" style="display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:10px;flex-wrap:wrap;">
              <div>
                <strong>${esc(p.name)}</strong>${p.verified ? ` ${ICONS.verified}` : ""}
                <div>${esc(specialtiesLabel(p))}${p.city ? ` · ${esc(p.city)}` : ""}${p.area ? ` — ${esc(p.area)}` : ""}</div>
                <div>${status}</div>
              </div>
              ${action}
            </div>`;
          }).join("");
          box.hidden = false;
          wrap.querySelectorAll("[data-link-profile]").forEach((btn) => {
            btn.addEventListener("click", async () => {
              if (btn.dataset.transfer && !window.confirm(tr("البروفايل ده مرتبط بحساب تاني. تنقله لحسابك؟ هيحتفظ بتوثيقه وباقاته وحجوزاته."))) return;
              try {
                const res = await api("/api/me/photographer-profile/link", {
                  method: "POST",
                  body: { photographer_id: btn.dataset.linkProfile }
                });
                saveSessionUser(res.user);
                await loadPhotographers();
                await loadDashboard();
                state.view = "dashboard";
                toast(res.transferred ? "تم نقل بروفايلك لحسابك!" : "تم ربط بروفايلك الموجود بحسابك!");
                render();
              } catch (err) { toast(err.message); }
            });
          });
        } catch (err) { /* linking is optional; create form stays available */ }
      })();
      const cpCountry = document.getElementById("cp-country");
      const cpCity = document.getElementById("cp-city");
      const fillCpCities = () => {
        cpCity.innerHTML = countryByCode(cpCountry.value).cities.map((c) => `<option value="${esc(c)}">${esc(c)}</option>`).join("") + `<option value="__other__">مدينة أخرى…</option>`;
        document.getElementById("cp-city-other").hidden = true;
        fillAreaSelect("cp-area", "cp-area-other", cpCountry.value, cpCity.value);
      };
      fillCpCities();
      document.getElementById("cp-detect-location-btn")?.addEventListener("click", () => detectProfileLocation("cp"));
      cpCountry.addEventListener("change", fillCpCities);
      cpCity.addEventListener("change", () => {
        document.getElementById("cp-city-other").hidden = cpCity.value !== "__other__";
        fillAreaSelect("cp-area", "cp-area-other", cpCountry.value, cpCity.value);
      });
      document.getElementById("cp-area").addEventListener("change", (e) => {
        document.getElementById("cp-area-other").hidden = e.target.value !== "__other__";
      });
      document.getElementById("create-photographer-profile-form").addEventListener("submit", async (e) => {
        e.preventDefault();
        if (!selectedSpecialties("cp-spec").length) { toast("اختر تخصصًا واحدًا على الأقل"); return; }
        try {
          const res = await api("/api/me/photographer-profile", {
            method: "POST",
            body: {
              name: document.getElementById("cp-name").value.trim(),
              phone: document.getElementById("cp-phone").value.trim(),
              specialties: selectedSpecialties("cp-spec"), specialty: selectedSpecialties("cp-spec")[0],
              country: cpCountry.value,
              city: cpCity.value === "__other__" ? document.getElementById("cp-city-other").value.trim() : cpCity.value,
              area: areaValue("cp-area", "cp-area-other"),
              basic_price_egp: Number(document.getElementById("cp-price").value) || 2000,
              bio: document.getElementById("cp-bio").value.trim()
            }
          });
          saveSessionUser(res.user);
          await loadPhotographers();
          await loadDashboard();
          state.view = "dashboard";
          toast("تم إنشاء بروفايل المصور وربطه بحسابك!");
          render();
        } catch (err) { toast(err.message); }
      });
      return;
    }
    if (!state.user) {
      document.getElementById("app-main").innerHTML = `
        <section class="hero"><div class="dash-banner"><h1 class="hero-title dash-title">لوحة تحكم المصور</h1></div></section>
        <div class="empty-state">
          <h3>سجّل الدخول بحساب مصور لإدارة بروفايلك</h3>
          <p>أنشئ حساب مصور جديد مجانًا لإدارة بروفايلك وباقاتك وحجوزاتك، ويمنحك مدير المنصة علامة التوثيق بعد مراجعة حسابك.</p>
          <button type="button" class="btn btn-accent" id="dash-login-btn">دخول كمصور</button>
        </div>
      `;
      document.getElementById("dash-login-btn").addEventListener("click", () => openModal("auth-modal"));
      return;
    }
    const d = state.dashData;
    if (!d) {
      document.getElementById("app-main").innerHTML = `<div class="empty-state"><p>جاري تحميل بيانات لوحة التحكم...</p></div>`;
      return;
    }
    const p = d.photographer;
    const pendingCount = (d.bookings || []).filter((b) => b.status === "pending").length;

    const managePane = `
      <div class="panel-card" style="margin-bottom:14px;">
        <h2 class="panel-title">إدارة نشر بروفايلك</h2>
        <p style="margin:0 0 12px;">${p.is_published === false
          ? "بروفايلك موقوف مؤقتًا ومش ظاهر للعملاء دلوقتي. إعادة النشر هترجعه يظهر على طول."
          : "بروفايلك منشور وظاهر للعملاء. تقدر توقفه مؤقتًا أو تعيد نشره عشان يطلع فوق في ترتيب «الأحدث»."}</p>
        <div style="display:flex; flex-wrap:wrap; gap:8px;">
          <button type="button" class="btn btn-accent btn-sm" id="republish-profile-btn">إعادة نشر بروفايلي</button>
          ${p.is_published === false
            ? `<button type="button" class="btn btn-outline btn-sm" id="toggle-profile-visibility-btn">إظهار البروفايل</button>`
            : `<button type="button" class="btn btn-danger btn-sm" id="toggle-profile-visibility-btn">إيقاف مؤقت (إخفاء)</button>`}
        </div>
      </div>`;
    const profilePane = managePane + `
      <form id="dash-profile-form" class="panel-card">
        <h2 class="panel-title">بيانات البروفايل الأساسية</h2>
        <div style="margin-bottom:14px;">
          <span>
            <strong style="display:block;">صورة البروفايل</strong>
            <span style="display:flex; gap:8px; margin-top:8px; flex-wrap:wrap;">
              <label class="btn btn-outline btn-sm" style="cursor:pointer;">${p.avatar_url ? "تغيير الصورة" : "رفع صورة"}<input id="dp-avatar-file" type="file" accept="image/*" hidden /></label>
              ${p.avatar_url ? `<button type="button" class="btn btn-danger btn-sm" id="dp-avatar-remove">حذف الصورة</button>` : ""}
            </span>
          </span>
        </div>
        <div class="form-grid">
          <div class="form-field"><label>الاسم / الاستوديو</label><input id="dp-name" class="input" value="${esc(p.name)}" required /></div>
          <div class="form-field"><label>رقم الموبايل</label><input id="dp-phone" class="input ltr-num" value="${esc(p.phone_display)}" required /></div>
          <div class="form-field"><label>التخصصات (اختر واحدًا أو أكثر)</label>${specialtyPicker("dp-spec", p.specialties?.length ? p.specialties : [p.specialty])}</div>
          <div class="form-field" style="justify-content:end;"><button type="button" class="btn btn-outline" id="dp-detect-location-btn">📍 حدد مكاني تلقائيًا</button></div>
          <div class="form-field"><label>الدولة</label><select id="dp-country" class="select">${countries().map((c) => `<option value="${esc(c.code)}" ${(p.country || "EG") === c.code ? "selected" : ""}>${esc(c.name)} (+${esc(c.dial_code)})</option>`).join("")}</select></div>
          <div class="form-field"><label>المدينة</label><select id="dp-city" class="select">${[...new Set([p.city, ...countryByCode(p.country || "EG").cities])].map((c) => `<option value="${esc(c)}" ${p.city === c ? "selected" : ""}>${esc(c)}</option>`).join("")}<option value="__other__">مدينة أخرى…</option></select><input id="dp-city-other" class="input" placeholder="اكتب اسم مدينتك" hidden style="margin-top:6px;" /></div>
          <div class="form-field"><label>المنطقة</label><select id="dp-area" class="select"></select><input id="dp-area-other" class="input" placeholder="اكتب اسم منطقتك" hidden style="margin-top:6px;" /></div>
          <div class="form-field"><label>سنوات الخبرة</label><input id="dp-exp" type="number" min="0" class="input ltr-num" value="${p.years_exp}" /></div>
        </div>
        <div class="form-field"><label>النبذة التعريفية</label><textarea id="dp-bio" rows="3" class="textarea">${esc(p.bio)}</textarea></div>
        <div class="form-field"><label>المعدات (مفصولة بفاصلة)</label><input id="dp-gear" class="input ltr-num" value="${esc((p.gear || []).join(", "))}" /></div>
        <button type="submit" class="btn btn-accent">حفظ التعديلات</button>
      </form>
    `;

    const packagesPane = `
      <div class="panel-card">
        <h2 class="panel-title">إضافة باقة سعرية جديدة</h2>
        <form id="dash-add-pkg-form">
          <div class="form-grid">
            <div class="form-field"><label>اسم الباقة</label><input id="np-name" class="input" required placeholder="مثال: باقة خطوبة" /></div>
            <div class="form-field"><label>السعر بالجنيه المصري (يُحوّل تلقائياً)</label><input id="np-price" type="number" min="100" step="50" class="input ltr-num" required value="3000" /></div>
            <div class="form-field"><label>المدة</label><input id="np-dur" class="input" value="3 ساعات" /></div>
            <div class="form-field" style="justify-content:center;"><label style="display:flex; align-items:center; gap:6px;"><input id="np-feat" type="checkbox" /> تمييز كـ "الأكثر طلباً"</label></div>
          </div>
          <div class="form-field"><label>المميزات (ميزة في كل سطر)</label><textarea id="np-features" rows="3" class="textarea" placeholder="50 صورة معدلة&#10;تسليم خلال 3 أيام"></textarea></div>
          <button type="submit" class="btn btn-accent">+ إضافة الباقة</button>
        </form>
      </div>
      <div class="pricing-grid">
        ${(p.packages || []).map((pk) => `
          <article class="price-card ${pk.featured ? "featured" : ""}">
            ${pk.featured ? `<span class="price-card-badge">الأكثر طلباً</span>` : ""}
            <h3 style="margin:0;">${esc(pk.name)}</h3>
            <div class="price-amount">${fmtPriceHtml(pk.price_egp)} <small>· ${esc(pk.duration)}</small></div>
            <ul class="price-features">${(pk.features || []).map((f) => `<li>${ICONS.check}<span>${esc(f)}</span></li>`).join("")}</ul>
            ${pk.is_active === false ? `<span class="status-pill status-pending">مخفية عن العملاء</span>` : ""}
            <div style="display:flex; flex-wrap:wrap; gap:6px;">
              <button type="button" class="btn btn-outline btn-sm" data-edit-pkg="${pk.id}">تعديل</button>
              <button type="button" class="btn btn-outline btn-sm" data-duplicate-pkg="${pk.id}">تكرار</button>
              <button type="button" class="btn btn-outline btn-sm" data-toggle-pkg="${pk.id}" data-pkg-active="${pk.is_active === false ? "0" : "1"}">${pk.is_active === false ? "إظهار" : "إخفاء"}</button>
              <button type="button" class="btn btn-danger btn-sm" data-del-pkg="${pk.id}">حذف الباقة</button>
            </div>
          </article>
        `).join("")}
      </div>
    `;

    const photosPane = `
      <div class="panel-card">
        <h2 class="panel-title">رفع صورة أو فيديو إلى معرض أعمالك</h2>
        <form id="dash-upload-form" class="form-grid" style="align-items:end;">
          <div class="form-field" style="margin:0;"><label>اختر صورة أو فيديو (JPG / PNG / WebP / MP4)</label><input id="up-file" type="file" accept="image/*,video/mp4,video/webm,video/quicktime,.mov" class="input" required /><small>مساحتك الإجمالية: ${Number(p.storage_used_mb) || 0} من ${Number(p.storage_limit_mb) || 50} ميجابايت (المتبقي ${p.storage_remaining_mb != null ? Number(p.storage_remaining_mb) : (Number(p.storage_limit_mb) || 50)})</small></div>
          <div class="form-field" style="margin:0;"><label>عنوان الصورة أو الفيديو</label><input id="up-title" class="input" placeholder="مثال: جلسة تصوير في القاهرة" /></div>
          <button type="submit" class="btn btn-accent">رفع للسيرفر</button>
        </form>
        <a href="./montage/" target="_blank" rel="noopener" style="display:flex; align-items:center; justify-content:center; gap:12px; margin-top:14px; padding:16px 20px; border-radius:16px; background:linear-gradient(135deg,#e8b34b,#b87c32); color:#181816; font-size:20px; font-weight:800; letter-spacing:.5px; text-decoration:none; box-shadow:0 8px 24px rgba(184,124,50,.35);"><span style="font-size:34px; line-height:1;">🎬</span><span>Kadr Cut</span></a>
        <small>محرر الفيديو بتاع كادر: قص ودمج وكتابة وفلاتر، وبعدين ارفع النتيجة لمعرضك.</small>
        <div class="dash-portfolio-grid">
          ${(p.portfolio || []).map((it) => `
            <div class="dash-photo-tile">
              ${isVideoItem(it)
                ? `<video src="${esc(it.src)}" muted playsinline preload="metadata" controls></video><span class="gallery-video-badge">▶ فيديو</span>`
                : `<img src="${esc(it.src)}" alt="${esc(it.title)}" />`}
              <button type="button" class="dash-photo-del" data-del-photo="${it.id}" title="حذف العمل">✕</button>
            </div>
          `).join("")}
        </div>
      </div>
    `;

    const availAll = p.availability || [];
    const freeDays = availAll.filter((a) => a.status === "available");
    const busyDays = availAll.filter((a) => a.status !== "available");
    const availStatusByDate = Object.fromEntries(availAll.map((a) => [a.date, a.status]));
    if (!state.availMonth) { const n = new Date(); state.availMonth = `${n.getFullYear()}-${String(n.getMonth() + 1).padStart(2, "0")}`; }
    const [avY, avM] = state.availMonth.split("-").map(Number);
    const avFirst = new Date(avY, avM - 1, 1);
    const avDaysInMonth = new Date(avY, avM, 0).getDate();
    const avMonthName = avFirst.toLocaleDateString(document.documentElement.lang === "en" ? "en-US" : "ar-EG", { month: "long", year: "numeric" });
    const avCells = [];
    for (let i = 0; i < avFirst.getDay(); i++) avCells.push("<span></span>");
    for (let d = 1; d <= avDaysInMonth; d++) {
      const iso = `${avY}-${String(avM).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
      const st = availStatusByDate[iso];
      const sel = state.availSelected.includes(iso);
      const bg = sel ? "var(--accent,#e8b34b)" : st === "available" ? "rgba(46,160,67,.25)" : st ? "rgba(220,53,69,.25)" : "transparent";
      const fg = sel ? "#181816" : "inherit";
      avCells.push(`<button type="button" data-avail-day="${iso}" style="padding:10px 0;border:1px solid var(--border,#444);border-radius:10px;background:${bg};color:${fg};font-weight:${sel ? 800 : 600};cursor:pointer;">${d}</button>`);
    }
    const dayChip = (a, openable) => `<span class="avail-chip ${a.status === "booked" ? "booked" : a.status === "available" ? "open" : "busy"}"><span class="ltr-num">${esc(a.date)}</span> · ${esc(a.note || a.status)}${openable ? `<button type="button" data-open-date="${esc(a.date)}" style="border:0;background:none;color:inherit;font-weight:800;padding:0 3px;" title="فتح اليوم">✕</button>` : ""}</span>`;
    const availPane = `
      <div class="panel-card">
        <h2 class="panel-title">إدارة مواعيد التوفر</h2>
        <p style="font-size:0.88rem;color:var(--text-secondary);margin:0 0 12px;">حدد أيام كتير من التقويم وبعدين دوس متاح أو غير متاح، وكرر على قد ما تحب.</p>
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;">
          <button type="button" class="btn btn-outline btn-sm" data-avail-month="-1">‹</button>
          <strong>${esc(avMonthName)}</strong>
          <button type="button" class="btn btn-outline btn-sm" data-avail-month="1">›</button>
        </div>
        <div style="display:grid;grid-template-columns:repeat(7,1fr);gap:6px;margin-bottom:12px;">${avCells.join("")}</div>
        <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:16px;">
          <strong><span class="ltr-num">${state.availSelected.length}</span> يوم محدد</strong>
          <button type="button" class="btn btn-accent" data-avail-apply="available">✅ متاح</button>
          <button type="button" class="btn btn-danger" data-avail-apply="busy">⛔ غير متاح</button>
          <input id="av-note" class="input" placeholder="ملاحظة (اختياري)" style="flex:1;min-width:140px;" />
        </div>
        <h3 class="panel-title" style="font-size:1rem;">الأيام الفاضية (متاح)</h3>
        <div class="avail-grid" style="margin-bottom:14px;">${freeDays.map((a) => dayChip(a, false)).join("") || `<span class="avail-chip open">لسه ما حددتش أيام فاضية</span>`}</div>
        <h3 class="panel-title" style="font-size:1rem;">الأيام المش فاضية (غير متاح)</h3>
        <div class="avail-grid">${busyDays.map((a) => dayChip(a, a.status !== "booked")).join("") || `<span class="avail-chip open">لسه ما حددتش أيام مش فاضية</span>`}</div>
      </div>
    `;


    const fd = state.featuredData;
    const featuredPane = fd?.enabled ? `
      <div class="panel-card">
        <h2 class="panel-title">⭐ المصور المميز</h2>
        <p style="font-size:0.9rem; color:var(--text-secondary);">ميّز بروفايلك عشان يظهر في أول نتائج البحث مع شارة «مصور مميز» طول مدة الخطة.</p>
        ${fd.is_featured ? `<p><span class="status-pill status-confirmed">مميز حاليًا حتى <span class="ltr-num">${esc((fd.featured_until || "").slice(0, 10))}</span></span></p>` : ""}
        <form id="featured-order-form">
          <div class="form-grid">
            <div class="form-field"><label>الخطة</label>
              <select id="featured-days" class="select">
                ${(fd.plans || []).map((pl) => `<option value="${pl.days}">${pl.days} يوم — ${fmtPricePlain(pl.price_egp)}</option>`).join("")}
              </select>
            </div>
            <div class="form-field"><label>ملاحظة الدفع (رقم التحويل مثلًا)</label>
              <input id="featured-note" class="input" maxlength="300" placeholder="اكتب بيانات التحويل بعد الدفع" />
            </div>
          </div>
          <button type="submit" class="btn btn-accent">طلب التمييز</button>
          <p style="font-size:0.84rem; color:var(--text-secondary);">الطلب بيتراجع من الإدارة بعد تأكيد الدفع، والتمييز بيبدأ من وقت الاعتماد.</p>
        </form>
        ${(fd.orders || []).length ? `<div class="bookings-list" style="margin-top:12px;">${fd.orders.map((o) => `
          <article class="booking-card">
            <strong>${o.days} يوم · ${fmtPriceHtml(o.price_egp)}</strong>
            <span class="status-pill ${o.status === "approved" ? "status-confirmed" : "status-pending"}">${o.status === "approved" ? "معتمد" : o.status === "rejected" ? "مرفوض" : "قيد المراجعة"}</span>
            ${o.ends_at ? `<div style="font-size:0.85rem;">ينتهي: <span class="ltr-num">${esc(o.ends_at.slice(0, 10))}</span></div>` : ""}
          </article>`).join("")}</div>` : ""}
      </div>` : "";
    const teamPane = can("team") ? `
      <div class="bookings-list">
        <article class="booking-card">
          <strong>إضافة عضو إدارة</strong>
          <p style="font-size:0.86rem; color:var(--text-secondary);">اكتب بريد العضو واختر دوره. لو لسه ما سجلش، الدعوة تتفعّل تلقائيًا أول ما يسجل بنفس البريد.</p>
          <div style="display:flex; flex-wrap:wrap; gap:6px;">
            <input type="email" id="team-email" placeholder="email@example.com" style="flex:1; min-width:200px;">
            <select id="team-role">
              <option value="admin">أدمن</option>
              <option value="moderator" selected>مشرف</option>
              <option value="editor">محرر</option>
            </select>
            <button type="button" class="btn btn-accent btn-sm" id="team-add-btn">إضافة</button>
          </div>
        </article>
        ${[...(state.teamData?.members || []), ...(state.teamData?.invites || [])].map((m) => `
          <article class="booking-card">
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <strong>${esc(m.name || m.email)}</strong>
              <span class="status-pill ${m.is_owner ? "status-confirmed" : "status-pending"}">${esc(ADMIN_ROLE_LABELS[m.admin_role] || m.admin_role)}${m.pending ? " · دعوة معلقة" : ""}</span>
            </div>
            <div style="font-size:0.86rem; color:var(--text-secondary);" dir="ltr">${esc(m.email)}</div>
            ${m.is_owner ? `<p style="font-size:0.84rem;">حساب المالك ثابت ولا يمكن تعديله أو حذفه.</p>` : `
            <div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:auto;">
              <select data-team-role="${esc(m.email)}">
                ${["admin", "moderator", "editor"].map((r) => `<option value="${r}" ${m.admin_role === r ? "selected" : ""}>${ADMIN_ROLE_LABELS[r]}</option>`).join("")}
              </select>
              <button type="button" class="btn btn-outline btn-sm" data-team-save="${esc(m.email)}">حفظ الدور</button>
              <button type="button" class="btn btn-danger btn-sm" data-team-remove="${esc(m.email)}">إزالة</button>
            </div>`}
          </article>
        `).join("")}
      </div>
    ` : "";
    // Temporary note for photographers only: add photos of their work.
    // It stays until the photographer closes it (remembered per profile
    // on this device), and never shows to clients, guests or staff --
    // this dashboard itself is photographer-only.
    const showPhotoNote = (() => { try { return !localStorage.getItem("kadr_photo_note_dismissed_" + p.id); } catch { return true; } })();
    document.getElementById("app-main").innerHTML = `
      <section class="hero">
        <div class="dash-banner"><h1 class="hero-title dash-title">لوحة تحكم المصور</h1></div>
        <p class="hero-desc dash-hero-desc">عدّل بياناتك، باقاتك، صورك، ومواعيد التوفر وتظهر فوراً لكل العملاء.</p>
        <div class="dash-hero-actions"><button type="button" class="btn btn-outline btn-sm" data-qr-profile="${esc(p.id)}" data-qr-name="${esc(p.name)}" aria-label="الباركود">${ICONS.qr}<span>الباركود</span></button><button type="button" class="btn btn-outline btn-sm" data-open-profile="${esc(p.id)}">معاينة بروفايلي العام</button></div>
      </section>

      ${showPhotoNote ? `
      <div class="photo-note" role="note">
        <div class="photo-note-text">
          <strong>📸 ملحوظة: يُفضّل تضيف صور من شغلك</strong>
          <p>صور شغلك بتظهر في السلايدر اللي فوق بروفايلك، وبتخلي العملاء يشوفوا مستواك ويثقوا فيك ويحجزوا أسرع.</p>
        </div>
        <button type="button" class="btn btn-accent btn-sm" id="photo-note-add">ضيف صور شغلك</button>
        <button type="button" class="photo-note-close" id="photo-note-close" aria-label="إغلاق الملحوظة" title="إغلاق الملحوظة">✕</button>
      </div>` : ""}

      <div class="dash-stats">
        <button type="button" class="dash-stat" data-dstat="reviews" title="افتح تقييماتك"><strong class="ltr-num">${Number(p.rating).toFixed(1)} ★</strong><span>تقييمك العام (${p.review_count})</span></button>
        <button type="button" class="dash-stat ${state.dashTab === "packages" ? "active" : ""}" data-dstat="packages" title="افتح الباقات والأسعار"><strong class="ltr-num">${p.packages.length}</strong><span>الباقات المنشورة</span></button>
        <button type="button" class="dash-stat ${state.dashTab === "photos" ? "active" : ""}" data-dstat="photos" title="افتح رفع وإدارة الصور والفيديو"><strong class="ltr-num">${p.portfolio.length}</strong><span>أعمال المعرض</span></button>
        <button type="button" class="dash-stat" data-dstat="bookings" title="افتح الحجوزات"><strong class="ltr-num">${pendingCount}</strong><span>حجوزات بانتظار التأكيد</span></button>
        <div class="dash-stat" title="كام واحد دخل زار بروفايلك"><strong class="ltr-num">${(p.profile_visits?.visitors ?? 0)}</strong><span>👁 زيارات بروفايلك (${(p.profile_visits?.today_visitors ?? 0)} النهاردة)</span></div>
      </div>

      <div class="tabs-bar">
        <button type="button" class="tab-btn ${state.dashTab === "profile" ? "active" : ""}" data-dtab="profile">البيانات الأساسية</button>
        <button type="button" class="tab-btn ${state.dashTab === "packages" ? "active" : ""}" data-dtab="packages">الباقات والأسعار</button>
        <button type="button" class="tab-btn ${state.dashTab === "photos" ? "active" : ""}" data-dtab="photos">رفع وإدارة الصور</button>
        <button type="button" class="tab-btn ${state.dashTab === "availability" ? "active" : ""}" data-dtab="availability">مواعيد التوفر</button>
        ${fd?.enabled ? `<button type="button" class="tab-btn ${state.dashTab === "featured" ? "active" : ""}" data-dtab="featured">⭐ المصور المميز</button>` : ""}
      </div>

      ${state.dashTab === "profile" ? profilePane : state.dashTab === "packages" ? packagesPane : state.dashTab === "photos" ? photosPane : state.dashTab === "featured" && fd?.enabled ? featuredPane : availPane}
    `;

    document.getElementById("photo-note-close")?.addEventListener("click", () => {
      try { localStorage.setItem("kadr_photo_note_dismissed_" + p.id, "1"); } catch {}
      document.querySelector(".photo-note")?.remove();
    });
    document.getElementById("photo-note-add")?.addEventListener("click", () => {
      state.dashTab = "photos";
      renderDashboard();
      document.querySelector(".tabs-bar")?.scrollIntoView({ behavior: "smooth", block: "start" });
    });
    document.querySelectorAll("[data-dtab]").forEach((b) => b.addEventListener("click", () => { state.dashTab = b.dataset.dtab; renderDashboard(); }));
    // The stat squares themselves are clickable: each opens its section.
    document.querySelectorAll("[data-dstat]").forEach((b) => b.addEventListener("click", async () => {
      const target = b.dataset.dstat;
      if (target === "packages" || target === "photos") {
        state.dashTab = target;
        renderDashboard();
        document.querySelector(".tabs-bar")?.scrollIntoView({ behavior: "smooth", block: "start" });
      } else if (target === "reviews") {
        await openProfile(p.id);
      } else if (target === "bookings") {
        state.view = "bookings"; state.selectedId = null; state.selectedProfile = null;
        await loadBookings();
        window.scrollTo({ top: 0, behavior: "smooth" });
        render();
      }
    }));
    document.getElementById("featured-order-form")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        await api("/api/me/featured/orders", { method: "POST", body: {
          days: Number(document.getElementById("featured-days").value),
          payment_note: document.getElementById("featured-note").value.trim()
        }});
        toast("تم إرسال طلب التمييز، هيتراجع بعد تأكيد الدفع");
        await loadDashboard(); renderDashboard();
      } catch (err) { toast(err.message); }
    });
    bindCardActions();

    document.getElementById("dp-detect-location-btn")?.addEventListener("click", () => detectProfileLocation("dp"));
    document.getElementById("dp-country")?.addEventListener("change", (e) => {
      const citySel = document.getElementById("dp-city");
      citySel.innerHTML = countryByCode(e.target.value).cities.map((c) => `<option value="${esc(c)}">${esc(c)}</option>`).join("") + `<option value="__other__">مدينة أخرى…</option>`;
      document.getElementById("dp-city-other").hidden = true;
    });
    if (document.getElementById("dp-area")) {
      const dpP = state.dashData?.photographer;
      fillAreaSelect("dp-area", "dp-area-other", document.getElementById("dp-country").value, document.getElementById("dp-city").value, dpP?.area || "");
      document.getElementById("dp-area").addEventListener("change", (e) => {
        document.getElementById("dp-area-other").hidden = e.target.value !== "__other__";
      });
      document.getElementById("dp-country")?.addEventListener("change", (e) => {
        const citySel = document.getElementById("dp-city");
        citySel.innerHTML = countryByCode(e.target.value).cities.map((c) => `<option value="${esc(c)}">${esc(c)}</option>`).join("") + `<option value="__other__">مدينة أخرى…</option>`;
        fillAreaSelect("dp-area", "dp-area-other", e.target.value, citySel.value);
      });
    }
    document.getElementById("dp-city")?.addEventListener("change", (e) => {
      document.getElementById("dp-city-other").hidden = e.target.value !== "__other__";
      fillAreaSelect("dp-area", "dp-area-other", document.getElementById("dp-country").value, e.target.value);
    });
    document.getElementById("dp-avatar-file")?.addEventListener("change", async (e) => {
      const file = e.target.files?.[0];
      if (!file) return;
      try {
        const fd = new FormData();
        fd.append("file", file);
        const up = await api("/api/upload", { method: "POST", body: fd });
        const res = await api("/api/me/photographer", { method: "PUT", body: { avatar_url: up.url } });
        state.dashData.photographer = res.photographer;
        await loadPhotographers();
        toast("تم تحديث صورة البروفايل!");
        renderDashboard();
      } catch (err) { toast(err.message); }
    });
    document.getElementById("dp-avatar-remove")?.addEventListener("click", async () => {
      if (!window.confirm(tr("تحذف صورة البروفايل؟"))) return;
      try {
        const res = await api("/api/me/photographer", { method: "PUT", body: { avatar_url: "" } });
        state.dashData.photographer = res.photographer;
        await loadPhotographers();
        toast("تم حذف صورة البروفايل");
        renderDashboard();
      } catch (err) { toast(err.message); }
    });
    document.getElementById("dash-profile-form")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!selectedSpecialties("dp-spec").length) { toast("اختر تخصصًا واحدًا على الأقل"); return; }
      try {
        const res = await api("/api/me/photographer", {
          method: "PUT",
          body: {
            name: document.getElementById("dp-name").value.trim(),
            phone: document.getElementById("dp-phone").value.trim(),
            specialties: selectedSpecialties("dp-spec"), specialty: selectedSpecialties("dp-spec")[0],
            country: document.getElementById("dp-country").value,
            city: document.getElementById("dp-city").value === "__other__"
              ? document.getElementById("dp-city-other").value.trim()
              : document.getElementById("dp-city").value,
            area: areaValue("dp-area", "dp-area-other"),
            years_exp: Number(document.getElementById("dp-exp").value) || 1,
            bio: document.getElementById("dp-bio").value.trim(),
            gear: document.getElementById("dp-gear").value.split(",").map((x) => x.trim()).filter(Boolean)
          }
        });
        state.dashData.photographer = res.photographer;
        state.user.name = res.photographer.name;
        await loadPhotographers();
        toast("تم حفظ بيانات بروفايلك بنجاح!");
        syncChrome();
      } catch (err) { toast(err.message); }
    });

    document.getElementById("dash-add-pkg-form")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        const features = document.getElementById("np-features").value.split("\n").map((x) => x.trim()).filter(Boolean);
        const editingId = state.editingPackageId;
        const res = await api(editingId ? `/api/me/packages/${editingId}` : "/api/me/packages", {
          method: editingId ? "PUT" : "POST",
          body: {
            name: document.getElementById("np-name").value.trim(),
            price_egp: Number(document.getElementById("np-price").value) || 1000,
            duration: document.getElementById("np-dur").value.trim(),
            featured: document.getElementById("np-feat").checked,
            features
          }
        });
        state.dashData.photographer = res.photographer;
        state.editingPackageId = null;
        await loadPhotographers();
        toast(editingId ? "تم تعديل الباقة بنجاح!" : "تم إضافة الباقة بنجاح!");
        renderDashboard();
      } catch (err) { toast(err.message); }
    });

    document.getElementById("republish-profile-btn")?.addEventListener("click", async () => {
      try {
        const res = await api("/api/me/photographer/republish", { method: "POST" });
        state.dashData.photographer = res.photographer;
        await loadPhotographers();
        toast("تمت إعادة نشر بروفايلك!");
        renderDashboard();
      } catch (err) { toast(err.message); }
    });
    document.getElementById("toggle-profile-visibility-btn")?.addEventListener("click", async () => {
      const show = state.dashData.photographer.is_published === false;
      if (!show && !window.confirm(tr("توقف بروفايلك مؤقتًا؟ مش هيظهر للعملاء لحد ما تعيد نشره."))) return;
      try {
        const res = await api("/api/me/photographer/visibility", { method: "PUT", body: { is_published: show } });
        state.dashData.photographer = res.photographer;
        await loadPhotographers();
        toast(show ? "بروفايلك بقى ظاهر للعملاء" : "تم إيقاف بروفايلك مؤقتًا");
        renderDashboard();
      } catch (err) { toast(err.message); }
    });
    document.querySelectorAll("[data-edit-pkg]").forEach((b) => b.addEventListener("click", () => {
      const pk = (state.dashData.photographer.packages || []).find((x) => x.id === Number(b.dataset.editPkg));
      if (!pk) return;
      state.editingPackageId = pk.id;
      document.getElementById("np-name").value = pk.name;
      document.getElementById("np-price").value = pk.price_egp;
      document.getElementById("np-dur").value = pk.duration;
      document.getElementById("np-feat").checked = !!pk.featured;
      document.getElementById("np-features").value = (pk.features || []).join("\n");
      document.querySelector("#dash-add-pkg-form button[type=submit]").textContent = "حفظ تعديل الباقة";
      document.getElementById("np-name").focus();
      window.scrollTo({ top: 0, behavior: "smooth" });
    }));
    document.querySelectorAll("[data-duplicate-pkg]").forEach((b) => b.addEventListener("click", async () => {
      try {
        const res = await api(`/api/me/packages/${b.dataset.duplicatePkg}/duplicate`, { method: "POST" });
        state.dashData.photographer = res.photographer;
        toast("اتعملت نسخة من الباقة، عدّلها زي ما تحب");
        renderDashboard();
      } catch (err) { toast(err.message); }
    }));
    document.querySelectorAll("[data-toggle-pkg]").forEach((b) => b.addEventListener("click", async () => {
      try {
        const show = b.dataset.pkgActive !== "1";
        const res = await api(`/api/me/packages/${b.dataset.togglePkg}/visibility`, { method: "PUT", body: { is_published: show } });
        state.dashData.photographer = res.photographer;
        await loadPhotographers();
        toast(show ? "الباقة بقت ظاهرة للعملاء" : "تم إخفاء الباقة عن العملاء");
        renderDashboard();
      } catch (err) { toast(err.message); }
    }));
    document.querySelectorAll("[data-del-pkg]").forEach((b) => b.addEventListener("click", async () => {
      if (!window.confirm(tr("تحذف الباقة دي نهائيًا؟"))) return;
      try {
        const res = await api(`/api/me/packages/${b.dataset.delPkg}`, { method: "DELETE" });
        state.dashData.photographer = res.photographer;
        await loadPhotographers();
        toast("تم حذف الباقة");
        renderDashboard();
      } catch (err) { toast(err.message); }
    }));

    document.getElementById("dash-upload-form")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      const file = document.getElementById("up-file").files?.[0];
      if (!file) return;
      const storageLimitMb = Number(state.dashData?.photographer?.storage_limit_mb) || 50;
      const storageUsedMb = Number(state.dashData?.photographer?.storage_used_mb) || 0;
      const storageRemainingMb = Number(state.dashData?.photographer?.storage_remaining_mb ?? (storageLimitMb - storageUsedMb));
      if (file.size > storageRemainingMb * 1024 * 1024) {
        toast(`مساحتك الإجمالية ${storageLimitMb} ميجابايت (المستخدم ${storageUsedMb} والمتبقي ${storageRemainingMb}) — امسح حاجة من أعمالك أو اطلب من الإدارة تزود مساحتك`);
        return;
      }
      try {
        const fd = new FormData();
        fd.append("file", file);
        const up = await api("/api/upload", { method: "POST", body: fd });
        const isVideo = up.media_type === "video";
        const title = document.getElementById("up-title").value.trim() || (isVideo ? "فيديو جديد" : "صورة جديدة");
        const res = await api("/api/me/portfolio", { method: "POST", body: { image_url: up.url, title, media_type: up.media_type || "" } });
        state.dashData.photographer = res.photographer;
        toast(isVideo ? "تم رفع الفيديو وحفظه على السيرفر!" : "تم رفع الصورة وحفظها على السيرفر!");
        renderDashboard();
      } catch (err) { toast(err.message); }
    });

    document.querySelectorAll("[data-del-photo]").forEach((b) => b.addEventListener("click", async () => {
      try {
        const res = await api(`/api/me/portfolio/${b.dataset.delPhoto}`, { method: "DELETE" });
        state.dashData.photographer = res.photographer;
        toast("تم حذف العمل");
        renderDashboard();
      } catch (err) { toast(err.message); }
    }));

    document.querySelectorAll("[data-avail-day]").forEach((b) => b.addEventListener("click", () => {
      const d = b.dataset.availDay;
      state.availSelected = state.availSelected.includes(d)
        ? state.availSelected.filter((x) => x !== d)
        : [...state.availSelected, d];
      renderDashboard();
    }));
    document.querySelectorAll("[data-avail-month]").forEach((b) => b.addEventListener("click", () => {
      const [y, m] = state.availMonth.split("-").map(Number);
      const dt = new Date(y, m - 1 + Number(b.dataset.availMonth), 1);
      state.availMonth = `${dt.getFullYear()}-${String(dt.getMonth() + 1).padStart(2, "0")}`;
      renderDashboard();
    }));
    document.querySelectorAll("[data-avail-apply]").forEach((b) => b.addEventListener("click", async () => {
      if (!state.availSelected.length) { toast("حدد يوم واحد على الأقل"); return; }
      try {
        const res = await api("/api/me/availability/bulk", {
          method: "POST",
          body: { dates: state.availSelected, status: b.dataset.availApply, note: document.getElementById("av-note")?.value.trim() || "" }
        });
        state.dashData.photographer = res.photographer;
        state.availSelected = [];
        toast("تم تحديث مواعيد التوفر!");
        renderDashboard();
      } catch (err) { toast(err.message); }
    }));
    document.querySelectorAll("[data-open-date]").forEach((b) => b.addEventListener("click", async () => {
      try {
        const res = await api("/api/me/availability", { method: "POST", body: { date: b.dataset.openDate, status: "available" } });
        state.dashData.photographer = res.photographer;
        toast("تم فتح اليوم للحجز");
        renderDashboard();
      } catch (err) { toast(err.message); }
    }));
  }

  let visitorsLivePoll = null;
  async function refreshVisitorsLive() {
    if (state.view !== "admin" || !isStaff() || document.hidden) return;
    try {
      const visitors = (await api("/api/admin/visitors")).visitors;
      if (!visitors) return;
      state.visitorsData = visitors;
      if (state.adminData) state.adminData.visitors = visitors;
      document.querySelectorAll("[data-live-visitors-now]").forEach((el) => { el.textContent = visitors.now ?? 0; });
      document.querySelectorAll("[data-live-registered-visitors]").forEach((el) => { el.textContent = visitors.registered?.total ?? 0; });
      document.querySelectorAll("[data-live-registered-today]").forEach((el) => { el.textContent = visitors.registered?.today ?? 0; });
      ["today", "week", "month", "year"].forEach((period) => {
        document.querySelectorAll(`[data-live-visitors-unique="${period}"]`).forEach((el) => { el.textContent = visitors[period]?.unique_visitors ?? 0; });
        document.querySelectorAll(`[data-live-visitors-visits="${period}"]`).forEach((el) => { el.textContent = visitors[period]?.visits ?? 0; });
      });
    } catch {}
  }
  function startVisitorsLivePoll() {
    if (visitorsLivePoll) return;
    visitorsLivePoll = setInterval(refreshVisitorsLive, 2000);
  }

  async function loadAdmin() {
    if (!isStaff()) { state.adminData = null; state.teamData = null; state.accountsData = null; state.visitorsData = null; state.adminSupportData = null; state.adminSupportThread = null; state.adminFeaturedData = null; return; }
    state.adminData = await api("/api/admin/overview");
    state.visitorsData = state.adminData.visitors || null;
    state.teamData = can("team") ? await api("/api/admin/members") : null;
    state.accountsData = can("accounts") ? await api("/api/admin/accounts") : null;
    state.adminSupportData = can("support") ? await api("/api/admin/support/conversations") : null;
    state.adminFeaturedData = can("featured") ? await api("/api/admin/featured") : null;
    startVisitorsLivePoll();
  }

  function renderAdmin() {
    if (!isStaff()) {
      document.getElementById("app-main").innerHTML = `
        <section class="hero"><h1 class="hero-title">لوحة تحكم الإدارة</h1></section>
        <div class="empty-state">
          <h3>سجّل الدخول بحساب مدير الموقع</h3>
          <p>تحكم كامل في توثيق وحذف المصورين، متابعة الحجوزات، وحذف التقييمات المخالفة.</p>
          <button type="button" class="btn btn-accent" id="adm-login-btn">دخول كمدير</button>
        </div>
      `;
      document.getElementById("adm-login-btn").addEventListener("click", () => openModal("auth-modal"));
      return;
    }
    const d = state.adminData;
    if (!d) {
      document.getElementById("app-main").innerHTML = `<div class="empty-state"><p>جاري تحميل بيانات الإدارة...</p></div>`;
      return;
    }
    const s = d.stats;

    const adminFilteredPhotographers = d.photographers.filter((p) =>
      (!state.area || p.area === state.area) &&
      (!state.minPrice || (p.min_price_egp || 0) >= Number(state.minPrice)) &&
      (!state.maxPrice || ((p.min_price_egp || 0) > 0 && (p.min_price_egp || 0) <= Number(state.maxPrice))) &&
      (!state.minRating || (p.rating || 0) >= Number(state.minRating)) &&
      (!state.verifiedOnly || p.verified));
    const photographersPane = `
      <div class="panel-card" style="margin-bottom:12px;">
        <h3 style="margin:0 0 6px;">فلاتر البحث المتقدمة</h3>
        <p style="font-size:0.88rem; color:var(--text-secondary); margin:0;">الفلاتر دي اتنقلت هنا في الداش بورد، وبتفلتر قائمة المصورين تحت على طول.</p>
        ${advancedFiltersHtml(d.photographers)}
      </div>
      <div class="bookings-list">
        ${adminFilteredPhotographers.map((p) => `
          <article class="booking-card">
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <strong>${esc(p.name)} ${p.verified ? ICONS.verified : ""} ${coopBadge(p.cooperative, p.cooperative_label, p.cooperative_color)}</strong>
              ${p.archived ? `<span class="status-pill" style="background:#c0392b;color:#fff;">محذوف</span>` : `<span class="status-pill ${p.verified ? "status-confirmed" : "status-pending"}">${p.verified ? "موثّق" : "غير موثّق"}</span>`}
            </div>
            <div style="font-size:0.86rem; color:var(--text-secondary);">
              <div>${esc(specialtiesLabel(p))} · ${esc(locationLabel(p))}</div>
              <div>الموبايل: <span class="ltr-num">${esc(p.phone_display)}</span> · التقييم: ${p.rating} ★ (${p.review_count})</div>
              ${p.email ? `<div dir="ltr" style="text-align:right;">${esc(p.email)}</div>` : ""}
            </div>
            <div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:auto;">
              ${can("verify") ? `<button type="button" class="btn btn-accent btn-sm" data-adm-verify="${esc(p.id)}">${p.verified ? "إلغاء التوثيق" : "توثيق المصور"}</button>` : ""}
              ${p.email ? `<button type="button" class="btn btn-outline btn-sm" data-copy-email="${esc(p.email)}">نسخ الإيميل</button>` : ""}
              <button type="button" class="btn btn-outline btn-sm" data-open-profile="${esc(p.id)}">دخول البروفايل</button>
              ${!p.archived && can("delete") ? `<button type="button" class="btn btn-danger btn-sm" data-adm-del-p="${esc(p.id)}" data-adm-name="${esc(p.name)}">حذف</button>` : ""}
              ${p.archived && can("delete_account") ? `<button type="button" class="btn btn-accent btn-sm" data-adm-restore-p="${esc(p.id)}">استرجاع</button>
              <button type="button" class="btn btn-danger btn-sm" data-adm-perm-p="${esc(p.id)}" data-adm-name="${esc(p.name)}">حذف نهائي</button>` : ""}
            </div>
          </article>
        `).join("") || `<div class="empty-state"><p>لا توجد نتائج مطابقة للفلاتر المتقدمة</p></div>`}
      </div>
    `;

    const bookingsPane = `
      <div class="bookings-list">
        ${d.bookings.map((b) => {
          const st = STATUS_MAP[b.status] || STATUS_MAP.pending;
          return `
            <article class="booking-card">
              <div style="display:flex; justify-content:space-between; align-items:center;">
                <span class="status-pill ${st.cls}">${st.label}</span>
                <span class="ltr-num" style="font-size:0.78rem; color:var(--text-muted);">${esc(b.booking_date)}</span>
              </div>
              <strong>${esc(b.client_name)} ← ${esc(b.photographer_name)}</strong> ${(b.client_account_deleted || b.photographer_account_deleted) ? `<span style="color:#e5484d; font-size:0.78rem; font-weight:700;">${tr(Math.max(b.client_account_deleted || 0, b.photographer_account_deleted || 0) === 2 ? "حساب محذوف نهائي" : "حساب محذوف مؤقت")}</span>` : ""}
              <div style="font-size:0.85rem; color:var(--text-secondary);">${esc(b.package_name)} · ${fmtPriceHtml(b.price_egp)}</div>
              <div style="display:flex; gap:6px; flex-wrap:wrap;">
                ${can("bookings") && b.status !== "confirmed" ? `<button type="button" class="btn btn-accent btn-sm" data-adm-bk="${b.id}" data-adm-st="confirmed">تأكيد</button>` : ""}
                ${can("bookings") && b.status !== "completed" ? `<button type="button" class="btn btn-outline btn-sm" data-adm-bk="${b.id}" data-adm-st="completed">إكمال</button>` : ""}
                ${can("bookings") && b.status !== "cancelled" ? `<button type="button" class="btn btn-danger btn-sm" data-adm-bk="${b.id}" data-adm-st="cancelled">إلغاء</button>` : ""}
              </div>
            </article>
          `;
        }).join("")}
      </div>
    `;

    const reviewsPane = `
      <div class="review-list">
        ${d.reviews.map((r) => `
          <article class="review-item" style="display:flex; justify-content:space-between; align-items:start; gap:12px;">
            <div>
              <strong>${esc(r.author)}</strong> على <span>${esc(r.photographer_name)}</span> · <span class="ltr-num">${r.rating} ★</span>
              <p style="margin:4px 0 0; font-size:0.88rem; color:var(--text-secondary);">${esc(r.comment)}</p>
            </div>
            <button type="button" class="btn btn-danger btn-sm" data-adm-del-r="${r.id}">حذف</button>
          </article>
        `).join("")}
      </div>
    `;



    const ACCOUNT_ROLE_LABELS = { client: "عميل / زائر", photographer: "مصور", admin: "مدير المنصة" };
    const allAccounts = state.accountsData?.accounts || [];
    const aq = state.accountQuery.trim().toLowerCase();
    // Accounts drawer: الكل / حسابات المصورين / حسابات الزوار
    // (visitors = client accounts; management accounts show under الكل).
    const accountCounts = {
      all: allAccounts.length,
      photographers: allAccounts.filter((a) => a.account_role === "photographer").length,
      visitors: allAccounts.filter((a) => a.account_role === "client").length,
    };
    const accountSectionRole = { photographers: "photographer", visitors: "client" }[state.accountSection];
    const sectionAccounts = accountSectionRole ? allAccounts.filter((a) => a.account_role === accountSectionRole) : allAccounts;
    const shownAccounts = aq ? sectionAccounts.filter((a) => a.name.toLowerCase().includes(aq) || (a.email || "").toLowerCase().includes(aq)) : sectionAccounts;
    const accountSectionChip = (id, label) => `<button type="button" class="chip ${state.accountSection === id ? "active" : ""}" data-account-section="${id}" aria-pressed="${state.accountSection === id}">${label} (<span class="ltr-num">${accountCounts[id]}</span>)</button>`;
    const presenceHtml = (a) => {
      if (a.online) return `<span class="status-pill" style="background:#1e9e57;color:#fff;">🟢 أونلاين</span>`;
      if (!a.last_seen_at) return `<span class="status-pill">⚪ أوف — لسه ما فتحش</span>`;
      const seen = new Date(a.last_seen_at);
      const mins = Math.max(1, Math.round((Date.now() - seen.getTime()) / 60000));
      const ago = mins < 60 ? `من ${mins} دقيقة` : mins < 1440 ? `من ${Math.round(mins / 60)} ساعة` : `من ${Math.round(mins / 1440)} يوم`;
      const when = seen.toLocaleString("ar-EG", { timeZone: "Africa/Cairo", day: "numeric", month: "long", hour: "numeric", minute: "2-digit" });
      return `<span class="status-pill">⚪ أوف ${ago} · آخر نشاط ${esc(when)}</span>`;
    };
    const accountsPane = `
      <div class="panel-card" style="margin-bottom:12px;">
        <h3 style="margin:0 0 6px;">🔔 نبّهني بمصور جديد</h3>
        <p style="font-size:0.88rem; color:var(--text-secondary); margin:0 0 10px;">التنبيه بيتحفظ هنا على إجمالي الحسابات، على الدولة والمدينة والمنطقة والتخصص المختارين دلوقتي، وهنعرفك أول ما ينضم مصور جديد مطابق.</p>
        <div style="display:flex; flex-wrap:wrap; gap:6px;">
          <button type="button" class="btn btn-accent btn-sm" id="save-alert-btn">نبّهني بمصور جديد هنا</button>
          <button type="button" class="btn btn-outline btn-sm" id="accounts-alerts-btn">تنبيهاتي</button>
        </div>
      </div>
      <div class="category-strip" style="margin-bottom:10px;" role="group" aria-label="أقسام الحسابات">
        ${accountSectionChip("all", "الكل")}
        ${accountSectionChip("photographers", "حسابات المصورين")}
        ${accountSectionChip("visitors", "حسابات الزوار")}
      </div>
      <div style="margin-bottom:12px;">
        <input type="search" id="accounts-search" class="input" placeholder="ابحث بالاسم أو الإيميل" value="${esc(state.accountQuery)}" style="width:100%;">
      </div>
      <div class="bookings-list">
        ${shownAccounts.map((a) => `
          <article class="booking-card">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
              <strong>${esc(a.name)}</strong> ${coopBadge(a.cooperative, a.cooperative_label, a.cooperative_color)}
              <span style="display:flex;gap:6px;align-items:center;">
                ${a.archived ? `<span class="status-pill" style="background:#c0392b;color:#fff;">محذوف</span>` : ""}
                ${a.email_verified ? `<span class="status-pill" style="background:#1e9e57;color:#fff;">✅ إيميل مؤكد</span>` : `<span class="status-pill">✉️ إيميل غير مؤكد</span>`}
                ${presenceHtml(a)}
                <span class="status-pill status-pending">${esc(ACCOUNT_ROLE_LABELS[a.account_role] || a.account_role)}${a.admin_role ? " · " + esc(ADMIN_ROLE_LABELS[a.admin_role] || a.admin_role) : ""}</span>
              </span>
            </div>
            <div style="font-size:0.86rem; color:var(--text-secondary);">
              ${a.email ? `<div dir="ltr" style="text-align:right;">${esc(a.email)}</div>` : ""}
              ${a.phone ? `<div>الموبايل: <span class="ltr-num">${esc(a.phone)}</span></div>` : ""}
              ${a.national_id_masked ? `<div>الرقم القومي: <span class="ltr-num">${esc(a.national_id_masked)}</span></div>` : ""}
              <div>تاريخ التسجيل: <span class="ltr-num">${esc(a.created_at || "")}</span></div>
            </div>
            ${can("support") && !a.archived ? `<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:auto;"><button type="button" class="btn btn-accent btn-sm" data-adm-welcome-a="${a.id}" data-adm-name="${esc(a.name)}">رسالة ترحيب</button></div>` : ""}
            ${can("delete_account") && a.admin_role !== "owner" && a.id !== state.user?.id ? `<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:auto;">
              ${a.archived
                ? `<button type="button" class="btn btn-accent btn-sm" data-adm-restore-a="${a.id}">استرجاع</button>
                   <button type="button" class="btn btn-danger btn-sm" data-adm-perm-a="${a.id}" data-adm-name="${esc(a.name)}">حذف نهائي</button>`
                : `<button type="button" class="btn btn-danger btn-sm" data-adm-del-a="${a.id}" data-adm-name="${esc(a.name)}">حذف الحساب</button>`}
            </div>` : ""}
          </article>
        `).join("") || `<div class="empty-state"><p>لا توجد حسابات مطابقة</p></div>`}
      </div>
    `;
    // Registered clients have their own tab (separate from visitors
    // now): tapping the card shows each client's profile card.
    const registeredClients = allAccounts.filter((a) => a.account_role === "client" && !a.archived);
    const clientsPane = `
      <h3 style="margin:0 0 10px;">بروفايلات العملاء المسجلين (<span class="ltr-num">${registeredClients.length}</span>)</h3>
      <div class="bookings-list">
        ${registeredClients.map((a) => `
          <article class="booking-card">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
              <span class="ph-name-row">${avatarHtml(a.name, "")}<strong>${esc(a.name)}</strong> ${coopBadge(a.cooperative, a.cooperative_label, a.cooperative_color)}</span>
              <span style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;">
                ${a.email_verified ? `<span class="status-pill" style="background:#1e9e57;color:#fff;">✅ إيميل مؤكد</span>` : `<span class="status-pill">✉️ إيميل غير مؤكد</span>`}
                ${presenceHtml(a)}
              </span>
            </div>
            <div style="font-size:0.86rem; color:var(--text-secondary);">
              ${a.email ? `<div dir="ltr" style="text-align:right;">${esc(a.email)}</div>` : ""}
              ${a.phone ? `<div>الموبايل: <span class="ltr-num">${esc(a.phone)}</span></div>` : ""}
              <div>تاريخ التسجيل: <span class="ltr-num">${esc(a.created_at || "")}</span></div>
            </div>
            ${a.email ? `<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:auto;"><button type="button" class="btn btn-outline btn-sm" data-copy-email="${esc(a.email)}">نسخ الإيميل</button></div>` : ""}
          </article>
        `).join("") || `<div class="empty-state"><p>لا يوجد عملاء مسجلون بعد</p></div>`}
      </div>
    `;
    const v = state.visitorsData || d.visitors || { now: 0, today: {}, week: {}, month: {}, year: {} };
    const visitorCard = (label, period, key) => `
      <div class="dash-stat">
        <strong class="ltr-num" data-live-visitors-unique="${key}">${period?.unique_visitors ?? 0}</strong>
        <span>${label}</span>
        <div style="font-size:0.82rem; color:var(--text-secondary); margin-top:4px;"><span class="ltr-num" data-live-visitors-visits="${key}">${period?.visits ?? 0}</span> زيارة</div>
      </div>`;
    const visitorsPane = `
      <h3 style="margin:0 0 10px;">إحصائيات الزوار</h3>
      <div class="dash-stats">
        <div class="dash-stat active">
          <strong class="ltr-num" data-live-visitors-now>${v.now ?? 0}</strong>
          <span>الزوار الآن</span>
          <div style="font-size:0.82rem; color:var(--text-secondary); margin-top:4px;">نشطون الآن لحظيًا</div>
        </div>
        ${visitorCard("اليوم", v.today, "today")}
        ${visitorCard("الأسبوع (آخر 7 أيام)", v.week, "week")}
        ${visitorCard("الشهر (آخر 30 يوم)", v.month, "month")}
        ${visitorCard("السنة (آخر 365 يوم)", v.year, "year")}
      </div>
      <p style="font-size:0.84rem; color:var(--text-secondary);">«الزوار الآن» لحظي: بيزيد وينقص في ثواني مع دخول وخروج الزوار. الرقم الكبير هو الزوار الفريدون، وتحته عدد الزيارات. الأرقام من أول تفعيل الإحصائيات، وتتحسب بمعرف عشوائي على الجهاز من غير تخزين IP أو بيانات شخصية.</p>
    `;
    const supportConvs = state.adminSupportData?.conversations || [];
    const supportThread = state.adminSupportThread;
    const supportPane = can("support") ? `
      <h3 style="margin:0 0 10px;">شات الدعم ${state.adminSupportData?.unread_total ? `(<span class="ltr-num">${state.adminSupportData.unread_total}</span> غير مقروءة)` : ""}</h3>
      <p style="margin:0 0 10px; font-size:0.88rem; color:var(--text-secondary);">دوس على مربع أي مصور وهيفتح الشات اللي بينك وبينه على طول.</p>
      <div class="admin-support-layout">
        <div class="bookings-list">
          ${supportConvs.map((c) => `
            <button type="button" class="booking-card support-conv-item ${supportThread?.conversation?.id === c.id ? "active" : ""}" data-support-conv="${c.id}">
              <span style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
                <strong>${esc(c.display_name || "زائر")}</strong>
                ${c.unread_admin ? `<span class="support-unread-badge ltr-num">${c.unread_admin}</span>` : ""}
              </span>
              <span style="font-size:0.84rem; color:var(--text-secondary);">${c.is_guest ? "زائر" : esc(ACCOUNT_ROLE_LABELS[c.account_role] || c.account_role || "")} · ${c.status === "closed" ? "مغلقة" : "مفتوحة"}</span>
              ${(c.contact_phone || c.contact_email) ? `<span style="font-size:0.84rem; color:var(--text-secondary);" dir="ltr">${esc([c.contact_phone, c.contact_email].filter(Boolean).join(" · "))}</span>` : ""}
              <span style="font-size:0.88rem;">${esc(c.last_body || "")}</span>
            </button>`).join("") || `<div class="empty-state"><p>لا توجد محادثات دعم بعد</p></div>`}
        </div>
        <div>
          ${supportThread?.conversation ? `
            ${(supportThread.conversation.contact_phone || supportThread.conversation.contact_email) ? `<p style="margin:0 0 8px; font-size:0.88rem; color:var(--text-secondary);">بيانات التواصل: <span dir="ltr">${esc([supportThread.conversation.contact_phone, supportThread.conversation.contact_email].filter(Boolean).join(" · "))}</span></p>` : ""}
            <div class="support-messages" id="admin-support-messages">
              ${(supportThread.messages || []).map((m) => supportMsgHtml(m, "admin")).join("")}
            </div>
            <div class="support-compose">
              <textarea id="admin-support-input" rows="2" maxlength="1000" placeholder="اكتب الرد هنا..."></textarea>
              <button type="button" class="btn btn-primary" id="admin-support-send">إرسال الرد</button>
            </div>
            <button type="button" class="btn btn-outline btn-sm" id="admin-support-toggle" style="margin-top:8px;">${supportThread.conversation.status === "closed" ? "فتح المحادثة" : "إغلاق المحادثة"}</button>
          ` : `<div class="empty-state"><p>اختر محادثة للرد عليها</p></div>`}
        </div>
      </div>
    ` : "";
    const afd = state.adminFeaturedData;
    const featuredPane = can("featured") && afd ? `
      <h3 style="margin:0 0 10px;">⭐ المصور المميز (المدفوع)</h3>
      <div class="panel-card" style="margin-bottom:12px;">
        <p style="margin:0 0 8px;"><span class="status-pill ${afd.config.enabled ? "status-confirmed" : "status-pending"}">${afd.config.enabled ? "مفعّلة" : "غير مفعّلة — مش ظاهرة للزوار"}</span></p>
        <p style="font-size:0.88rem; color:var(--text-secondary);">التفعيل محتاج خطوتين مع بعض: ضبط <span dir="ltr">KADR_FEATURED_PHOTOGRAPHERS=1</span> على السيرفر، وتشغيل الإعداد هنا مع تسعير خطة واحدة على الأقل. طول ما أي خطوة ناقصة، مفيش شارة ولا ترتيب ولا طلبات.</p>
        <form id="featured-config-form">
          <label style="display:flex; align-items:center; gap:8px; margin-bottom:10px;">
            <input type="checkbox" id="featured-enabled" ${afd.config.setting_enabled ? "checked" : ""} />
            تشغيل إعداد المصور المميز
          </label>
          <div class="form-grid">
            ${(afd.config.plans || []).map((pl) => `
              <div class="form-field"><label>سعر ${pl.days} يوم (ج.م)</label>
                <input type="number" min="0" step="10" class="input ltr-num" data-featured-price="${pl.days}" value="${pl.price_egp}" />
              </div>`).join("")}
          </div>
          <button type="submit" class="btn btn-accent">حفظ إعدادات التمييز</button>
        </form>
      </div>
      <div class="bookings-list">
        ${(afd.orders || []).map((o) => `
          <article class="booking-card">
            <strong>${esc(o.photographer_name)}</strong>
            <div style="font-size:0.86rem; color:var(--text-secondary);">${o.days} يوم · ${fmtPriceHtml(o.price_egp)}${o.payment_note ? ` · ${esc(o.payment_note)}` : ""}</div>
            <span class="status-pill ${o.status === "approved" ? "status-confirmed" : "status-pending"}">${o.status === "approved" ? "معتمد" : o.status === "rejected" ? "مرفوض" : "قيد المراجعة — أكّد الدفع الأول"}</span>
            ${o.status === "pending" ? `<div style="display:flex; gap:6px; flex-wrap:wrap; margin-top:auto;">
              <button type="button" class="btn btn-accent btn-sm" data-featured-approve="${o.id}">اعتماد بعد تأكيد الدفع</button>
              <button type="button" class="btn btn-danger btn-sm" data-featured-reject="${o.id}">رفض</button>
            </div>` : ""}
          </article>`).join("") || `<div class="empty-state"><p>لا توجد طلبات تمييز بعد</p></div>`}
      </div>
      ${(afd.active || []).length ? `<h4>المميزون حاليًا</h4><div class="bookings-list">${afd.active.map((a) => `
        <article class="booking-card"><strong>${esc(a.name)}</strong> ${coopBadge(a.cooperative, a.cooperative_label, a.cooperative_color)}
          <div style="font-size:0.86rem;">حتى <span class="ltr-num">${esc(a.featured_until.slice(0, 10))}</span></div>
          <button type="button" class="btn btn-danger btn-sm" data-featured-revoke="${esc(a.id)}">إلغاء التمييز</button>
        </article>`).join("")}</div>` : ""}
    ` : "";
    const teamPane = can("team") ? `
      <div class="bookings-list">
        <article class="booking-card">
          <strong>إضافة عضو إدارة</strong>
          <p style="font-size:0.86rem; color:var(--text-secondary);">اكتب بريد العضو واختر دوره. لو لسه ما سجلش، الدعوة تتفعّل تلقائيًا أول ما يسجل بنفس البريد.</p>
          <div style="display:flex; flex-wrap:wrap; gap:6px;">
            <input type="email" id="team-email" placeholder="email@example.com" style="flex:1; min-width:200px;">
            <select id="team-role">
              <option value="admin">أدمن</option>
              <option value="moderator" selected>مشرف</option>
              <option value="editor">محرر</option>
            </select>
            <button type="button" class="btn btn-accent btn-sm" id="team-add-btn">إضافة</button>
          </div>
        </article>
        ${[...(state.teamData?.members || []), ...(state.teamData?.invites || [])].map((m) => `
          <article class="booking-card">
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <strong>${esc(m.name || m.email)}</strong>
              <span class="status-pill ${m.is_owner ? "status-confirmed" : "status-pending"}">${esc(ADMIN_ROLE_LABELS[m.admin_role] || m.admin_role)}${m.pending ? " · دعوة معلقة" : ""}</span>
            </div>
            <div style="font-size:0.86rem; color:var(--text-secondary);" dir="ltr">${esc(m.email)}</div>
            ${m.is_owner ? `<p style="font-size:0.84rem;">حساب المالك ثابت ولا يمكن تعديله أو حذفه.</p>` : `
            <div style="display:flex; flex-wrap:wrap; gap:6px; margin-top:auto;">
              <select data-team-role="${esc(m.email)}">
                ${["admin", "moderator", "editor"].map((r) => `<option value="${r}" ${m.admin_role === r ? "selected" : ""}>${ADMIN_ROLE_LABELS[r]}</option>`).join("")}
              </select>
              <button type="button" class="btn btn-outline btn-sm" data-team-save="${esc(m.email)}">حفظ الدور</button>
              <button type="button" class="btn btn-danger btn-sm" data-team-remove="${esc(m.email)}">إزالة</button>
            </div>`}
          </article>
        `).join("")}
      </div>
    ` : "";
    document.getElementById("app-main").innerHTML = `
      <section class="hero">
        <div style="display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px;">
          <div>
            <h1 class="hero-title">لوحة تحكم مدير المنصة</h1>
            <p class="hero-desc">تحكم كامل في المصورين، شارة التوثيق، الحجوزات، التقييمات، وهوية الموقع.</p>
          </div>
          ${can("settings") ? `<button type="button" class="btn btn-outline btn-sm" id="adm-open-settings">تغيير الاسم والألوان والعملة</button>` : ""}
        </div>
      </section>

      <div class="dash-stats">
        ${can("accounts")
          ? `<button type="button" class="dash-stat ${state.adminTab === "accounts" ? "active" : ""}" data-atab="accounts">${s.new_accounts ? `<span class="support-unread-badge dash-stat-badge ltr-num" title="حسابات جديدة">${s.new_accounts > 99 ? "99+" : s.new_accounts}</span>` : ""}<strong class="ltr-num">${s.users_count}</strong><span>إجمالي الحسابات</span><small class="dash-stat-alert-hint">🔔 نبّهني بمصور جديد</small></button>`
          : `<div class="dash-stat"><strong class="ltr-num">${s.users_count}</strong><span>إجمالي الحسابات</span><small class="dash-stat-alert-hint">🔔 نبّهني بمصور جديد</small></div>`}
        <button type="button" class="dash-stat ${state.adminTab === "photographers" ? "active" : ""}" data-atab="photographers"><strong class="ltr-num">${s.photographers_count}</strong><span>المصورون المسجلون</span></button>
        <button type="button" class="dash-stat ${state.adminTab === "clients" ? "active" : ""}" data-atab="clients"><strong class="ltr-num" data-live-registered-visitors>${v.registered?.total ?? 0}</strong><span>العملاء المسجلون</span><small class="dash-stat-sub"><span class="ltr-num" data-live-registered-today>${v.registered?.today ?? 0}</span> النهاردة</small></button>
        <button type="button" class="dash-stat ${state.adminTab === "bookings" ? "active" : ""}" data-atab="bookings"><strong class="ltr-num">${s.bookings_count}</strong><span>كل الحجوزات (${s.pending_bookings} جديد)</span></button>
        <button type="button" class="dash-stat ${state.adminTab === "reviews" ? "active" : ""}" data-atab="reviews"><strong class="ltr-num">${s.reviews_count}</strong><span>إجمالي التقييمات</span></button>
        <button type="button" class="dash-stat ${state.adminTab === "visitors" ? "active" : ""}" data-atab="visitors"><strong class="ltr-num" data-live-visitors-now>${(state.visitorsData || d.visitors)?.now ?? 0}</strong><span>الزوار الآن</span></button>
        ${can("support") ? `<button type="button" class="dash-stat ${state.adminTab === "support" ? "active" : ""}" data-atab="support"><strong class="ltr-num">${state.adminSupportData?.unread_total ?? s.support_unread ?? 0}</strong><span>شات الدعم</span></button>` : ""}
        ${can("team") ? `<button type="button" class="dash-stat ${state.adminTab === "team" ? "active" : ""}" data-atab="team"><strong class="ltr-num">${(state.teamData?.members || []).length + (state.teamData?.invites || []).length}</strong><span>فريق الإدارة</span></button>` : ""}
        ${can("featured") ? `<button type="button" class="dash-stat ${state.adminTab === "featured" ? "active" : ""}" data-atab="featured"><strong class="ltr-num">${s.featured_pending ?? 0}</strong><span>المصور المميز${s.featured_enabled ? "" : " (مقفولة)"}</span></button>` : ""}
      </div>

      ${state.adminTab === "photographers" ? photographersPane : state.adminTab === "bookings" ? bookingsPane : state.adminTab === "accounts" ? accountsPane : state.adminTab === "team" ? teamPane : state.adminTab === "clients" ? clientsPane : state.adminTab === "visitors" ? visitorsPane : state.adminTab === "support" ? supportPane : state.adminTab === "featured" ? featuredPane : reviewsPane}
    `;

    document.getElementById("adm-open-settings")?.addEventListener("click", () => document.getElementById("open-settings-btn").click());
    bindAdvancedFilters(renderAdmin);
    document.getElementById("save-alert-btn")?.addEventListener("click", saveCurrentAlert);
    document.getElementById("accounts-alerts-btn")?.addEventListener("click", openAlerts);
    document.getElementById("featured-config-form")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        const plans = [...document.querySelectorAll("[data-featured-price]")].map((el) => ({
          days: Number(el.dataset.featuredPrice), price_egp: Number(el.value) || 0
        }));
        const res = await api("/api/admin/featured/config", { method: "PUT", body: {
          enabled: document.getElementById("featured-enabled").checked, plans
        }});
        state.adminFeaturedData.config = res.config;
        toast(res.config.enabled ? "المصور المميز بقى مفعّل" : "اتحفظت الإعدادات ولسه غير مفعّلة للزوار");
        await loadAdmin(); renderAdmin();
      } catch (err) { toast(err.message); }
    });
    document.querySelectorAll("[data-featured-approve]").forEach((b) => b.addEventListener("click", async () => {
      if (!window.confirm(tr("أكّدت استلام الدفع؟ الاعتماد هيبدأ التمييز فورًا."))) return;
      try { await api(`/api/admin/featured/orders/${b.dataset.featuredApprove}/approve`, { method: "POST" });
        toast("تم اعتماد التمييز"); await loadAdmin(); await loadPhotographers(); renderAdmin();
      } catch (err) { toast(err.message); }
    }));
    document.querySelectorAll("[data-featured-reject]").forEach((b) => b.addEventListener("click", async () => {
      try { await api(`/api/admin/featured/orders/${b.dataset.featuredReject}/reject`, { method: "POST" });
        toast("تم رفض الطلب"); await loadAdmin(); renderAdmin();
      } catch (err) { toast(err.message); }
    }));
    document.querySelectorAll("[data-featured-revoke]").forEach((b) => b.addEventListener("click", async () => {
      try { await api(`/api/admin/featured/revoke/${encodeURIComponent(b.dataset.featuredRevoke)}`, { method: "POST" });
        toast("تم إلغاء التمييز"); await loadAdmin(); await loadPhotographers(); renderAdmin();
      } catch (err) { toast(err.message); }
    }));
    document.getElementById("team-add-btn")?.addEventListener("click", async () => {
      try {
        const email = document.getElementById("team-email").value.trim();
        const admin_role = document.getElementById("team-role").value;
        const res = await api("/api/admin/members", { method: "POST", body: { email, admin_role } });
        state.teamData = res;
        toast(res.pending ? "تم إرسال الدعوة، تتفعّل عند تسجيله بنفس البريد" : "تمت إضافة عضو الإدارة");
        renderAdmin();
      } catch (err) { toast(err.message); }
    });
    document.querySelectorAll("[data-team-save]").forEach((b) => b.addEventListener("click", async () => {
      try {
        const email = b.dataset.teamSave;
        const admin_role = document.querySelector(`[data-team-role="${CSS.escape(email)}"]`).value;
        state.teamData = await api(`/api/admin/members/${encodeURIComponent(email)}`, { method: "PUT", body: { email, admin_role } });
        toast("تم تحديث الدور"); renderAdmin();
      } catch (err) { toast(err.message); }
    }));
    document.querySelectorAll("[data-team-remove]").forEach((b) => b.addEventListener("click", async () => {
      try {
        state.teamData = await api(`/api/admin/members/${encodeURIComponent(b.dataset.teamRemove)}`, { method: "DELETE" });
        toast("تمت إزالة عضو الإدارة"); renderAdmin();
      } catch (err) { toast(err.message); }
    }));
    document.querySelectorAll("[data-atab]").forEach((b) => b.addEventListener("click", async () => {
      state.adminTab = b.dataset.atab;
      if (state.adminTab === "accounts") {
        // Opening the accounts list marks new accounts seen on the
        // server, so the red badge clears right away.
        try { state.accountsData = await api("/api/admin/accounts"); } catch {}
        if (state.adminData?.stats) state.adminData.stats.new_accounts = 0;
      }
      if (state.adminTab === "visitors") { try { state.visitorsData = (await api("/api/admin/visitors")).visitors; } catch {} }
      if (state.adminTab === "support") { try { state.adminSupportData = await api("/api/admin/support/conversations"); } catch {} }
      renderAdmin();
    }));

    document.querySelectorAll("[data-support-conv]").forEach((b) => b.addEventListener("click", async () => {
      try {
        state.adminSupportThread = await api(`/api/admin/support/conversations/${b.dataset.supportConv}`);
        state.adminSupportData = await api("/api/admin/support/conversations");
        renderAdmin();
        openAdminSupportModal();
      } catch (err) { toast(err.message); }
    }));
    document.getElementById("admin-support-send")?.addEventListener("click", async () => {
      const input = document.getElementById("admin-support-input");
      const body = input.value.trim();
      if (!body || !state.adminSupportThread?.conversation) return;
      try {
        state.adminSupportThread = await api(`/api/admin/support/conversations/${state.adminSupportThread.conversation.id}/reply`, { method: "POST", body: { body } });
        state.adminSupportData = await api("/api/admin/support/conversations");
        toast("تم إرسال الرد");
        renderAdmin();
        const box = document.getElementById("admin-support-messages");
        if (box) box.scrollTop = box.scrollHeight;
      } catch (err) { toast(err.message); }
    });
    document.getElementById("admin-support-toggle")?.addEventListener("click", async (e) => {
      const conv = state.adminSupportThread?.conversation;
      if (!conv || e.currentTarget.disabled) return;
      const nextStatus = conv.status === "closed" ? "open" : "closed";
      e.currentTarget.disabled = true;
      try {
        state.adminSupportThread = await api(`/api/admin/support/conversations/${conv.id}/status`, { method: "PUT", body: { status: nextStatus } });
        state.adminSupportData = await api("/api/admin/support/conversations");
        renderAdmin();
        toast(nextStatus === "closed" ? "اتقفلت المحادثة" : "اتفتحت المحادثة");
      } catch (err) { toast(err.message); e.currentTarget.disabled = false; }
    });
    document.querySelectorAll("[data-account-section]").forEach((b) => b.addEventListener("click", () => {
      state.accountSection = b.dataset.accountSection;
      renderAdmin();
    }));
    document.getElementById("accounts-search")?.addEventListener("input", (e) => {
      state.accountQuery = e.target.value;
      const pos = e.target.selectionStart;
      renderAdmin();
      const input = document.getElementById("accounts-search");
      if (input) { input.focus(); input.setSelectionRange(pos, pos); }
    });
    document.querySelectorAll("[data-adm-verify]").forEach((b) => b.addEventListener("click", async () => {
      await api(`/api/admin/photographers/${b.dataset.admVerify}/verify`, { method: "PUT" });
      await loadAdmin(); await loadPhotographers(); toast("تم تحديث حالة التوثيق"); renderAdmin();
    }));
    document.querySelectorAll("[data-adm-del-p]").forEach((b) => b.addEventListener("click", async () => {
      if (!window.confirm(tr(`حذف المصور «${b.dataset.admName}»؟ هيتشال من قائمة المصورين والموقع العام والبحث والحجز، ويفضل موجود في قائمة المستخدمين بعلامة حمراء «محذوف» وتقدر تسترجعه من هناك.`))) return;
      try {
        await api(`/api/admin/photographers/${b.dataset.admDelP}`, { method: "DELETE" });
        await loadAdmin(); await loadPhotographers(); toast("تم حذف المصور واتشال من قائمة المصورين، ولسه موجود في المستخدمين بعلامة محذوف"); renderAdmin();
      } catch (err) { toast(err.message); }
    }));
    document.querySelectorAll("[data-adm-del-a]").forEach((b) => b.addEventListener("click", async () => {
      if (!window.confirm(tr(`حذف حساب «${b.dataset.admName}»؟ هيتشال من قائمة المصورين والموقع العام والبحث والحجز ومش هيقدر يسجل دخول ولا يسجل تاني بنفس الإيميل أو الموبايل، ويفضل ظاهر هنا بعلامة حمراء «محذوف» وتقدر تسترجعه.`))) return;
      try {
        await api(`/api/admin/accounts/${b.dataset.admDelA}`, { method: "DELETE" });
        await loadAdmin(); await loadPhotographers(); toast("تم حذف الحساب، ولسه موجود في المستخدمين بعلامة محذوف"); renderAdmin();
      } catch (err) { toast(err.message); }
    }));
    document.querySelectorAll("[data-adm-welcome-a]").forEach((b) => b.addEventListener("click", () => {
      // Owner choice: email, support message, or both.
      state.welcomeTarget = { id: b.dataset.admWelcomeA, name: b.dataset.admName };
      document.getElementById("welcome-channel-text").textContent =
        `تبعت رسالة الترحيب لـ«${b.dataset.admName}» إزاي؟`;
      openModal("welcome-channel-modal");
    }));
    document.querySelectorAll("[data-adm-restore-a]").forEach((b) => b.addEventListener("click", async () => {
      try {
        await api(`/api/admin/archive/accounts/${b.dataset.admRestoreA}/restore`, { method: "POST" });
        await loadAdmin(); await loadPhotographers(); toast("تم استرجاع الحساب"); renderAdmin();
      } catch (err) { toast(err.message); }
    }));
    document.querySelectorAll("[data-adm-restore-p]").forEach((b) => b.addEventListener("click", async () => {
      try {
        await api(`/api/admin/archive/photographers/${b.dataset.admRestoreP}/restore`, { method: "POST" });
        await loadAdmin(); await loadPhotographers(); toast("تم استرجاع المصور"); renderAdmin();
      } catch (err) { toast(err.message); }
    }));
    document.querySelectorAll("[data-adm-perm-a]").forEach((b) => b.addEventListener("click", async () => {
      if (!window.confirm(tr(`حذف نهائي لحساب «${b.dataset.admName}»؟ ده حذف كامل لا يمكن التراجع عنه، والحجوزات التاريخية هتفضل محفوظة بشكل مجهول.`))) return;
      try {
        await api(`/api/admin/archive/accounts/${b.dataset.admPermA}`, { method: "DELETE" });
        await loadAdmin(); await loadPhotographers(); toast("تم حذف الحساب نهائيًا"); renderAdmin();
      } catch (err) { toast(err.message); }
    }));
    document.querySelectorAll("[data-adm-perm-p]").forEach((b) => b.addEventListener("click", async () => {
      if (!window.confirm(tr(`حذف نهائي لبروفايل المصور «${b.dataset.admName}»؟ ده حذف كامل لا يمكن التراجع عنه، والحجوزات التاريخية هتفضل محفوظة بشكل مجهول.`))) return;
      try {
        await api(`/api/admin/archive/photographers/${b.dataset.admPermP}`, { method: "DELETE" });
        await loadAdmin(); await loadPhotographers(); toast("تم حذف بروفايل المصور نهائيًا"); renderAdmin();
      } catch (err) { toast(err.message); }
    }));
    document.querySelectorAll("[data-adm-del-r]").forEach((b) => b.addEventListener("click", async () => {
      await api(`/api/admin/reviews/${b.dataset.admDelR}`, { method: "DELETE" });
      await loadAdmin(); await loadPhotographers(); toast("تم حذف التقييم"); renderAdmin();
    }));
    document.querySelectorAll("[data-adm-bk]").forEach((b) => b.addEventListener("click", async () => {
      await api(`/api/admin/bookings/${b.dataset.admBk}/status`, { method: "PUT", body: { status: b.dataset.admSt } });
      await loadAdmin(); toast("تم تحديث حالة الحجز"); renderAdmin();
    }));
    bindCardActions();
  }

  async function openProfile(id) {
    try {
      const res = await api(`/api/photographers/${id}`);
      pingProfileVisit(id);
      state.selectedId = id;
      state.selectedProfile = res.photographer;
      state.profileTab = "portfolio";
      window.scrollTo({ top: 0, behavior: "smooth" });
      render();
    } catch (err) { toast(err.message); }
  }

  function bindCardActions() {
    document.querySelectorAll("[data-open-profile]").forEach((el) => el.addEventListener("click", () => openProfile(el.dataset.openProfile)));
    document.querySelectorAll("[data-toggle-fav]").forEach((btn) => btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const id = btn.dataset.toggleFav;
      if (state.favorites.has(id)) { state.favorites.delete(id); toast("تمت الإزالة من المفضلة"); }
      else { state.favorites.add(id); toast("تم الحفظ في المفضلة"); }
      localStorage.setItem(LS_FAVS, JSON.stringify([...state.favorites]));
      render();
    }));
    document.querySelectorAll("[data-share-profile]").forEach((btn) => btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      const url = `${location.origin}/photographer/${encodeURIComponent(btn.dataset.shareProfile)}`;
      const title = currentLang() === "en" ? `${btn.dataset.shareName} on Kadr` : `${btn.dataset.shareName} على كادر`;
      const text = currentLang() === "en"
        ? `Check out ${btn.dataset.shareName}'s profile on Kadr — work, packages and reviews, book with no fees:`
        : `شوف بروفايل ${btn.dataset.shareName} على كادر — شغله وباقاته وتقييماته، واحجز من غير رسوم:`;
      try {
        if (navigator.share) { await navigator.share({ title, text, url }); return; }
        throw new Error("no-web-share");
      } catch (err) {
        if (err && err.name === "AbortError") return;
        try { await navigator.clipboard.writeText(url); toast("تم نسخ رابط البروفايل"); }
        catch { toast(url); }
      }
    }));
    document.querySelectorAll("[data-qr-profile]").forEach((btn) => btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const qrUrl = `/api/photographers/${encodeURIComponent(btn.dataset.qrProfile)}/qr.svg`;
      document.getElementById("qr-profile-name").textContent = btn.dataset.qrName || "";
      const img = document.getElementById("qr-profile-img");
      img.src = qrUrl;
      img.alt = currentLang() === "en" ? `QR code for ${btn.dataset.qrName}` : `باركود بروفايل ${btn.dataset.qrName}`;
      const dl = document.getElementById("qr-download-btn");
      dl.href = qrUrl;
      dl.setAttribute("download", `kadr-qr-${btn.dataset.qrProfile}.svg`);
      openModal("qr-modal");
    }));
    document.querySelectorAll("[data-chat-profile]").forEach((btn) => btn.addEventListener("click", (e) => {
      e.stopPropagation();
      startChatWith(btn.dataset.chatProfile);
    }));
    document.querySelectorAll("[data-copy-phone]").forEach((btn) => btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const phone = btn.dataset.copyPhone;
      navigator.clipboard?.writeText(phone).then(() => toast(`تم نسخ الرقم: ${phone}`)).catch(() => toast(phone));
    }));
    document.querySelectorAll("[data-copy-email]").forEach((btn) => btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const email = btn.dataset.copyEmail;
      navigator.clipboard?.writeText(email).then(() => toast(`تم نسخ الإيميل: ${email}`)).catch(() => toast(email));
    }));
  }

  function openModal(id) { document.getElementById(id).hidden = false; document.body.style.overflow = "hidden"; }
  function maybePromptEmailVerification(force = false) {
    if (!state.user || state.user.email_verified !== false) return;
    if (!force && sessionStorage.getItem("kadr_email_verify_prompted")) return;
    try { sessionStorage.setItem("kadr_email_verify_prompted", "1"); } catch {}
    const text = document.getElementById("email-verify-text");
    if (text) text.textContent = `بعتنا كود تأكيد من 6 أرقام على إيميلك ${state.user.email || ""}. اكتبه هنا عشان حسابك يتأكد، الكود صالح 15 دقيقة. لو ما وصلكش شوف السبام أو اطلب كود جديد.`;
    const input = document.getElementById("email-verify-code");
    if (input) input.value = "";
    openModal("email-verify-modal");
  }
  function closeModal(id) { document.getElementById(id).hidden = true; document.body.style.overflow = ""; }
  // Entry popup for guests only: whoever enters the site sees the
  // login / new-account page, but it is never mandatory — the ✕ at
  // the top closes it and browsing
  // continues as a guest. Anyone already signed in never sees it,
  // and it shows once per browser session so closing it is respected
  // while moving around the site.
  function maybeShowGuestAuthPopup() {
    if (state.user || state.token) return;
    try {
      if (sessionStorage.getItem("kadr_auth_popup_seen")) return;
      sessionStorage.setItem("kadr_auth_popup_seen", "1");
    } catch {}
    // Arriving through a friend's invite link: open on the new-account
    // tab, where the invite code is already filled in.
    if (new URLSearchParams(location.search).get("ref")) {
      document.getElementById("auth-tab-register")?.click();
    }
    openModal("auth-modal");
  }

  function openBookingModal(p, pkg) {
    state.bookingTarget = { p, pkg };
    document.getElementById("booking-summary-box").innerHTML = `
      <div><span class="price-label">المصور</span><strong>${esc(p.name)}</strong></div>
      <div><span class="price-label">الباقة</span><strong>${pkg ? esc(pkg.name) : "طلب حجز مخصص"}</strong></div>
      <div><span class="price-label">السعر</span><strong>${pkg ? fmtPriceHtml(pkg.price_egp) : "السعر يُتفق عليه مع المصور"}</strong></div>
    `;
    document.getElementById("bk-client").value = state.user?.name || "";
    document.getElementById("bk-phone").value = state.user?.phone || "";
    const d = new Date(); d.setDate(d.getDate() + 5);
    const dEl = document.getElementById("bk-date");
    dEl.value = d.toISOString().slice(0, 10);
    checkBusyDate(dEl.value);
    openModal("booking-modal");
  }

  function checkBusyDate(dt) {
    const busy = (state.bookingTarget?.p?.availability || []).some((a) => a.date === dt && a.status !== "available");
    document.getElementById("bk-date-warning").hidden = !busy;
  }

  function closeLightbox() {
    const vid = document.getElementById("lightbox-video");
    if (vid) { vid.pause(); vid.removeAttribute("src"); vid.load(); }
    document.getElementById("lightbox").hidden = true;
  }

  function openLightbox() {
    const it = state.lightboxItems[state.lightboxIndex];
    if (!it) return;
    const img = document.getElementById("lightbox-img");
    const vid = document.getElementById("lightbox-video");
    if (isVideoItem(it)) {
      img.hidden = true; img.removeAttribute("src");
      vid.hidden = false; vid.src = it.src;
    } else {
      vid.pause(); vid.hidden = true; vid.removeAttribute("src"); vid.load();
      img.hidden = false; img.src = it.src;
    }
    document.getElementById("lightbox-caption").textContent = it.title;
    document.getElementById("lightbox-counter").textContent = `${state.lightboxIndex + 1} / ${state.lightboxItems.length}`;
    document.getElementById("lightbox").hidden = false;
  }

  function render() {
    if (state.authReady) persistView();
    syncChrome();
    if (state.selectedId && state.selectedProfile) { renderProfile(state.selectedProfile); return; }
    if (state.view === "bookings") renderBookings();
    else if (state.view === "dashboard" && isStaff()) { state.view = "admin"; renderAdmin(); }
    else if (state.view === "dashboard") renderDashboard();
    else if (state.view === "admin") renderAdmin();
    else renderDirectory();
  }

  function initEvents() {
    document.getElementById("reg-spec").outerHTML = specialtyPicker("reg-spec");
    const regCountry = document.getElementById("reg-country");
    const regCity = document.getElementById("reg-city");
    const fillRegCities = () => {
      regCity.innerHTML = countryByCode(regCountry.value).cities.map((c) => `<option value="${esc(c)}">${esc(c)}</option>`).join("") + `<option value="__other__">مدينة أخرى…</option>`;
      document.getElementById("reg-city-other").hidden = true;
      fillAreaSelect("reg-area", "reg-area-other", regCountry.value, regCity.value);
      document.getElementById("reg-phone").placeholder = `+${countryByCode(regCountry.value).dial_code} …`;
    };
    refreshRegCountries = () => {
      const current = regCountry.value || "EG";
      regCountry.innerHTML = countries().map((c) => `<option value="${esc(c.code)}" ${c.code === current ? "selected" : ""}>${esc(c.name)} (+${esc(c.dial_code)})</option>`).join("");
      fillRegCities();
    };
    refreshRegCountries();
    document.getElementById("reg-detect-location-btn")?.addEventListener("click", () => detectProfileLocation("reg"));
    regCountry.addEventListener("change", fillRegCities);
    regCity.addEventListener("change", () => {
      document.getElementById("reg-city-other").hidden = regCity.value !== "__other__";
      fillAreaSelect("reg-area", "reg-area-other", regCountry.value, regCity.value);
    });
    document.getElementById("reg-area").addEventListener("change", (e) => {
      document.getElementById("reg-area-other").hidden = e.target.value !== "__other__";
    });

    const syncRegisterRole = () => {
      const role = document.querySelector('input[name="reg-role"]:checked')?.value || "client";
      document.getElementById("reg-photographer-fields").hidden = role !== "photographer";
      document.getElementById("reg-national-id").required = role === "photographer";
      document.getElementById("reg-submit-btn").textContent = role === "photographer" ? "إنشاء حساب مصور" : "إنشاء حساب عميل";
    };
    document.querySelectorAll('input[name="reg-role"]').forEach((input) => input.addEventListener("change", syncRegisterRole));
    syncRegisterRole();
    document.getElementById("auth-tab-login").addEventListener("click", () => {
      document.getElementById("auth-tab-login").classList.add("active");
      document.getElementById("auth-tab-register").classList.remove("active");
      document.getElementById("login-pane").hidden = false;
      document.getElementById("register-form").hidden = true;
    });
    document.getElementById("auth-tab-register").addEventListener("click", () => {
      document.getElementById("auth-tab-register").classList.add("active");
      document.getElementById("auth-tab-login").classList.remove("active");
      document.getElementById("login-pane").hidden = true;
      document.getElementById("register-form").hidden = false;
    });

    document.getElementById("email-verify-form")?.addEventListener("submit", async (e) => {
      e.preventDefault();
      const code = document.getElementById("email-verify-code").value.trim();
      try {
        await api("/api/auth/email-verification/verify", { method: "POST", body: { code } });
        if (state.user) { state.user.email_verified = true; saveSessionUser(state.user); }
        closeModal("email-verify-modal");
        toast("تم تأكيد إيميلك ✅");
        render();
      } catch (err) { toast(err.message); }
    });
    document.getElementById("email-verify-resend-btn")?.addEventListener("click", async () => {
      try {
        await api("/api/auth/email-verification/resend", { method: "POST" });
        toast("اتبعت كود جديد على إيميلك");
      } catch (err) { toast(err.message); }
    });

    async function doLogin(email, password) {
      const res = await api("/api/auth/login", { method: "POST", body: { email, password } });
      state.token = res.token;
      localStorage.setItem(LS_TOKEN, res.token);
      saveSessionUser(res.user);
      closeModal("auth-modal");
      await loadBookings();
      if (isStaff()) {
        await loadAdmin();
        state.view = "admin";
      } else if (state.user.photographer_id) {
        await loadDashboard();
        state.view = "dashboard";
      }
      toast(`أهلاً بك يا ${state.user.name}!`);
      render();
      maybePromptEmailVerification();
    }

    document.getElementById("demo-admin-btn").addEventListener("click", () => doLogin("admin@kadr.demo", "admin123").catch((e) => toast(e.message)));
    document.getElementById("demo-photographer-btn").addEventListener("click", () => doLogin("youssef@kadr.demo", "123456").catch((e) => toast(e.message)));
    document.getElementById("demo-client-btn").addEventListener("click", () => doLogin("client@kadr.demo", "123456").catch((e) => toast(e.message)));
    document.getElementById("login-form").addEventListener("submit", (e) => {
      e.preventDefault();
      doLogin(document.getElementById("login-email").value.trim(), document.getElementById("login-password").value).catch((err) => toast(err.message));
    });

    document.getElementById("register-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      if (document.querySelector('input[name="reg-role"]:checked')?.value === "photographer" && !selectedSpecialties("reg-spec").length) { toast("اختر تخصصًا واحدًا على الأقل"); return; }
      try {
        const res = await api("/api/auth/register", {
          method: "POST",
          body: {
            role: document.querySelector('input[name="reg-role"]:checked')?.value || "client",
            name: document.getElementById("reg-name").value.trim(),
            email: document.getElementById("reg-email").value.trim(),
            password: document.getElementById("reg-password").value,
            phone: document.getElementById("reg-phone").value.trim(),
            national_id: (document.querySelector('input[name="reg-role"]:checked')?.value === "photographer") ? document.getElementById("reg-national-id").value.trim() : "",
            specialties: selectedSpecialties("reg-spec"), specialty: selectedSpecialties("reg-spec")[0],
            country: document.getElementById("reg-country").value,
            city: document.getElementById("reg-city").value === "__other__"
              ? document.getElementById("reg-city-other").value.trim()
              : document.getElementById("reg-city").value,
            area: areaValue("reg-area", "reg-area-other"),
            basic_price_egp: Number(document.getElementById("reg-basic-price").value) || 2000,
            bio: document.getElementById("reg-bio").value.trim(),
            referral_code: document.getElementById("reg-referral-code")?.value.trim() || ""
          }
        });
        state.token = res.token;
        localStorage.setItem(LS_TOKEN, res.token);
        saveSessionUser(res.user);
        closeModal("auth-modal");
        await loadPhotographers();
        await loadBookings();
        if (state.user.photographer_id && !isStaff()) { await loadDashboard(); state.view = "dashboard"; }
        else if (isStaff()) { await loadAdmin(); state.view = "admin"; }
        else { state.view = "bookings"; }
        toast("تم إنشاء حسابك بنجاح!");
        render();
        maybePromptEmailVerification(true);
      } catch (err) { toast(err.message); }
    });

    async function handleAuthClick() {
      if (state.user) {
        try { await api("/api/auth/logout", { method: "POST" }); } catch {}
        clearSession(); state.dashData = null; state.bookings = [];
        state.view = "explore";
        toast("تم تسجيل الخروج");
        render();
      } else {
        openModal("auth-modal");
      }
    }
    document.getElementById("header-auth-btn").addEventListener("click", () => { if (state.user) setDrawer(true); else handleAuthClick(); });
    document.getElementById("header-account-btn")?.addEventListener("click", () => setDrawer(true));
    document.getElementById("mob-auth-btn").addEventListener("click", handleAuthClick);

    const currencyBtn = document.getElementById("header-currency-btn");
    const currencyListEl = document.getElementById("header-currency-list");
    currencyBtn.addEventListener("click", () => {
      const open = currencyListEl.hidden;
      currencyListEl.hidden = !open;
      currencyBtn.setAttribute("aria-expanded", String(open));
    });
    currencyListEl.addEventListener("click", async (e) => {
      const code = e.target.closest("[data-currency]")?.dataset.currency;
      if (!code) return;
      currencyListEl.hidden = true;
      currencyBtn.setAttribute("aria-expanded", "false");
      try {
        if (can("settings")) {
          state.settings = await api("/api/settings", { method: "PUT", body: { currency: code } });
        } else {
          // Personal preference only: never changes the platform for others.
          state.settings.currency = code;
          localStorage.setItem(LS_CURRENCY, code);
        }
        toast("تم تحديث العملة");
        render();
      } catch (err) { toast(err.message); }
    });
    document.getElementById("open-settings-btn").addEventListener("click", () => {
      if (!can("settings")) { toast("تخصيص هوية المنصة متاح للمالك والأدمن فقط"); return; }
      document.getElementById("set-brand-name").value = state.settings.brand_name || "كادر";
      document.getElementById("set-brand-sub").value = state.settings.brand_subtitle || "منصة المصورين";
      document.getElementById("set-currency").value = state.settings.currency || "EGP";
      document.getElementById("set-support-whatsapp").value = state.settings.support_whatsapp || "";
      state.draftTheme = state.settings.theme || "bronze";
      document.querySelectorAll(".swatch-btn").forEach((s) => s.classList.toggle("active", s.dataset.themeId === state.draftTheme));
      openModal("settings-modal");
    });
    document.querySelectorAll(".swatch-btn").forEach((s) => s.addEventListener("click", () => {
      state.draftTheme = s.dataset.themeId;
      document.querySelectorAll(".swatch-btn").forEach((x) => x.classList.toggle("active", x.dataset.themeId === state.draftTheme));
    }));
    document.getElementById("settings-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        state.settings = await api("/api/settings", {
          method: "PUT",
          body: {
            brand_name: document.getElementById("set-brand-name").value.trim(),
            brand_subtitle: document.getElementById("set-brand-sub").value.trim(),
            currency: document.getElementById("set-currency").value,
            theme: state.draftTheme,
            support_whatsapp: document.getElementById("set-support-whatsapp").value.trim()
          }
        });
        closeModal("settings-modal");
        toast("تم حفظ الهوية والألوان والعملة!");
        render();
      } catch (err) { toast(err.message); }
    });

    document.getElementById("bk-date").addEventListener("change", (e) => checkBusyDate(e.target.value));
    document.getElementById("booking-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!state.bookingTarget) return;
      const { p, pkg } = state.bookingTarget;
      try {
        await api("/api/bookings", {
          method: "POST",
          body: {
            photographer_id: p.id,
            package_id: pkg ? pkg.id : null,
            package_name: pkg ? pkg.name : "طلب حجز مخصص",
            price_egp: pkg ? pkg.price_egp : 0,
            client_name: document.getElementById("bk-client").value.trim(),
            client_phone: document.getElementById("bk-phone").value.trim(),
            booking_date: document.getElementById("bk-date").value,
            location: document.getElementById("bk-location").value.trim(),
            notes: document.getElementById("bk-notes").value.trim()
          }
        });
        closeModal("booking-modal");
        await loadBookings();
        toast("تم إرسال طلب الحجز!");
        syncChrome();
      } catch (err) { toast(err.message); }
    });

    document.querySelectorAll("[data-welcome-channel]").forEach((b) => b.addEventListener("click", async () => {
      const target = state.welcomeTarget;
      if (!target) return;
      const channel = b.dataset.welcomeChannel;
      closeModal("welcome-channel-modal");
      try {
        const res = await api(`/api/admin/support/welcome/${target.id}`, { method: "POST", body: { channel } });
        if (channel === "support") toast("اتبعتت رسالة الترحيب في الدعم الفني");
        else if (channel === "email") toast(res.email_configured ? "اتبعتت رسالة الترحيب على الإيميل" : "الإيميل لسه محتاج إعداد على السيرفر، فما اتبعتش");
        else toast(res.email_configured ? "اتبعتت رسالة الترحيب في الدعم والإيميل" : "اتبعتت رسالة الترحيب في الدعم الفني، والإيميل لسه محتاج إعداد على السيرفر");
      } catch (err) { toast(err.message); }
    }));
    document.querySelectorAll("[data-close-modal]").forEach((b) => b.addEventListener("click", () => closeModal(b.dataset.closeModal)));
    document.querySelectorAll(".modal-backdrop").forEach((bg) => bg.addEventListener("click", (e) => { if (e.target === bg) closeModal(bg.id); }));
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !document.getElementById("auth-modal").hidden) closeModal("auth-modal");
    });

    document.getElementById("brand-home-btn").addEventListener("click", () => { state.view = "explore"; state.selectedId = null; render(); });
    const drawer = document.getElementById("side-drawer");
    const drawerBackdrop = document.getElementById("drawer-backdrop");
    const setDrawer = (open) => {
      drawer.hidden = !open; drawerBackdrop.hidden = !open;
      document.getElementById("hamburger-btn").setAttribute("aria-expanded", String(open));
      if (!open) { const l = document.getElementById("header-currency-list"); if (l) l.hidden = true; document.getElementById("header-currency-btn")?.setAttribute("aria-expanded", "false"); }
    };
    document.getElementById("hamburger-btn").addEventListener("click", () => setDrawer(drawer.hidden));
    document.getElementById("drawer-close-btn").addEventListener("click", () => setDrawer(false));
    drawerBackdrop.addEventListener("click", () => setDrawer(false));
    document.getElementById("drawer-home-btn").addEventListener("click", () => {
      setDrawer(false); state.view = "explore"; state.selectedId = null; render(); openModal("about-modal");
    });
    document.getElementById("drawer-download-btn").addEventListener("click", () => setDrawer(false));
    document.getElementById("drawer-support-btn")?.addEventListener("click", () => { setDrawer(false); openSupport(); });
    document.getElementById("drawer-chat-btn")?.addEventListener("click", () => { setDrawer(false); openChatList(); });
    document.getElementById("drawer-alerts-btn")?.addEventListener("click", () => { setDrawer(false); openAlerts(); });
    document.getElementById("drawer-invite-btn")?.addEventListener("click", () => {
      setDrawer(false);
      const u = state.user || {};
      const code = u.referral_code || "";
      const link = `${location.origin}${location.pathname}?ref=${encodeURIComponent(code)}`;
      const en = currentLang() === "en";
      const count = u.referral_count || 0;
      const goal = u.referral_next_goal || u.referral_goal || 5;
      const label = u.cooperative_label || (u.role === "photographer" ? "مصور متعاون" : "زائر متعاون");
      const badgeRow = document.getElementById("invite-badge-row");
      if (badgeRow) {
        badgeRow.innerHTML = u.cooperative
          ? coopBadge(true, en ? tr(label) : label, u.cooperative_color)
          : `<span>${en ? `No badge yet — it starts at ${goal} invites` : `لسه مفيش علامة — بتبدأ من ${goal} دعوات`}</span>`;
      }
      const codeText = document.getElementById("invite-code-text");
      if (codeText) codeText.textContent = code;
      const progressLabel = document.getElementById("invite-progress-label");
      if (progressLabel) progressLabel.textContent = en ? "Your invites" : "دعواتك";
      const progressCount = document.getElementById("invite-progress-count");
      if (progressCount) progressCount.textContent = `${count} / ${goal}`;
      const fill = document.getElementById("invite-progress-fill");
      if (fill) fill.style.width = `${Math.min(100, goal ? (count / goal) * 100 : 100)}%`;
      const note = document.getElementById("invite-progress-note");
      if (note) {
        note.textContent = u.referral_next_goal
          ? (en
            ? `${u.referral_remaining} more to the ${tr(u.referral_next_color_label || "")} badge.`
            : `فاضل ${u.referral_remaining} على العلامة ال${u.referral_next_color_label}.`)
          : (en ? "You are at the highest level: the gold badge!" : "إنت في أعلى مستوى: العلامة الدهبي!");
      }
      const copyBtn = document.getElementById("invite-copy-btn");
      if (copyBtn) {
        copyBtn.onclick = async () => {
          try { await navigator.clipboard.writeText(link); toast(en ? "Invite link copied" : "اتنسخ رابط الدعوة"); }
          catch { toast(link); }
        };
      }
      openModal("invite-modal");
    });
    const refParam = new URLSearchParams(location.search).get("ref");
    if (refParam) {
      const refInput = document.getElementById("reg-referral-code");
      if (refInput) refInput.value = refParam.trim().toUpperCase();
    }
    document.getElementById("chat-send-btn")?.addEventListener("click", sendChat);
    document.getElementById("chat-input")?.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendChat(); }
    });
    document.getElementById("chat-back-btn")?.addEventListener("click", openChatList);
    document.getElementById("floating-support-btn")?.addEventListener("click", openSupport);
    document.getElementById("support-send-btn")?.addEventListener("click", sendSupport);
    document.getElementById("admin-support-modal-send")?.addEventListener("click", async () => {
      const input = document.getElementById("admin-support-modal-input");
      const body = input.value.trim();
      if (!body || !state.adminSupportThread?.conversation) return;
      try {
        state.adminSupportThread = await api(`/api/admin/support/conversations/${state.adminSupportThread.conversation.id}/reply`, { method: "POST", body: { body } });
        state.adminSupportData = await api("/api/admin/support/conversations");
        input.value = "";
        toast(tr("تم إرسال الرد"));
        renderAdminSupportModal();
      } catch (err) { toast(err.message); }
    });
    document.getElementById("admin-support-modal-toggle")?.addEventListener("click", async (e) => {
      const conv = state.adminSupportThread?.conversation;
      if (!conv || e.currentTarget.disabled) return;
      const nextStatus = conv.status === "closed" ? "open" : "closed";
      e.currentTarget.disabled = true;
      try {
        state.adminSupportThread = await api(`/api/admin/support/conversations/${conv.id}/status`, { method: "PUT", body: { status: nextStatus } });
        state.adminSupportData = await api("/api/admin/support/conversations");
        if (nextStatus === "closed") {
          // Closing must visibly close: shut the popup and refresh the
          // list behind it, otherwise the button looks broken (the
          // label flip alone read as «مش شغال» on the phone).
          closeModal("admin-support-modal");
          renderAdmin();
          toast("اتقفلت المحادثة");
        } else {
          renderAdminSupportModal();
          toast("اتفتحت المحادثة");
        }
      } catch (err) { toast(err.message); }
      finally { e.currentTarget.disabled = false; }
    });
    document.getElementById("support-input")?.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendSupport(); }
    });
    document.getElementById("open-settings-btn").addEventListener("click", () => setDrawer(false));
    document.getElementById("drawer-logout-btn").addEventListener("click", async () => { setDrawer(false); await handleAuthClick(); });
    document.querySelectorAll("[data-view]").forEach((b) => b.addEventListener("click", async () => {
      state.view = b.dataset.view; state.selectedId = null; state.selectedProfile = null;
      if (state.view === "dashboard" && isStaff()) state.view = "admin";
      if (state.view === "dashboard" && state.user) {
        await refreshCurrentUser();
        if (state.user?.photographer_id) await loadDashboard();
      }
      if (state.view === "admin" && isStaff()) await loadAdmin();
      if (state.view === "bookings" && state.user) await loadBookings();
      window.scrollTo({ top: 0, behavior: "smooth" });
      render();
    }));

    document.getElementById("theme-toggle-btn").addEventListener("click", () => {
      const dark = !document.documentElement.classList.contains("dark");
      document.documentElement.classList.toggle("dark", dark);
      document.getElementById("theme-icon-moon").hidden = dark;
      document.getElementById("theme-icon-sun").hidden = !dark;
      localStorage.setItem(LS_THEME_MODE, dark ? "dark" : "light");
      applySettings();
    });

    document.getElementById("lightbox-close").addEventListener("click", closeLightbox);
    document.getElementById("lightbox-prev").addEventListener("click", () => { state.lightboxIndex = (state.lightboxIndex - 1 + state.lightboxItems.length) % state.lightboxItems.length; openLightbox(); });
    document.getElementById("lightbox-next").addEventListener("click", () => { state.lightboxIndex = (state.lightboxIndex + 1) % state.lightboxItems.length; openLightbox(); });
  }

  if (localStorage.getItem(LS_THEME_MODE) === "dark") {
    document.documentElement.classList.add("dark");
    document.getElementById("theme-icon-moon").hidden = true;
    document.getElementById("theme-icon-sun").hidden = false;
  }

  // A saved user choice always wins over the ?lang= URL parameter
  // (e.g. Google's English result link); the URL only seeds the
  // language for a first visit with no saved choice yet.
  const savedLang = localStorage.getItem(LS_LANG);
  if (savedLang !== "en" && savedLang !== "ar") {
    const urlLang = new URLSearchParams(location.search).get("lang");
    if (urlLang === "en" || urlLang === "ar") localStorage.setItem(LS_LANG, urlLang);
  }

  document.getElementById("lang-toggle-btn")?.addEventListener("click", () => {
    const nextLang = currentLang() === "en" ? "ar" : "en";
    localStorage.setItem(LS_LANG, nextLang);
    const url = new URL(location.href);
    url.searchParams.set("lang", nextLang);
    location.replace(url.toString());
  });
  applyLanguage();
  initEvents();
  loadInitial();
})();
