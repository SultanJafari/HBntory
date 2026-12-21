"""Arabic texts for the Backoffice. The key is the exact English text used in the code."""
import re

AR = {
    # Navigation and shared
    "Home": "الرئيسية",
    "Users": "المستخدمون",
    "Branches": "الفروع",
    "Stock": "المخزون",
    "Logout": "تسجيل الخروج",
    "Dark mode": "الوضع الداكن",
    "Light mode": "الوضع الفاتح",
    "Show": "إظهار",
    "Hide": "إخفاء",
    "Cancel": "إلغاء",
    "Save": "حفظ",
    "Edit": "تعديل",
    "Delete": "حذف",
    "Active": "نشط",
    "Deleted": "محذوف",
    "Restore": "استرجاع",
    "User not found": "المستخدم غير موجود.",
    "Branch": "الفرع",
    "Username": "اسم المستخدم",
    "Password": "كلمة المرور",
    "admin": "مدير",
    "user": "موظف",

    # Login
    "Stock, branch by branch.": "المخزون، فرعاً بفرع.",
    "Add, remove and check the quantities of your branch in one place.": "أضف وأزل وتحقق من كميات فرعك في مكان واحد.",
    "Every change is checked before it is saved": "يُتحقق من كل تغيير قبل حفظه",
    "Each branch sees only its own stock": "كل فرع يرى مخزونه فقط",
    "Works on a phone as well as a computer": "يعمل على الجوال والكمبيوتر",
    "Staff only": "للموظفين فقط",
    "Welcome back": "أهلاً بعودتك",
    "Enter your username and password.": "أدخل اسم المستخدم وكلمة المرور.",
    "Log in": "دخول",
    "Welcome back.": "أهلاً بعودتك.",

    # Home
    "Welcome, {name}": "أهلاً، {name}",
    "What would you like to do today?": "ماذا تريد أن تفعل اليوم؟",
    "Manage users": "إدارة المستخدمين",
    "Manage branches": "إدارة الفروع",
    "View stock": "عرض المخزون",
    "Add or remove stock": "إضافة أو إزالة مخزون",

    # Users
    "Create accounts for staff and assign them to a branch.": "أنشئ حسابات للموظفين واربطهم بفرع.",
    "New user": "مستخدم جديد",
    "Total accounts": "إجمالي الحسابات",
    "Role": "الدور",
    "Status": "الحالة",
    "Actions": "الإجراءات",
    "Back to users": "العودة إلى المستخدمين",
    "The user logs in with this username and password.": "يدخل المستخدم بهذا الاسم وكلمة المرور.",
    "Use 10 or more characters, mixing letters and digits.": "استخدم 10 أحرف أو أكثر مع خلط الحروف والأرقام.",
    "Choose a branch": "اختر فرعاً",
    "Create user": "إنشاء المستخدم",
    "Edit {name}": "تعديل {name}",
    "Change the password or move the user to another branch.": "غيّر كلمة المرور أو انقل المستخدم إلى فرع آخر.",
    "New password": "كلمة المرور الجديدة",
    "Leave empty to keep the current password.": "اتركها فارغة للإبقاء على كلمة المرور الحالية.",

    # Branches
    "{n} branches. Each user belongs to one of them.": "عدد الفروع: {n}. كل مستخدم ينتمي إلى أحدها.",
    "New branch": "فرع جديد",
    "Add branch": "إضافة فرع",

    # Stock page
    "Stock: {branch}": "المخزون: {branch}",
    "{n} products": "المنتجات: {n}",
    "Check quantity": "التحقق من الكمية",
    "Add stock": "إضافة مخزون",
    "Remove stock": "إزالة مخزون",
    "SKU": "رمز المنتج (SKU)",
    "Product": "المنتج",
    "Quantity": "الكمية",
    "SKU to look up": "رمز المنتج للبحث",
    "SKU, e.g. HB-MON-2101": "الرمز، مثال HB-MON-2101",
    "No stock in this branch.": "لا يوجد مخزون في هذا الفرع.",

    # Dashboard-style pages
    "Quick actions": "إجراءات سريعة",
    "Language": "اللغة",
    "Toggle menu": "إظهار/إخفاء القائمة",
    "Account": "الحساب",
    "Change password (optional)": "تغيير كلمة المرور (اختياري)",
    "Enter branch name": "أدخل اسم الفرع",
    "Search users...": "ابحث عن مستخدم...",
    "Search products...": "ابحث عن منتج...",
    "All roles": "كل الأدوار",
    "All branches": "كل الفروع",
    "All statuses": "كل الحالات",
    "Showing {shown} of {total}": "عرض {shown} من {total}",
    "Check, add and remove the products of this branch.": "تحقق من منتجات هذا الفرع وأضف وأزل منها.",
    "Total products": "إجمالي المنتجات",
    "Total stock": "إجمالي المخزون",
    "Low stock": "مخزون منخفض",
    "Out of stock": "نافد",
    "In stock": "متوفر",

    # Branch names (data from the database)
    "Riyadh": "الرياض",
    "Jeddah": "جدة",
    "Jezan": "جازان",

    # Messages: login and users (auth and admin routes)
    "Invalid username or password": "اسم المستخدم أو كلمة المرور غير صحيحة.",
    "Username and password are required": "اسم المستخدم وكلمة المرور مطلوبان.",
    "Choose a valid branch": "اختر فرعاً صالحاً.",
    "Username already exists": "اسم المستخدم موجود مسبقاً.",
    "New password must be different from the current one": "يجب أن تختلف كلمة المرور الجديدة عن الحالية.",
    "Password must be at least 10 characters": "يجب أن تتكون كلمة المرور من 10 أحرف على الأقل.",
    "Password must contain letters and numbers": "يجب أن تحتوي كلمة المرور على حروف وأرقام.",
    "Password must not contain the username": "يجب ألا تحتوي كلمة المرور على اسم المستخدم.",

    # Messages: branches
    "Branch name is required": "اسم الفرع مطلوب.",
    "Branch already exists": "الفرع موجود مسبقاً.",
    "This branch has users or stock, so it cannot be deleted": "لا يمكن حذف هذا الفرع لأن فيه موظفين أو مخزون.",
    "Delete this branch?": "حذف هذا الفرع؟",
    "Edit branch": "تعديل الفرع",
    "Back to branches": "العودة إلى الفروع",
    "Branch name": "اسم الفرع",

    # Messages: stock (services and stock routes)
    "Quantity must be a positive whole number": "يجب أن تكون الكمية عدداً صحيحاً موجباً.",
    "Quantity must be a whole number.": "يجب أن تكون الكمية رقماً صحيحاً.",
    "Product service is unavailable. Stock cannot be added right now.": "خدمة المنتجات غير متاحة. لا يمكن إضافة المخزون الآن.",
    "Enter a SKU to look up.": "أدخل رمز المنتج للبحث.",
}

# Messages that contain numbers or names: regular expression -> Arabic text with {0}, {1} for the captured parts.
PATTERNS = [
    (re.compile(r"^User (.+) created$"), "تم إنشاء المستخدم {0}."),
    (re.compile(r"^User (.+) updated$"), "تم تحديث المستخدم {0}."),
    (re.compile(r"^User (.+) deleted$"), "تم حذف المستخدم {0}."),
    (re.compile(r"^Branch (.+) created$"), "تم إنشاء الفرع {0}."),
    (re.compile(r"^Branch (.+) updated$"), "تم تحديث الفرع {0}."),
    (re.compile(r"^Branch (.+) deleted$"), "تم حذف الفرع {0}."),
    (re.compile(r"^Only (\d+) in stock$"), "المتوفر {0} فقط في المخزون."),
    (re.compile(r"^Added (\d+) x (.+)\.$"), "تمت إضافة {0} × {1}."),
    (re.compile(r"^Removed (\d+) x (.+)\.$"), "تمت إزالة {0} × {1}."),
    (re.compile(r"^Product (.+) does not exist in the catalog\.$"), "المنتج {0} غير موجود في الكتالوج."),
    (re.compile(r"^(.+): (\d+) in stock\.$"), "{0}: المتوفر {1} في المخزون."),
    (re.compile(r"^User (.+) restored$"), "تم استرجاع المستخدم {0}.")
]
