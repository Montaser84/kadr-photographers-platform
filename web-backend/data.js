const CATEGORIES = [
  { id: "all", label: "الكل" },
  { id: "weddings", label: "أفراح ومناسبات" },
  { id: "portrait", label: "بورتريه وفاشون" },
  { id: "products", label: "منتجات وتجاري" },
  { id: "family", label: "أطفال وعائلات" },
  { id: "architecture", label: "عقارات ومعمار" },
  { id: "events", label: "فعاليات وحفلات" }
];

const CITIES = [
  "الكل",
  "القاهرة",
  "الجيزة",
  "الإسكندرية",
  "الساحل الشمالي",
  "شرم الشيخ",
  "المنصورة"
];

const INITIAL_PHOTOGRAPHERS = [
  {
    id: "youssef-mansoury",
    name: "يوسف المنصوري",
    specialty: "weddings",
    specialtyLabel: "أفراح ومناسبات",
    city: "القاهرة",
    area: "التجمع الخامس",
    phoneDisplay: "010 2847 9315",
    phoneRaw: "201028479315",
    yearsExp: 8,
    shootsCompleted: 215,
    responseTime: "خلال ساعة",
    verified: true,
    bio: "مصور أفراح وكتب كتاب بأسلوب وثائقي دافئ يركز على اللحظات العفوية والإضاءة الطبيعية في الأماكن التاريخية والفنادق المفتوحة.",
    gear: ["Sony A7R V", "FE 85mm f/1.4 GM", "FE 35mm f/1.4 GM", "Godox AD400Pro"],
    cover: "./assets/wedding_hero.webp",
    portfolio: [
      { src: "./assets/wedding_hero.webp", title: "جلسة فرح كلاسيكية — القاهرة التاريخية" },
      { src: "./assets/wedding_detail.webp", title: "تفاصيل العروسين وسط إضاءة الغروب" },
      { src: "./assets/wedding_bw.webp", title: "تعديل فيلمي أبيض وأسود كلاسيكي" },
      { src: "./assets/wedding_film.webp", title: "درجات لونية دافئة بطابع سينمائي" }
    ],
    packages: [
      {
        name: "باقة كتب الكتاب",
        price: 4500,
        duration: "3 ساعات",
        featured: false,
        features: [
          "100 صورة معدلة بالكامل بأعلى جودة",
          "تغطية كتب الكتاب وجلسة تصوير العروسين",
          "رابط تسليم سحابي خلال 5 أيام عمل",
          "مصور مساعد لتنظيم الإضاءة"
        ]
      },
      {
        name: "باقة الفرح الكاملة",
        price: 9500,
        duration: "8 ساعات",
        featured: true,
        features: [
          "300 صورة معدلة باحترافية",
          "فوتوسيشن خارجي قبل الحفل + تغطية الحفل",
          "ألبوم مطبوع فاخر 30×40 سم",
          "تسليم أولي (20 صورة) خلال 48 ساعة"
        ]
      },
      {
        name: "باقة VIP مع فيديو",
        price: 16500,
        duration: "يوم كامل",
        featured: false,
        features: [
          "500 صورة + تغطية بمصورَين",
          "برومو فيديو سينمائي 3 دقائق",
          "ألبومين (للعروسين والأهل)",
          "تسليم كامل خلال 7 أيام"
        ]
      }
    ],
    reviews: [
      {
        id: "r1",
        author: "أحمد ومحمود سالم",
        rating: 5,
        date: "2026-11-18",
        comment: "تعامل راقٍ جداً والتزام بالمواعيد، الصور طلعت طبيعية ودافئة بشكل فاق توقعاتنا."
      },
      {
        id: "r2",
        author: "ندى حسن",
        rating: 5,
        date: "2026-10-29",
        comment: "أكتر حاجة عجبتني إنه بيسيبكم على طبيعتكم فالصور بتطلع حقيقية ومش مصطنعة."
      },
      {
        id: "r3",
        author: "كريم فؤاد",
        rating: 4,
        date: "2026-10-02",
        comment: "جودة ممتازة وتسليم سريع، السعر واضح من البداية من غير أي مصاريف مفاجئة."
      }
    ]
  },
  {
    id: "salma-abdelrahman",
    name: "سلمى عبدالرحمن",
    specialty: "portrait",
    specialtyLabel: "بورتريه وفاشون",
    city: "الإسكندرية",
    area: "كفر عبده",
    phoneDisplay: "012 7610 4482",
    phoneRaw: "201276104482",
    yearsExp: 6,
    shootsCompleted: 184,
    responseTime: "خلال ساعتين",
    verified: true,
    bio: "مصورة بورتريه وبراندات أزياء محلية، أعمل على إظهار الشخصية والهوية البصرية بإضاءة ناعمة وزوايا مجلات عصرية.",
    gear: ["Canon EOS R5", "RF 50mm f/1.2L", "RF 28-70mm f/2L", "Profoto B10"],
    cover: "./assets/portrait_hero.webp",
    portfolio: [
      { src: "./assets/portrait_hero.webp", title: "إطلالة تحريرية على بحر الإسكندرية" },
      { src: "./assets/portrait_detail.webp", title: "بورتريه مقرب بإضاءة طبيعية ناعمة" },
      { src: "./assets/portrait_bw.webp", title: "نسخة مونكروم فنية للكتالوج" },
      { src: "./assets/portrait_film.webp", title: "معالجة لونية دافئة بطابع فيلم" }
    ],
    packages: [
      {
        name: "جلسة بورتريه شخصية",
        price: 1800,
        duration: "ساعتان",
        featured: false,
        features: [
          "25 صورة معدلة بدقة عالية",
          "تغيير إطلالتين (Outfits)",
          "اختيار لوكيشن خارجي أو ستوديو",
          "تسليم خلال 3 أيام عمل"
        ]
      },
      {
        name: "باقة صناع المحتوى",
        price: 3400,
        duration: "4 ساعات",
        featured: true,
        features: [
          "60 صورة جاهزة للسوشيال ميديا",
          "4 إطلالات مختلفة + توجيه كامل للوقوف",
          "نسخ مقصوصة للريلز والقصص",
          "تسليم خلال 4 أيام عمل"
        ]
      },
      {
        name: "تصوير كولكشن فاشون",
        price: 7800,
        duration: "يوم تصوير",
        featured: false,
        features: [
          "120 صورة لوك بوك وإعلانات",
          "تجهيز الإضاءة ومساعد ستايلنج",
          "ترخيص استخدام تجاري كامل",
          "تسليم النسخ الأساسية خلال 48 ساعة"
        ]
      }
    ],
    reviews: [
      {
        id: "r4",
        author: "لينا الشافعي",
        rating: 5,
        date: "2026-11-24",
        comment: "سلمى بتريحك جداً قدام الكاميرا، أول مرة أحب كل صوري في السيشن بدون استثناء!"
      },
      {
        id: "r5",
        author: "براند رمال",
        rating: 5,
        date: "2026-11-05",
        comment: "صوّرنا معاها كولكشن الشتاء والمبيعات زادت بشكل ملحوظ بسبب نقاء الصور."
      }
    ]
  },
  {
    id: "karim-shennawy",
    name: "كريم الشناوي",
    specialty: "products",
    specialtyLabel: "منتجات وتجاري",
    city: "الجيزة",
    area: "الشيخ زايد",
    phoneDisplay: "010 9532 1170",
    phoneRaw: "201095321170",
    yearsExp: 7,
    shootsCompleted: 310,
    responseTime: "خلال 30 دقيقة",
    verified: true,
    bio: "ستوديو متخصص في تصوير المنتجات الفاخرة، العطور، الأطعمة، ومتاجر التجارة الإلكترونية مع عناية دقيقة بالخامات والانعكاسات.",
    gear: ["Fujifilm GFX 100S", "GF 120mm Macro", "GF 80mm f/1.7", "Godox QT600II"],
    cover: "./assets/product_hero.webp",
    portfolio: [
      { src: "./assets/product_hero.webp", title: "تصوير إعلاني لعطر على حجر الترافرتين" },
      { src: "./assets/product_detail.webp", title: "لقطة ماكرو للزجاج والانعكاسات الضوئية" },
      { src: "./assets/product_bw.webp", title: "تباين أحادي لإبراز ملمس الخامة" },
      { src: "./assets/product_film.webp", title: "تكوين تجاري بألوان برونزية دافئة" }
    ],
    packages: [
      {
        name: "باقة المتجر الصغير",
        price: 2500,
        duration: "10 منتجات",
        featured: false,
        features: [
          "20 صورة بخلفية نظيفة أو ديكور بسيط",
          "تنسيق الإضاءة وإزالة الانعكاسات",
          "مقاسات جاهزة للمتجر وإنستجرام",
          "تسليم خلال 3 أيام عمل"
        ]
      },
      {
        name: "باقة الحملة الإعلانية",
        price: 5500,
        duration: "25 صورة إبداعية",
        featured: true,
        features: [
          "إكسسوارات وديكور مخصص (Props Styling)",
          "معالجة ريتاتش إعلاني متقدم",
          "صلاحية استخدام في الإعلانات الممولة",
          "مراجعة أولية مع العميل قبل التسليم"
        ]
      },
      {
        name: "إنتاج شهري للبراندات",
        price: 11000,
        duration: "شهرياً",
        featured: false,
        features: [
          "50 صورة منتج ولايف ستايل",
          "مقطعا فيديو قصيران للمنتجات",
          "أولوية في مواعيد الاستوديو",
          "تسليم على دفعتين خلال الشهر"
        ]
      }
    ],
    reviews: [
      {
        id: "r6",
        author: "دار عطور العنبر",
        rating: 5,
        date: "2026-12-01",
        comment: "أعلى مستوى تفاصيل في الزجاج والظلال اتعاملنا معاه في مصر. دقة في المواعيد وتنظيم رائع."
      },
      {
        id: "r7",
        author: "محمد الجندي",
        rating: 5,
        date: "2026-11-12",
        comment: "استلمت الصور جاهزة للمتجر الإلكتروني بجودة عالية جداً وساعدني في تصميم الفكرة من الصفر."
      }
    ]
  },
  {
    id: "mariam-hossam",
    name: "مريم حسام",
    specialty: "family",
    specialtyLabel: "أطفال وعائلات",
    city: "القاهرة",
    area: "المعادي",
    phoneDisplay: "011 4208 6693",
    phoneRaw: "201142086693",
    yearsExp: 5,
    shootsCompleted: 162,
    responseTime: "خلال ساعة",
    verified: true,
    bio: "جلسات منزلية وفي الحدائق للعائلات والأطفال حديثي الولادة بإضاءة طبيعية هادئة تحفظ ذكريات البيت بكل صدق ودفء.",
    gear: ["Nikon Z8", "NIKKOR Z 35mm f/1.4", "NIKKOR Z 85mm f/1.8", "Natural Light Kit"],
    cover: "./assets/family_hero.webp",
    portfolio: [
      { src: "./assets/family_hero.webp", title: "جلسة عائلية منزلية في إضاءة الصباح" },
      { src: "./assets/family_detail.webp", title: "ضحكات ولحظات عفوية مع الأطفال" },
      { src: "./assets/family_bw.webp", title: "ذكريات كلاسيكية بالأبيض والأسود" },
      { src: "./assets/family_film.webp", title: "تلوين كريمي دافئ وناعم" }
    ],
    packages: [
      {
        name: "جلسة ميني عائلية",
        price: 1600,
        duration: "ساعة واحدة",
        featured: false,
        features: [
          "20 صورة معدلة بألوان هادئة",
          "مناسبة للآباء مع طفل أو طفلين",
          "إمكانية التصوير في منزلك",
          "تسليم خلال 4 أيام"
        ]
      },
      {
        name: "باقة الذكريات الكاملة",
        price: 2900,
        duration: "ساعتان ونصف",
        featured: true,
        features: [
          "45 صورة معدلة بالكامل",
          "شاملة العائلة الكبيرة أو أعياد الميلاد الصغيرة",
          "10 صور مطبوعة مقاس 15×20 سم",
          "تسليم إلكتروني سريع + ألبوم رقمي"
        ]
      },
      {
        name: "باقة البيبي + العائلة",
        price: 4200,
        duration: "3 ساعات مرنة",
        featured: false,
        features: [
          "60 صورة مع استراحات مريحة للطفل",
          "إكسسوارات ألوان محايدة معقمة",
          "ألبوم مطبوع صغير هدية",
          "تسليم خلال 5 أيام عمل"
        ]
      }
    ],
    reviews: [
      {
        id: "r8",
        author: "هبة طارق",
        rating: 5,
        date: "2026-11-28",
        comment: "صبورة جداً مع الأطفال وعرفت تاخد ضحكات طبيعية من غير ما الولد يمل خالص."
      },
      {
        id: "r9",
        author: "رامي عادل",
        rating: 4,
        date: "2026-10-14",
        comment: "الصور في البيت طلعت أحلى بكتير من الاستوديو. بالتأكيد هنكرر التجربة."
      }
    ]
  },
  {
    id: "omar-farouk",
    name: "عمر فاروق",
    specialty: "architecture",
    specialtyLabel: "عقارات ومعمار",
    city: "الساحل الشمالي",
    area: "سيدي عبدالرحمن",
    phoneDisplay: "015 5190 3844",
    phoneRaw: "201551903844",
    yearsExp: 9,
    shootsCompleted: 142,
    responseTime: "خلال ساعتين",
    verified: true,
    bio: "تصوير معماري وفندقي للفيلات والمنتجعات وشركات التطوير العقاري بتقنيات HDR متوازنة وإضاءة الشفق الأزرق.",
    gear: ["Sony A7 IV", "FE 12-24mm f/2.8 GM", "TS-E 24mm Tilt-Shift", "DJI Mavic 3 Pro"],
    cover: "./assets/arch_hero.webp",
    portfolio: [
      { src: "./assets/arch_hero.webp", title: "فيلا ساحلية وقت الشفق مع المسبح" },
      { src: "./assets/arch_detail.webp", title: "تفاصيل الواجهة المائية والخطوط المعمارية" },
      { src: "./assets/arch_bw.webp", title: "دراسة معمارية بالأبيض والأسود" },
      { src: "./assets/arch_film.webp", title: "تناغم الإضاءة الدافئة والخشب الطبيعي" }
    ],
    packages: [
      {
        name: "شقة أو وحدة سكنية",
        price: 3000,
        duration: "ساعتان",
        featured: false,
        features: [
          "18 صورة داخلية بتصحيح خطوط معمارية",
          "معالجة HDR متوازنة للنوافذ",
          "مناسبة للإعلانات العقارية وAirbnb",
          "تسليم خلال 48 ساعة"
        ]
      },
      {
        name: "فيلا فاخرة (مع درون)",
        price: 6500,
        duration: "4 ساعات (تشمل الغروب)",
        featured: true,
        features: [
          "35 صورة داخلية وخارجية ولقطات شفق",
          "8 لقطات جوية بطائرة الدرون",
          "تجهيز ترتيب الأثاث البسيط قبل التصوير",
          "تسليم خلال 3 أيام عمل"
        ]
      },
      {
        name: "تغطية منتجع أو مشروع",
        price: 14500,
        duration: "يومين عمل",
        featured: false,
        features: [
          "70 صورة معمارية وفندقية شاملة",
          "فيديو جولة عقارية 4K مدته دقيقتان",
          "ترخيص إعلاني لشركات التطوير",
          "تسليم منظم حسب المرافق والغرف"
        ]
      }
    ],
    reviews: [
      {
        id: "r10",
        author: "المهندس وائل زكي",
        rating: 5,
        date: "2026-11-19",
        comment: "عمر بيفهم الزوايا المعمارية والخطوط المستقيمة صح، صور المشروع اتباعت بيها الوحدات بسرعة."
      },
      {
        id: "r11",
        author: "ساحل فيلاز",
        rating: 5,
        date: "2026-09-22",
        comment: "لقطات الغروب والدرون كانت خرافية والتزام عالي جداً بالجدول."
      }
    ]
  },
  {
    id: "nour-tarek",
    name: "نورالدين طارق",
    specialty: "events",
    specialtyLabel: "فعاليات وحفلات",
    city: "شرم الشيخ",
    area: "خليج نعمة",
    phoneDisplay: "010 6621 5098",
    phoneRaw: "201066215098",
    yearsExp: 6,
    shootsCompleted: 198,
    responseTime: "خلال ساعة",
    verified: true,
    bio: "تغطية سينمائية للمؤتمرات، حفلات العشاء الخاصة، الفعاليات السياحية وتجمعات الشركات في شرم الشيخ والقاهرة والجونة.",
    gear: ["Sony A7S III", "Sony A7 IV", "24-70mm f/2.8 GM II", "70-200mm f/2.8 GM II"],
    cover: "./assets/events_hero.webp",
    portfolio: [
      { src: "./assets/events_hero.webp", title: "حفل عشاء خاص تحت أضواء الجبل والبحر" },
      { src: "./assets/events_detail.webp", title: "أجواء الضيوف وتفاصيل الطاولة المضيئة" },
      { src: "./assets/events_bw.webp", title: "توثيق ليلي بأسلوب الصحافة المصورة" },
      { src: "./assets/events_film.webp", title: "أجواء شفقية دافئة بالبحر الأحمر" }
    ],
    packages: [
      {
        name: "تغطية فعالية قصيرة",
        price: 3800,
        duration: "3 ساعات",
        featured: false,
        features: [
          "100 صورة معدلة جاهزة للنشر",
          "تغطية المتحدثين والضيوف والتفاصيل",
          "تسليم سريع خلال 48 ساعة",
          "نسخ جاهزة للصحافة والسوشيال ميديا"
        ]
      },
      {
        name: "باقة المؤتمرات والحفلات",
        price: 7200,
        duration: "6 ساعات",
        featured: true,
        features: [
          "220 صورة تغطية شاملة",
          "مصور ثاني عند الطلب (أو إضاءة إضافية)",
          "إرسال 15 صورة فورية أثناء الفعالية",
          "رابط معرض خاص باسم العميل"
        ]
      },
      {
        name: "باقة الفعاليات الكبرى",
        price: 15000,
        duration: "يوم كامل",
        featured: false,
        features: [
          "400+ صورة بفريق مكون من مصورَين",
          "ملخص فيديو Highlights مدته 90 ثانية",
          "أرشفة عالية الدقة لمدة سنة كاملة",
          "إمكانية السفر لجميع المحافظات"
        ]
      }
    ],
    reviews: [
      {
        id: "r12",
        author: "شركة أفق للفعاليات",
        rating: 5,
        date: "2026-12-03",
        comment: "اشتغلنا مع نور في 4 مؤتمرات السنة دي، دايماً حاضر في اللحظة الصح وبعتلنا الصور في نفس الليلة."
      },
      {
        id: "r13",
        author: "دينا مجدي",
        rating: 5,
        date: "2026-10-17",
        comment: "تصويره لحفلة العشاء على البحر طلع كأنه فيلم. الألوان والجو العام تحفة."
      }
    ]
  }
];
