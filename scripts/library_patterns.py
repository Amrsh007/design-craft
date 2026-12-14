#!/usr/bin/env python3
"""
Pattern pages for `showcase/library/`: screen states, common screens, landing-page shapes,
device frames, a store-screenshot template, charts and desktop patterns.

Imported by `library_pages.py`, which owns the page shell, tokens and language switch.
All copy and numbers are sample data. Nothing here copies a real product’s screens.
"""

from __future__ import annotations

import html

from library_pages import ic, page, t

PATTERN_CSS = """
.stack { display: grid; gap: 28px; }
.mock-grid { display: grid; gap: 20px; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); align-items: start; }
.mock { display: grid; gap: 14px; padding: 20px; border-radius: var(--r-lg); border: 1px solid var(--line);
  background: var(--surface); }
.mock-head { display: grid; gap: 2px; padding-block-end: 12px; border-block-end: 1px solid var(--line); }
.mock-head h2 { font-size: 15px; }
.mock-head span { font-size: 13px; color: var(--muted); }
.state { display: grid; justify-items: center; text-align: center; gap: 10px; padding: 24px 12px; }
.state-icon { display: grid; place-items: center; inline-size: 56px; block-size: 56px; border-radius: 16px;
  background: var(--accent-soft); color: var(--accent-text); }
.state-icon.bad { background: var(--surface-2); color: var(--danger); }
.state p { color: var(--muted); max-inline-size: 34ch; }
.row { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
.row.end { justify-content: flex-end; }
.banner { display: flex; gap: 10px; align-items: center; padding: 10px 12px; border-radius: var(--r-md);
  background: var(--surface-2); color: var(--ink); font-size: 14px; }
.banner .icon { color: var(--warn); }
.banner.ok .icon { color: var(--success); }
.sk { display: block; block-size: 12px; border-radius: 6px; background: var(--surface-2);
  animation: skPulse 1.4s ease-in-out infinite; }
.sk.lg { block-size: 18px; inline-size: 60%; } .sk.md { inline-size: 85%; } .sk.sm { inline-size: 40%; }
.sk-avatar { inline-size: 40px; block-size: 40px; border-radius: 50%; background: var(--surface-2); flex: none;
  animation: skPulse 1.4s ease-in-out infinite; }
@keyframes skPulse { 50% { opacity: .55; } }
.field-group { display: grid; gap: 6px; }
.list { display: grid; }
.list-row { display: flex; align-items: center; gap: 12px; min-height: 52px; padding-inline: 4px;
  border-block-end: 1px solid var(--line); }
.list-row:last-child { border-block-end: 0; }
.list-row .grow { flex: 1; display: grid; }
.list-row small { color: var(--muted); font-size: 13px; }
.switch { position: relative; inline-size: 52px; min-height: 44px; border: 0; background: none; cursor: pointer; padding: 0; }
.switch::before { content: ""; position: absolute; inset-inline: 0; inset-block-start: 10px; block-size: 24px;
  border-radius: 999px; background: var(--line); transition: background-color .2s var(--ease); }
.switch::after { content: ""; position: absolute; inset-block-start: 13px; inset-inline-start: 3px; inline-size: 18px;
  block-size: 18px; border-radius: 50%; background: var(--surface); transition: transform .2s var(--ease); }
.switch[aria-checked="true"]::before { background: var(--accent); }
.switch[aria-checked="true"]::after { transform: translateX(calc(28px * var(--dir))); }
html[dir="ltr"] { --dir: 1; } html[dir="rtl"] { --dir: -1; }
.plans { display: grid; gap: 10px; }
.plan { display: flex; gap: 12px; align-items: center; padding: 12px 14px; border-radius: var(--r-md);
  border: 1px solid var(--line); cursor: pointer; min-height: 56px; }
.plan:has(input:checked) { border-color: var(--accent); background: var(--accent-soft); }
.plan .grow { flex: 1; display: grid; }
.price-main { font-size: 20px; font-weight: 700; }
.fine { font-size: 13px; color: var(--muted); }
.dots { display: flex; gap: 6px; justify-content: center; }
.dots span { inline-size: 8px; block-size: 8px; border-radius: 50%; background: var(--line); }
.dots span[aria-current="step"] { inline-size: 22px; border-radius: 4px; background: var(--accent); }
.table-wrap { overflow-x: auto; border: 1px solid var(--line); border-radius: var(--r-md); }
table.data { inline-size: 100%; border-collapse: collapse; font-size: 14px; }
table.data th { position: sticky; inset-block-start: 0; background: var(--surface-2); color: var(--muted);
  font-weight: 600; text-align: start; padding: 10px 12px; }
table.data td { padding: 12px; border-block-start: 1px solid var(--line); }
table.data .n { text-align: end; font-variant-numeric: tabular-nums; }
.palette { border: 1px solid var(--line); border-radius: var(--r-lg); overflow: hidden; background: var(--bg); }
.palette-input { display: flex; align-items: center; gap: 10px; padding-inline: 14px; min-height: 52px;
  border-block-end: 1px solid var(--line); color: var(--muted); }
.palette-item { display: flex; align-items: center; gap: 10px; padding-inline: 14px; min-height: 44px; }
.palette-item[aria-selected="true"] { background: var(--accent-soft); color: var(--accent-text); }
.palette-item .grow { flex: 1; }
kbd { font-family: var(--font-mono); font-size: 12px; padding: 1px 6px; border-radius: 5px; border: 1px solid var(--line);
  background: var(--surface); color: var(--muted); }
.unread { inline-size: 8px; block-size: 8px; border-radius: 50%; background: var(--accent); flex: none; }
.sum-row { display: flex; justify-content: space-between; padding-block: 6px; font-size: 15px; }
.sum-row.total { font-weight: 700; font-size: 17px; border-block-start: 1px solid var(--line); padding-block-start: 12px; }
.full { inline-size: 100%; }
@media (prefers-reduced-motion: reduce) { .sk, .sk-avatar { animation: none; } }
"""


def mock(title_ar: str, title_en: str, rule_ar: str, rule_en: str, body: str) -> str:
    return (f'<article class="mock"><div class="mock-head">{t(title_ar, title_en, "h2")}'
            f'{t(rule_ar, rule_en)}</div>{body}</article>')


def btn(ar: str, en: str, cls: str = "btn", icon: str = "", extra: str = "") -> str:
    i = ic(icon, 18) if icon else ""
    x = f" {extra}" if extra else ""
    return f'<button type="button" class="{cls}"{x}>{i}{t(ar, en)}</button>'


# ---------------------------------------------------------------------------------------------
# Screen states
# ---------------------------------------------------------------------------------------------
def states_page() -> str:
    empty = mock("فارغ", "Empty", "سطر عن الفائدة وزر واحد يصنع أول عنصر.", "One line on the benefit and one button that makes the first item.",
                 f'<div class="state"><span class="state-icon">{ic("folder-open", 28)}</span>'
                 f'{t("لا توجد مشاريع بعد", "No projects yet", "h3")}'
                 f'{t("أنشئ أول مشروع لتتابع المهام والمواعيد في مكان واحد.", "Create your first project to keep tasks and dates in one place.", "p")}'
                 f'<div class="row">{btn("مشروع جديد", "New project", "btn btn-primary", "plus")}'
                 f'{btn("جرّب بمثال", "Try a sample", "btn btn-quiet")}</div></div>')
    error = mock("خطأ", "Error", "ماذا حدث، وما الذي يصلحه، وزر إعادة المحاولة.", "What happened, what fixes it, and a retry button.",
                 f'<div class="state"><span class="state-icon bad">{ic("circle-exclamation-point", 28)}</span>'
                 f'{t("تعذّر تحميل الفواتير", "Couldn’t load invoices", "h3")}'
                 f'{t("الخادم لم يرد خلال 10 ثوانٍ. بياناتك محفوظة؛ أعد المحاولة بعد لحظات.", "The server didn’t answer within 10 seconds. Your data is safe; try again in a moment.", "p")}'
                 f'<div class="row">{btn("أعد المحاولة", "Try again", "btn btn-primary", "refresh-cw")}'
                 f'{btn("حالة الخدمة", "Service status", "btn btn-quiet")}</div></div>')
    offline = mock("بلا اتصال", "Offline", "شريط واضح، والعمل يستمر، وما يُرسل لاحقاً مذكور.", "A clear banner, work continues, and what will sync later is named.",
                   f'<div class="banner">{ic("wifi-off", 20)}{t("أنت غير متصل. سنرسل 3 تعديلات عند عودة الاتصال.", "You’re offline. 3 changes will sync when you reconnect.")}</div>'
                   f'<div class="list">'
                   + "".join(f'<div class="list-row">{ic("file-text", 20)}<span class="grow">{t(a, e)}<small>{t(sa, se)}</small></span></div>'
                             for a, e, sa, se in [("عرض سعر المورد", "Supplier quote", "بانتظار الإرسال", "Waiting to sync"),
                                                  ("ملاحظات الاجتماع", "Meeting notes", "محفوظ على الجهاز", "Saved on this device")])
                   + f'</div><div class="banner ok">{ic("circle-check", 20)}{t("عاد الاتصال، وأُرسلت كل التعديلات.", "Back online. All changes synced.")}</div>')
    loading = mock("تحميل", "Loading", "هيكل بشكل المحتوى الحقيقي بعد 300ms، لا دوّامة وحدها.", "A skeleton shaped like the real content after 300ms, not a lone spinner.",
                   '<div class="list" aria-busy="true" aria-live="polite">'
                   + "".join('<div class="list-row"><span class="sk-avatar"></span><span class="grow" style="gap:8px">'
                             '<span class="sk md"></span><span class="sk sm"></span></span></div>' for _ in range(3))
                   + f'</div>{t("جارٍ تحميل الرسائل", "Loading messages", "span", "fine")}')
    success = mock("نجاح", "Success", "ما الذي تم، وما الخطوة التالية، مع رقم يمكن الرجوع إليه.", "What’s done, what comes next, and a reference to quote.",
                   f'<div class="state"><span class="state-icon">{ic("circle-check", 28)}</span>'
                   f'{t("تم إرسال الطلب", "Request sent", "h3")}'
                   f'<p><span data-ar="رقم الطلب" data-en="Reference">رقم الطلب</span> <bdi class="num">RQ-20481</bdi></p>'
                   f'{t("سيصلك رد على بريدك خلال يومي عمل.", "You’ll get a reply by email within two working days.", "p")}'
                   f'<div class="row">{btn("تتبّع الطلب", "Track request", "btn btn-primary")}</div></div>')
    permission = mock("طلب إذن", "Permission primer", "قبل نافذة النظام: فائدة واحدة وزر محايد واحد.", "Before the system dialog: one benefit and one neutral button.",
                      f'<div class="state"><span class="state-icon">{ic("bell", 28)}</span>'
                      f'{t("نذكّرك قبل موعدك بساعة", "We’ll remind you an hour before", "h3")}'
                      f'{t("سنطلب إذن الإشعارات الآن. يمكنك تغييره لاحقاً من الإعدادات.", "We’ll ask for notification access next. You can change it later in Settings.", "p")}'
                      f'{btn("متابعة", "Continue", "btn btn-primary full")}</div>')
    body = f'<div class="mock-grid">{empty}{error}{offline}{loading}{success}{permission}</div>'
    return page("حالات الشاشة", "Screen states",
                "الحالات الست التي تُنسى غالباً. صمّمها مع الشاشة لا بعدها.",
                "The six states that usually get forgotten. Design them with the screen, not after it.",
                body, PATTERN_CSS)


# ---------------------------------------------------------------------------------------------
# Common screens
# ---------------------------------------------------------------------------------------------
SCREENS_CSS = """
/* status chips are read-only labels, not buttons */
.chip { display: inline-flex; align-items: center; min-height: 28px; padding-inline: 10px; border-radius: 999px;
  background: var(--surface-2); font-size: 13px; font-weight: 600; }
.chip.ok { background: var(--accent-soft); color: var(--accent-text); }
"""


def screens_page() -> str:
    login = mock("تسجيل الدخول", "Sign in", "حقل البريد LTR، خطأ تحت الحقل، ورابط إنشاء حساب هادئ.", "Email field is LTR, errors sit under the field, sign-up is a quiet link.",
                 f'<div class="field-group"><label class="label" for="em">{t("البريد الإلكتروني", "Email")}</label>'
                 f'<input id="em" class="field" type="email" dir="ltr" value="sara@example.com" autocomplete="email"></div>'
                 f'<div class="field-group"><label class="label" for="pw">{t("كلمة المرور", "Password")}</label>'
                 f'<input id="pw" class="field" type="password" dir="ltr" value="12345" aria-invalid="true" aria-describedby="pw-err" autocomplete="current-password">'
                 f'<span id="pw-err" class="err">{ic("circle-exclamation-point", 16)}{t("كلمة المرور 8 أحرف على الأقل.", "Password needs at least 8 characters.")}</span></div>'
                 f'{btn("دخول", "Sign in", "btn btn-primary full")}'
                 f'<p class="fine">{t("ليس لديك حساب؟", "No account yet?")} <a href="#">{t("أنشئ حساباً", "Create one")}</a></p>')
    onboarding = mock("تعريف أول مرة", "Onboarding", "شاشة واحدة لكل فائدة، تخطٍّ ظاهر، ونقاط تقدّم.", "One benefit per screen, a visible skip, and progress dots.",
                      f'<div class="state"><span class="state-icon">{ic("calendar-check", 28)}</span>'
                      f'{t("مواعيدك في مكان واحد", "All your appointments in one place", "h3")}'
                      f'{t("اربط تقويمك، وسنرتّب يومك حول ما يهمك.", "Connect your calendar and we’ll plan your day around what matters.", "p")}'
                      f'<div class="dots" aria-label="Step 1 of 3"><span aria-current="step"></span><span></span><span></span></div></div>'
                      f'<div class="row" style="justify-content:space-between">{btn("تخطَّ", "Skip", "btn btn-quiet")}'
                      f'{btn("التالي", "Next", "btn btn-primary", "", "")}</div>')
    plans = "".join(
        f'<label class="plan"><input type="radio" name="plan"{" checked" if i == 0 else ""}><span class="grow">'
        f'{t(a, e, "strong")}<span class="fine">{t(fa, fe)}</span></span><span class="price-main num"><bdi>{p}</bdi></span></label>'
        for i, (a, e, fa, fe, p) in enumerate([
            ("سنوي", "Yearly", "يُدفع مرة كل سنة · يعادل $3.33 شهرياً", "Billed once a year · works out to $3.33/month", "$39.99/yr"),
            ("شهري", "Monthly", "يُدفع كل شهر", "Billed every month", "$4.99/mo")]))
    paywall = mock("صفحة الاشتراك", "Paywall", "السعر الكامل هو الأبرز، والتجديد والاستعادة ظاهران.", "The full billed price leads; renewal and restore are visible.",
                   f'{t("كل الميزات بلا حدود", "Everything, unlimited", "h3")}<div class="plans" role="radiogroup">{plans}</div>'
                   f'{btn("ابدأ الاشتراك", "Subscribe", "btn btn-primary full")}'
                   f'{t("يتجدد تلقائياً حتى تلغيه من إعدادات المتجر.", "Renews automatically until you cancel in store settings.", "p", "fine")}'
                   f'<div class="row">{btn("استعادة المشتريات", "Restore purchases", "btn btn-quiet")}<a class="fine" href="#">{t("الشروط", "Terms")}</a>'
                   f'<a class="fine" href="#">{t("الخصوصية", "Privacy")}</a></div>')
    settings_rows = [("bell", "الإشعارات", "Notifications", "true"), ("moon", "الوضع الداكن", "Dark mode", "false"),
                     ("languages", "اللغة", "Language", None), ("trash", "حذف الحساب", "Delete account", None)]
    srows = ""
    for icon, a, e, on in settings_rows:
        right = (f'<button type="button" class="switch" role="switch" aria-checked="{on}" aria-label="{e}"></button>' if on
                 else ic("chevron-right", 18))
        danger = ' style="color:var(--danger)"' if icon == "trash" else ""
        srows += f'<div class="list-row"{danger}>{ic(icon, 20)}<span class="grow">{t(a, e)}</span>{right}</div>'
    settings = mock("الإعدادات", "Settings", "مجموعات قصيرة، مفاتيح تعمل فوراً، والحذف ظاهر بلون الخطر.", "Short groups, switches apply at once, delete is visible in the danger colour.",
                    f'<div class="list">{srows}</div>')
    rows = [("INV-1042", "مؤسسة النخيل", "Palm Trading", "2,450.00", "مدفوعة", "Paid", True),
            ("INV-1043", "مكتب الرواد", "Pioneer Office", "980.50", "مستحقة", "Due", False),
            ("INV-1044", "شركة المدار", "Orbit Co.", "12,300.00", "مدفوعة", "Paid", True)]
    trs = "".join(
        f'<tr><td><bdi class="mono">{n}</bdi></td><td>{t(ca, ce)}</td><td class="n"><bdi>{amt}</bdi></td>'
        f'<td><span class="chip{" ok" if ok else ""}">{t(sa, se)}</span></td></tr>' for n, ca, ce, amt, sa, se, ok in rows)
    table = mock("جدول بيانات", "Data table", "أرقام بمحاذاة النهاية وأرقام جدولية، ورأس ثابت.", "Numbers end-aligned in tabular figures, sticky header.",
                 f'<div class="table-wrap"><table class="data"><thead><tr><th>{t("الفاتورة", "Invoice")}</th><th>{t("العميل", "Client")}</th>'
                 f'<th class="n">{t("المبلغ (ر.س)", "Amount (SAR)")}</th><th>{t("الحالة", "Status")}</th></tr></thead><tbody>{trs}</tbody></table></div>')
    form = mock("نموذج بتحقق", "Validated form", "تحقق عند مغادرة الحقل، والرسالة تقول كيف يُصلح.", "Validate on blur; the message says how to fix it.",
                f'<div class="field-group"><label class="label" for="ph">{t("رقم الجوال", "Mobile number")}</label>'
                f'<input id="ph" class="field" type="tel" dir="ltr" value="+966 5" aria-invalid="true" aria-describedby="ph-err" autocomplete="tel">'
                f'<span id="ph-err" class="err">{ic("circle-exclamation-point", 16)}{t("أكمل الرقم: 9 أرقام بعد +966.", "Finish the number: 9 digits after +966.")}</span></div>'
                f'<div class="field-group"><label class="label" for="ct">{t("المدينة", "City")}</label>'
                f'<input id="ct" class="field" value="" data-ar-ph="مثل: جدة" data-en-ph="e.g. Jeddah" placeholder="مثل: جدة" autocomplete="address-level2">'
                f'<span class="hint">{t("نستخدمها لحساب مدة التوصيل فقط.", "Used only to estimate delivery time.")}</span></div>'
                f'{btn("حفظ العنوان", "Save address", "btn btn-primary full")}')
    items = [("file-text", "فتح ملف", "Open file", "Ctrl O", True), ("user-plus", "دعوة عضو", "Invite member", "Ctrl I", False),
             ("settings", "الإعدادات", "Settings", "Ctrl ,", False), ("moon", "تبديل الوضع الداكن", "Toggle dark mode", "", False)]
    pitems = "".join(
        f'<div class="palette-item" role="option" aria-selected="{"true" if sel else "false"}">{ic(i, 18)}<span class="grow">{t(a, e)}</span>'
        + (f'<bdi dir="ltr">' + "".join(f"<kbd>{html.escape(k)}</kbd> " for k in keys.split()) + "</bdi>" if keys else "") + "</div>"
        for i, a, e, keys, sel in items)
    palette = mock("لوحة الأوامر", "Command palette", "Ctrl+K، بحث فوري، والأسهم تتنقل، والاختصارات LTR.", "Ctrl+K, instant search, arrows move, shortcuts stay LTR.",
                   f'<div class="palette"><div class="palette-input">{ic("search", 18)}{t("اكتب أمراً أو ابحث…", "Type a command or search…")}</div>'
                   f'<div role="listbox" aria-label="Commands">{pitems}</div></div>')
    notes = [("message-circle", "ريم ردّت على تعليقك", "Reem replied to your comment", "قبل 5 دقائق", "5 min ago", True),
             ("calendar", "اجتماع المراجعة بعد ساعة", "Review meeting in an hour", "10:00", "10:00", True),
             ("package", "شُحن طلبك", "Your order shipped", "أمس", "Yesterday", False)]
    nrows = "".join(
        f'<div class="list-row">{ic(i, 20)}<span class="grow">{t(a, e)}<small>{t(ta, te)}</small></span>'
        + ('<span class="unread" aria-label="unread"></span>' if unread else "") + "</div>" for i, a, e, ta, te, unread in notes)
    notifications = mock("الإشعارات", "Notifications", "غير المقروء بنقطة ونص، والأحدث أولاً.", "Unread gets a dot and a label, newest first.",
                         f'<div class="row" style="justify-content:space-between">{t("الإشعارات", "Notifications", "h3")}'
                         f'{btn("تعليم الكل كمقروء", "Mark all read", "btn btn-quiet")}</div><div class="list">{nrows}</div>')
    checkout = mock("الدفع", "Checkout", "المجموع النهائي قبل الزر، بلا رسوم مخفية، وزر واحد.", "Final total before the button, no hidden fees, one button.",
                    "".join(f'<div class="sum-row">{t(a, e)}<bdi class="num">{v}</bdi></div>' for a, e, v in [
                        ("المنتجات (2)", "Items (2)", "SAR 340.00"), ("الشحن", "Shipping", "SAR 25.00"), ("ضريبة القيمة المضافة 15%", "VAT 15%", "SAR 54.75")])
                    + f'<div class="sum-row total">{t("الإجمالي", "Total")}<bdi class="num">SAR 419.75</bdi></div>'
                    + f'<div class="banner">{ic("truck", 20)}{t("يصل الأحد 21 ديسمبر", "Arrives Sunday, Dec 21")}</div>'
                    + btn("ادفع SAR 419.75", "Pay SAR 419.75", "btn btn-primary full", "lock"))
    body = f'<div class="mock-grid">{login}{onboarding}{paywall}{settings}{table}{form}{palette}{notifications}{checkout}</div>'
    js = """
document.querySelectorAll('.switch').forEach(function (s) {
  s.addEventListener('click', function () { s.setAttribute('aria-checked', s.getAttribute('aria-checked') === 'true' ? 'false' : 'true'); });
});
"""
    return page("شاشات شائعة", "Common screens",
                "تسع شاشات تتكرر في كل منتج، بحالاتها الصعبة: خطأ في الحقل، سعر كامل، مجموع نهائي.",
                "Nine screens every product repeats, shown in their hard state: a field error, the full price, the final total.",
                body, PATTERN_CSS + SCREENS_CSS, js)


# ---------------------------------------------------------------------------------------------
# Landing-page shapes
# ---------------------------------------------------------------------------------------------
LANDING_CSS = """
.shapes { display: grid; gap: 16px; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); }
.shape { display: grid; gap: 10px; padding: 16px; border: 1px solid var(--line); border-radius: var(--r-lg); background: var(--surface); }
.wire { display: grid; gap: 6px; padding: 10px; border-radius: var(--r-md); background: var(--bg); aspect-ratio: 4 / 3; }
.wire i { display: block; border-radius: 4px; background: var(--surface-2); }
.wire i.a { background: var(--accent-soft); }
.wire i.t { block-size: 8px; } .wire i.h { block-size: 14px; inline-size: 70%; } .wire i.b { block-size: 10px; inline-size: 30%; background: var(--accent); }
.shape p { color: var(--muted); font-size: 14px; }
"""

LANDINGS = [
    ("نص وبجانبه المنتج الحي", "Split hero, live product", "لمنتج يُفهم من لقطة واحدة.", "For a product one screenshot explains.",
     "grid-template-columns:1fr 1fr", '<div style="display:grid;gap:6px;align-content:center"><i class="h"></i><i class="t"></i><i class="b"></i></div><i class="a"></i>'),
    ("المنتج أولاً", "Product first", "لقطة كبيرة فوق الطيّ، والعنوان تحتها.", "A large screenshot above the fold, headline under it.",
     "grid-template-rows:2fr auto auto", '<i class="a"></i><i class="h"></i><i class="b"></i>'),
    ("سلّم المشكلة والنتيجة", "Problem to outcome ladder", "ثلاث درجات: الألم، التحول، النتيجة بالأرقام.", "Three rungs: the pain, the change, the result in numbers.",
     "grid-template-rows:auto 1fr 1fr 1fr", '<i class="h"></i><i></i><i></i><i class="a"></i>'),
    ("رسالة بعمود واحد", "Single-column letter", "نص طويل من المؤسس؛ للمنتجات الجديدة التي تحتاج حجة.", "A founder’s long-form letter; for new categories that need an argument.",
     "grid-template-rows:auto repeat(5,auto) auto;padding-inline:22%", '<i class="h"></i><i class="t"></i><i class="t"></i><i class="t"></i><i class="t"></i><i class="t"></i><i class="b"></i>'),
    ("جرّبه في الصفحة", "Try it inline", "أداة صغيرة تعمل في البطل نفسه، بلا تسجيل.", "A small working tool in the hero itself, no sign-up.",
     "grid-template-rows:auto 2fr", '<i class="h"></i><i class="a" style="border:2px dashed var(--accent)"></i>'),
    ("شبكة الإثبات", "Proof grid", "مربعات بأحجام مختلفة، كل واحد بقياس حقيقي.", "Tiles of different sizes, each with a real measurement.",
     "grid-template-columns:2fr 1fr;grid-template-rows:1fr 1fr", '<i class="a" style="grid-row:span 2"></i><i></i><i></i>'),
    ("مقارنة مع الطريقة القديمة", "Old way vs. new way", "جدول من عمودين يبدأ به البطل.", "A two-column table opens the hero.",
     "grid-template-columns:1fr 1fr;grid-template-rows:auto repeat(4,1fr)", '<i class="h" style="grid-column:span 2"></i><i></i><i class="a"></i><i></i><i class="a"></i><i></i><i class="a"></i><i></i><i class="a"></i>'),
    ("مبدّل حالات الاستخدام", "Use-case switcher", "تبويب لكل جمهور، واللقطة تتبدل.", "A tab per audience; the screenshot changes with it.",
     "grid-template-rows:auto auto 2fr", '<i class="h"></i><div style="display:flex;gap:4px"><i class="b"></i><i class="t" style="inline-size:20%"></i><i class="t" style="inline-size:20%"></i></div><i class="a"></i>'),
    ("ثلاث خطوات", "Three steps", "كيف يعمل، أفقياً، وكل خطوة بلقطة.", "How it works, across, a screenshot per step.",
     "grid-template-rows:auto 1fr;grid-template-columns:repeat(3,1fr)", '<i class="h" style="grid-column:span 3"></i><i class="a"></i><i class="a"></i><i class="a"></i>'),
    ("جدار المعرض", "Gallery wall", "للقوالب والأعمال: المحتوى هو البطل.", "For templates and portfolios: the work is the hero.",
     "grid-template-columns:repeat(3,1fr);grid-template-rows:repeat(2,1fr)", '<i class="a"></i><i></i><i class="a"></i><i></i><i class="a"></i><i></i>'),
    ("السعر أولاً", "Pricing first", "لأداة سعرها واضح: البطاقات فوق الطيّ.", "For a tool with a clear price: plans above the fold.",
     "grid-template-rows:auto 2fr;grid-template-columns:repeat(3,1fr)", '<i class="h" style="grid-column:span 3"></i><i></i><i class="a"></i><i></i>'),
    ("بأسلوب التوثيق", "Docs-style", "لأدوات المطورين: مثال كود في البطل وشريط جانبي.", "For developer tools: a code sample in the hero and a sidebar.",
     "grid-template-columns:1fr 3fr", '<i></i><div style="display:grid;gap:6px;grid-template-rows:auto 1fr"><i class="h"></i><i class="a"></i></div>'),
]


def landing_page() -> str:
    cards = "".join(
        f'<article class="shape"><div class="wire" style="{style}" aria-hidden="true">{inner}</div>'
        f'{t(a, e, "strong")}{t(da, de, "p")}</article>'
        for a, e, da, de, style, inner in LANDINGS)
    return page("أشكال صفحات الهبوط", "Landing-page shapes",
                "اثنا عشر شكلاً أصلياً. اختر الشكل من نوع الحجة التي يحتاجها المنتج، لا من الموضة.",
                "Twelve original shapes. Pick the shape from the argument the product needs, not from fashion.",
                f'<div class="shapes">{cards}</div>', LANDING_CSS)


# ---------------------------------------------------------------------------------------------
# Device frames
# ---------------------------------------------------------------------------------------------
FRAMES_CSS = """
:root { --frame: #1B1C1F; --shadow: rgb(20 20 18 / .28); }
[data-theme="dark"] { --frame: #34363B; --shadow: rgb(0 0 0 / .55); }
.frames { display: flex; flex-wrap: wrap; gap: 28px; align-items: flex-start; }
.frame-cap { display: grid; gap: 8px; justify-items: center; }
.frame-cap span { color: var(--muted); font-size: 14px; }
.phone { position: relative; inline-size: 220px; aspect-ratio: 9 / 19.5; border-radius: 36px; padding: 9px;
  background: var(--frame); box-shadow: 0 18px 40px -18px var(--shadow); }
.phone .screen { block-size: 100%; border-radius: 28px; background: var(--bg); overflow: hidden; display: grid;
  grid-template-rows: 36px 1fr; }
.phone .island { justify-self: center; align-self: center; inline-size: 72px; block-size: 20px; border-radius: 999px; background: var(--frame); }
.phone.punch .island { inline-size: 12px; block-size: 12px; }
.phone.punch { border-radius: 28px; } .phone.punch .screen { border-radius: 20px; }
.screen-body { padding: 12px; display: grid; gap: 8px; align-content: start; }
.screen-body i { display: block; block-size: 10px; border-radius: 5px; background: var(--surface-2); }
.screen-body i.a { block-size: 64px; background: var(--accent-soft); }
.win { inline-size: 340px; border-radius: 12px; border: 1px solid var(--line); background: var(--surface); overflow: hidden;
  box-shadow: 0 16px 40px -20px var(--shadow); }
.win-bar { display: flex; align-items: center; gap: 8px; block-size: 36px; padding-inline: 12px; border-block-end: 1px solid var(--line);
  background: var(--surface-2); font-size: 13px; color: var(--muted); }
.lights { display: flex; gap: 6px; } .lights i { inline-size: 11px; block-size: 11px; border-radius: 50%; background: var(--line); }
.win.square { border-radius: 8px; } .win-bar .ctrls { margin-inline-start: auto; display: flex; gap: 14px; }
.win-bar .ctrls i { inline-size: 10px; block-size: 1px; background: var(--muted); }
.url { flex: 1; block-size: 22px; border-radius: 6px; background: var(--bg); display: flex; align-items: center; padding-inline: 8px; font-size: 12px; }
.win .screen-body { min-block-size: 180px; }
"""


def frames_page() -> str:
    body_lines = '<div class="screen-body"><i class="a"></i><i></i><i style="inline-size:70%"></i><i></i></div>'
    frames = [
        (f'<div class="phone"><div class="screen"><span class="island"></span>{body_lines}</div></div>', "هاتف بجزيرة علوية", "Phone, top island"),
        (f'<div class="phone punch"><div class="screen"><span class="island"></span>{body_lines}</div></div>', "هاتف بثقب كاميرا", "Phone, punch-hole"),
        (f'<div class="win"><div class="win-bar" dir="ltr"><span class="lights"><i></i><i></i><i></i></span>Window</div>{body_lines}</div>', "نافذة بأزرار يسار", "Window, controls on the left"),
        (f'<div class="win square"><div class="win-bar" dir="ltr">Window<span class="ctrls"><i></i><i></i><i></i></span></div>{body_lines}</div>', "نافذة بأزرار يمين", "Window, controls on the right"),
        (f'<div class="win"><div class="win-bar" dir="ltr"><span class="lights"><i></i><i></i><i></i></span><span class="url">example.com</span></div>{body_lines}</div>', "متصفح", "Browser"),
    ]
    cells = "".join(f'<figure class="frame-cap" style="margin:0">{f}{t(a, e)}</figure>' for f, a, e in frames)
    note = t("إطارات عامة بـ CSS فقط، بلا شعارات أو أشكال أجهزة محمية. أزرار النوافذ تبقى بترتيب نظامها حتى في الواجهة العربية.",
             "Generic CSS-only frames, with no logos or protected device shapes. Window controls keep their OS order even in an Arabic UI.", "p", "fine")
    return page("إطارات الأجهزة", "Device frames",
                "لعرض الشاشات في العروض وصفحات الهبوط وصور المتجر.",
                "For presenting screens in decks, landing pages and store shots.",
                f'<div class="frames">{cells}</div><div style="margin-block-start:18px">{note}</div>', FRAMES_CSS)


# ---------------------------------------------------------------------------------------------
# Store screenshot template (1320 x 2868)
# ---------------------------------------------------------------------------------------------
STORE_CSS = """
:root { --frame: #1B1C1F; }
[data-theme="dark"] { --frame: #34363B; }
.shots { display: flex; flex-wrap: wrap; gap: 24px; }
.shot-box { inline-size: 330px; block-size: 717px; overflow: hidden; border-radius: 18px; border: 1px solid var(--line); }
.shot { inline-size: 1320px; block-size: 2868px; transform: scale(.25); transform-origin: top left; background: var(--accent);
  color: var(--accent-ink); display: grid; grid-template-rows: auto 1fr; padding: 150px 110px 0; gap: 90px; }
html[dir="rtl"] .shot { transform-origin: top right; }
.shot h2 { font-size: 112px; line-height: 1.15; font-weight: 800; }
.shot p { font-size: 54px; line-height: 1.4; opacity: .9; margin-block-start: 30px; }
.shot .device-big { justify-self: center; inline-size: 980px; border-radius: 120px 120px 0 0; background: var(--frame);
  padding: 30px 30px 0; }
.shot .device-big .scr { block-size: 100%; min-block-size: 1700px; border-radius: 92px 92px 0 0; background: var(--bg); padding: 90px 60px;
  display: grid; gap: 40px; align-content: start; }
.shot .device-big i { display: block; block-size: 40px; border-radius: 20px; background: var(--surface-2); }
.shot .device-big i.a { block-size: 420px; border-radius: 48px; background: var(--accent-soft); }
body.export .hero, body.export .sub-strip-shell, body.export .topbar, body.export .foot, body.export .spec, body.export .toast { display: none; }
body.export main.wrap { border: 0; min-height: 0; padding: 0; max-width: none; }
body.export .content-body { padding: 0; }
body.export .shot-box { inline-size: 1320px; block-size: 2868px; border: 0; border-radius: 0; }
body.export .shot { transform: none; }
body.export .shot-box:not(.pick) { display: none; }
body.export .shots { gap: 0; }
body.export .wrap { max-width: none; padding: 0; }
.spec { margin-block-start: 18px; }
"""


def store_page() -> str:
    def shot(lang: str, d: str, title: str, sub: str) -> str:
        return (f'<div class="shot-box"><div class="shot" lang="{lang}" dir="{d}"><div><h2>{html.escape(title)}</h2>'
                f'<p>{html.escape(sub)}</p></div><div class="device-big"><div class="scr"><i class="a"></i><i></i>'
                f'<i style="inline-size:70%"></i><i></i><i style="inline-size:55%"></i></div></div></div></div>')
    shots = (shot("ar", "rtl", "كل مواعيدك في مكان واحد", "ذكّرني قبل الموعد بساعة")
             + shot("en", "ltr", "All your appointments in one place", "Get a reminder an hour before"))
    spec = t("المقاس 1320×2868 (iPhone 6.9 بوصة). سطر عنوان واحد بخط 110px تقريباً، وفائدة واحدة لكل لقطة، "
             "واللقطة العربية تُكتب من اليمين وليست ترجمة فوق تصميم إنجليزي. للتصدير بالمقاس الكامل أضف ?export=ar أو ?export=en إلى الرابط وصوّر الصفحة.",
             "1320×2868 (6.9-inch iPhone). One headline at about 110px, one benefit per shot, and the Arabic shot is laid out "
             "right-to-left rather than translated over an English layout. For a full-size export add ?export=ar or ?export=en to the URL and capture the page.",
             "p", "fine spec")
    js = """
var m = /[?&]export(?:=(ar|en))?/.exec(location.search);
if (m) {
  document.body.classList.add('export');
  var box = document.querySelector('.shot[lang="' + (m[1] || 'ar') + '"]').parentNode;
  box.classList.add('pick');
}
"""
    return page("قالب لقطات المتجر", "Store screenshot template",
                "لقطة بالمقاس الحقيقي، عربية وإنجليزية، من رموز التصميم نفسها.",
                "A true-size shot in Arabic and English, built from the same design tokens.",
                f'<div class="shots">{shots}</div>{spec}', STORE_CSS, js)


# ---------------------------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------------------------
CHART_CSS = """
:root { --c-1: #0072B2; --c-2: #E69F00; --c-3: #009E73; --c-4: #CC79A7; --c-5: #56B4E9; --c-6: #D55E00; --c-7: #F0E442; }
[data-theme="dark"] { --c-1: #56B4E9; --c-5: #9AD3F5; }
.charts { display: grid; gap: 20px; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); }
.bars { display: grid; gap: 10px; }
.bar-row { display: grid; grid-template-columns: 110px 1fr 70px; gap: 10px; align-items: center; font-size: 14px; }
.bar-track { block-size: 14px; border-radius: 4px; background: var(--surface-2); }
.bar { block-size: 100%; border-radius: 4px; background: var(--c-1); }
.bar-row .n { text-align: end; font-variant-numeric: tabular-nums; font-weight: 600; }
.swatches { display: grid; gap: 8px; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); }
.sw { display: flex; gap: 10px; align-items: center; font-size: 13px; }
.sw i { inline-size: 28px; block-size: 28px; border-radius: 8px; flex: none; }
svg.line text { fill: var(--muted); font-size: 11px; font-family: var(--font-ui); }
svg.line .grid { stroke: var(--line); }
svg.line .s1 { stroke: var(--c-1); } svg.line .s2 { stroke: var(--c-2); } svg.line .s3 { stroke: var(--c-3); }
svg.line .l1 { fill: var(--c-1); } svg.line .l2 { fill: var(--c-2); } svg.line .l3 { fill: var(--c-3); }
svg.line path { fill: none; stroke-width: 2.5; stroke-linecap: round; stroke-linejoin: round; }
.rules { display: grid; gap: 6px; padding-inline-start: 18px; margin: 0; color: var(--muted); font-size: 14px; }
"""


def charts_page() -> str:
    bars = [("الرياض", "Riyadh", 4820), ("جدة", "Jeddah", 3910), ("الدمام", "Dammam", 2240), ("مكة", "Makkah", 1980), ("المدينة", "Madinah", 1460)]
    top = bars[0][2]
    bar_rows = "".join(
        f'<div class="bar-row">{t(a, e)}<div class="bar-track"><div class="bar" style="inline-size:{v / top * 100:.1f}%"></div></div>'
        f'<span class="n"><bdi>{v:,}</bdi></span></div>' for a, e, v in bars)
    series = [("s1", "l1", [42, 48, 46, 55, 61, 66], "Web"), ("s2", "l2", [30, 31, 36, 35, 41, 44], "iOS"), ("s3", "l3", [18, 22, 21, 27, 26, 33], "Android")]
    W, H, L, R, T, B = 340, 190, 34, 70, 12, 26
    def x(i): return L + i * (W - L - R) / 5
    def y(v): return T + (1 - v / 80) * (H - T - B)
    grid = "".join(f'<line class="grid" x1="{L}" x2="{W - R}" y1="{y(v):.1f}" y2="{y(v):.1f}"/><text x="{L - 6}" y="{y(v) + 4:.1f}" text-anchor="end">{v}</text>' for v in (0, 20, 40, 60, 80))
    months = "".join(f'<text x="{x(i):.1f}" y="{H - 8}" text-anchor="middle">{m}</text>' for i, m in enumerate(["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]))
    paths = "".join(
        f'<path class="{cls}" d="M' + " L".join(f"{x(i):.1f} {y(v):.1f}" for i, v in enumerate(vals)) + '"/>'
        f'<text class="{lab}" x="{x(5) + 6:.1f}" y="{y(vals[-1]) + 4:.1f}">{name} {vals[-1]}k</text>'
        for cls, lab, vals, name in series)
    line_svg = (f'<svg class="line" viewBox="0 0 {W} {H}" role="img" aria-label="Monthly active users by platform, July to December, thousands" dir="ltr">'
                f'{grid}{months}{paths}</svg>')
    swatches = "".join(f'<div class="sw"><i style="background:var(--c-{i})"></i><span class="mono">--c-{i}</span></div>' for i in range(1, 8))
    rules = "".join(f"<li>{t(a, e)}</li>" for a, e in [
        ("محور القيم يبدأ من الصفر في الأعمدة.", "Bar axes start at zero."),
        ("أسماء السلاسل على الخط نفسه بدل مفتاح منفصل.", "Label series on the line itself instead of a separate legend."),
        ("أكثر من 4 شرائح؟ استخدم أعمدة أفقية لا دائرة.", "More than 4 slices? Use horizontal bars, not a pie."),
        ("أرقام جدولية ومحاذاة النهاية في كل قيمة.", "Tabular figures and end alignment for every value."),
        ("ألوان Okabe–Ito تفرّق عند عمى الألوان؛ لا تعتمد على اللون وحده.", "Okabe–Ito colours stay distinct for colour-blind readers; never rely on colour alone."),
        ("في العربية: محور القيم على جهة البداية، واتجاه زمني واحد في المنتج كله.", "In Arabic: value axis on the start side, one time direction across the product.")])
    body = (f'<div class="charts">'
            f'<article class="mock">{t("الطلبات حسب المدينة", "Orders by city", "strong")}<div class="bars">{bar_rows}</div></article>'
            f'<article class="mock">{t("المستخدمون النشطون شهرياً (بالآلاف)", "Monthly active users (thousands)", "strong")}{line_svg}</article>'
            f'<article class="mock">{t("لوحة ألوان آمنة لعمى الألوان", "Colour-blind-safe palette", "strong")}<div class="swatches">{swatches}</div></article>'
            f'<article class="mock">{t("قواعد", "Rules", "strong")}<ul class="rules">{rules}</ul></article></div>')
    return page("الرسوم البيانية", "Charts",
                "أعمدة تبدأ من الصفر، تسميات مباشرة، وألوان تبقى مفهومة لكل العيون.",
                "Bars from zero, direct labels, and colours that stay readable for every eye.",
                body, PATTERN_CSS + CHART_CSS)


# ---------------------------------------------------------------------------------------------
# Desktop patterns
# ---------------------------------------------------------------------------------------------
DESKTOP_CSS = """
:root { --shadow: rgb(20 20 18 / .22); }
[data-theme="dark"] { --shadow: rgb(0 0 0 / .55); }
/* dc-ignore DC-012: desktop pointer density; rows and toolbar buttons are 28-32px on purpose (references/05 §4) */
.app-win { border: 1px solid var(--line); border-radius: 12px; overflow: hidden; background: var(--surface);
  display: grid; grid-template-rows: 38px 1fr 26px; min-block-size: 440px; }
.app-bar { display: flex; align-items: center; gap: 8px; padding-inline: 12px; background: var(--surface-2);
  border-block-end: 1px solid var(--line); font-size: 13px; }
.tool { display: inline-grid; place-items: center; inline-size: 30px; height: 30px; border: 0; border-radius: 6px;
  background: none; color: var(--muted); cursor: pointer; }
.app-main { display: grid; grid-template-columns: 220px 1fr; min-block-size: 0; }
.side { border-inline-end: 1px solid var(--line); padding: 8px; display: grid; gap: 2px; align-content: start; background: var(--bg); }
.side-item { display: flex; align-items: center; gap: 8px; height: 30px; padding-inline: 8px; border-radius: 6px;
  border: 0; background: none; color: var(--ink); font: inherit; font-size: 13px; cursor: pointer; text-align: start; }
.side-item[aria-current="page"] { background: var(--accent-soft); color: var(--accent-text); }
.side-head { font-size: 12px; color: var(--muted); padding: 10px 8px 4px; font-weight: 600; }
.rows { position: relative; font-size: 13px; }
.drow { display: grid; grid-template-columns: 1fr 120px 90px; gap: 10px; align-items: center; height: 30px; padding-inline: 12px;
  border-block-end: 1px solid var(--line); }
.drow.head { color: var(--muted); font-weight: 600; background: var(--surface-2); }
.drow.sel { background: var(--accent-soft); color: var(--accent-text); }
.drow .n { text-align: end; font-variant-numeric: tabular-nums; }
.menu { position: absolute; inset-block-start: 96px; inset-inline-start: 180px; inline-size: 210px; padding: 4px;
  border: 1px solid var(--line); border-radius: 8px; background: var(--surface); box-shadow: 0 12px 30px -12px var(--shadow); }
.menu-item { display: flex; align-items: center; gap: 8px; height: 28px; padding-inline: 8px; border-radius: 5px; font-size: 13px; }
.menu-item .grow { flex: 1; } .menu-item.danger { color: var(--danger); }
.menu hr { border: 0; border-block-start: 1px solid var(--line); margin: 4px 6px; }
.status { display: flex; align-items: center; gap: 14px; padding-inline: 12px; font-size: 12px; color: var(--muted);
  border-block-start: 1px solid var(--line); background: var(--surface-2); }
"""


def desktop_page() -> str:
    cur_attr = ' aria-current="page"'
    side = (f'<div class="side-head">{t("المكتبة", "Library")}</div>'
            + "".join(f'<button type="button" class="side-item"{cur_attr if cur else ""}>{ic(i, 16)}{t(a, e)}</button>'
                      for i, a, e, cur in [("inbox", "الوارد", "Inbox", True), ("star", "المميز", "Starred", False),
                                           ("folder", "المشاريع", "Projects", False), ("trash", "المحذوفات", "Trash", False)]))
    rows = [("تقرير الربع الرابع.pdf", "Q4 report.pdf", "2.4 MB", "Dec 12", False), ("عقد المورد.docx", "Supplier contract.docx", "180 KB", "Dec 11", True),
            ("صور المنتج", "Product photos", "48 MB", "Dec 09", False), ("الميزانية 2027.xlsx", "Budget 2027.xlsx", "96 KB", "Dec 02", False)]
    drows = (f'<div class="drow head">{t("الاسم", "Name")}<span class="n">{t("الحجم", "Size")}</span><span class="n">{t("التاريخ", "Date")}</span></div>'
             + "".join(f'<div class="drow{" sel" if sel else ""}">{t(a, e)}<span class="n"><bdi>{s}</bdi></span><span class="n"><bdi>{d}</bdi></span></div>'
                       for a, e, s, d, sel in rows))
    menu = ('<div class="menu" role="menu">'
            + "".join(f'<div class="menu-item" role="menuitem">{ic(i, 16)}<span class="grow">{t(a, e)}</span><kbd dir="ltr">{k}</kbd></div>'
                      for i, a, e, k in [("pencil", "إعادة تسمية", "Rename", "F2"), ("copy", "تكرار", "Duplicate", "Ctrl D")])
            + f'<hr><div class="menu-item danger" role="menuitem">{ic("trash", 16)}<span class="grow">{t("حذف", "Delete")}</span><kbd dir="ltr">Del</kbd></div></div>')
    win = (f'<div class="app-win"><div class="app-bar">{ic("panel-left", 16)}<strong>{t("الملفات", "Files")}</strong><span class="spacer"></span>'
           + "".join(f'<button type="button" class="tool" aria-label="{lab}">{ic(i, 16)}</button>' for i, lab in [("search", "Search"), ("upload", "Upload"), ("settings", "Settings")])
           + f'</div><div class="app-main"><nav class="side" aria-label="Sidebar">{side}</nav><div class="rows">{drows}{menu}</div></div>'
           f'<div class="status">{t("4 عناصر", "4 items")}<span>{t("عنصر واحد محدد", "1 selected")}</span><span class="spacer"></span>{t("متزامن", "Synced")}</div></div>')
    notes = t("كثافة سطح المكتب: صفوف 28–32px، شريط حالة غير معطّل، قائمة سياقية بفواصل، والحذف آخرها بلون الخطر. "
              "مع المؤشر الدقيق تكفي 28px، لكن ارجع إلى 44px على الشاشات اللمسية.",
              "Desktop density: 28–32px rows, a status bar that never blocks, a context menu with dividers and delete last in the danger colour. "
              "28px is fine with a precise pointer; go back to 44px on touch screens.", "p", "fine")
    return page("أنماط سطح المكتب", "Desktop patterns",
                "نافذة بشريط جانبي وقائمة سياقية وشريط حالة، بكثافة المؤشر لا اللمس.",
                "A window with a sidebar, context menu and status bar, at pointer density rather than touch.",
                f'{win}<div style="margin-block-start:14px">{notes}</div>', DESKTOP_CSS)


# ---------------------------------------------------------------------------------------------
# TV
# ---------------------------------------------------------------------------------------------
TV_CSS = """
:root { --tv-bg: #101216; --tv-card: #1E2229; --tv-ink: #F2F3F5; --tv-muted: #C2C7D0; --tv-glow: rgb(255 255 255 / .22); }
.tv { aspect-ratio: 16 / 9; inline-size: 100%; max-inline-size: 960px; border-radius: 14px; overflow: hidden;
  background: var(--tv-bg); color: var(--tv-ink); display: grid; grid-template-columns: 64px 1fr;
  padding-block: 2.8%; padding-inline: 2.5%; gap: 2.5%; border: 6px solid var(--line); }
.tv-nav { display: grid; align-content: center; gap: 10px; }
.tv-nav button, .tv-card { border: 0; font: inherit; color: inherit; cursor: pointer; }
.tv-nav button { inline-size: 48px; height: 48px; border-radius: 12px; display: grid; place-items: center;
  background: none; color: var(--tv-muted); }
.tv-nav button[aria-current="page"] { color: var(--tv-ink); background: var(--tv-card); }
.tv-body { display: grid; align-content: start; gap: 14px; min-inline-size: 0; }
.tv-head { font-size: 22px; font-weight: 700; margin: 4px 0 0; }
.tv-row h2 { font-size: 15px; font-weight: 600; color: var(--tv-muted); margin: 0 0 8px; }
.tv-cards { display: flex; gap: 14px; overflow: hidden; padding: 8px 4px; }
.tv-card { flex: 0 0 22%; aspect-ratio: 16 / 9; min-height: 48px; border-radius: 10px; background: var(--tv-card);
  display: flex; align-items: flex-end; padding: 10px; font-size: 14px; font-weight: 600; text-align: start;
  transition: transform .2s cubic-bezier(.16,1,.3,1), box-shadow .2s; }
.tv-card .art { font-size: 26px; font-weight: 800; color: var(--tv-muted); margin-inline-end: auto; align-self: flex-start; }
.tv button:focus { outline: none; }
.tv button:focus-visible, .tv .tv-card:focus { outline: 3px solid var(--tv-ink); outline-offset: 3px;
  box-shadow: 0 0 0 8px var(--tv-glow); }
.tv .tv-card:focus { transform: scale(1.05); }
.tv-keys { display: flex; flex-wrap: wrap; gap: 8px; margin-block-start: 12px; color: var(--muted); font-size: 13px; }
.tv-keys kbd { border: 1px solid var(--line); border-radius: 6px; padding: 1px 6px; font-family: var(--font-mono); }
@media (prefers-reduced-motion: reduce) { .tv-card { transition: none; } .tv .tv-card:focus { transform: none; } }
"""


def tv_page() -> str:
    cur_attr = ' aria-current="page"'
    nav = "".join(f'<button type="button" aria-label="{lab}" data-nav="{i}"{cur_attr if i == 0 else ""}>{ic(name, 22)}</button>'
                  for i, (name, lab) in enumerate([("house", "Home"), ("search", "Search"), ("star", "Saved"),
                                                   ("user", "Profile"), ("settings", "Settings")]))
    rows = [("تابع المشاهدة", "Continue watching", [("رحلة الشمال", "North trip"), ("مطبخ البيت", "Home kitchen"),
                                                        ("سوق قديم", "Old market"), ("بحر هادئ", "Quiet sea")]),
            ("جديد هذا الأسبوع", "New this week", [("الطريق الطويل", "The long road"), ("ورشة الخشب", "Wood workshop"),
                                                   ("مدن الليل", "Night cities"), ("حديقة السطح", "Roof garden")])]
    body = ""
    for r, (ar, en, cards) in enumerate(rows):
        btns = "".join(f'<button type="button" class="tv-card" tabindex="-1" data-r="{r}" data-c="{c}">'
                       f'<span class="art" aria-hidden="true">{c + 1}</span>{t(a, e)}</button>'
                       for c, (a, e) in enumerate(cards))
        body += f'<section class="tv-row">{t(ar, en, "h2")}<div class="tv-cards">{btns}</div></section>'
    screen = (f'<div class="tv" id="tv"><nav class="tv-nav" aria-label="Main">{nav}</nav>'
              f'<div class="tv-body">{t("مساء الخير", "Good evening", "p", "tv-head")}{body}</div></div>')
    keys = ('<div class="tv-keys">' + t("انقر على بطاقة ثم استخدم الأسهم:", "Click a card, then use the arrow keys:", "span")
            + '<kbd>←</kbd><kbd>→</kbd><kbd>↑</kbd><kbd>↓</kbd></div>')
    notes = t("قواعد التلفاز: عنصر واحد مركّز دائماً، تكبير بنحو 1.05 مع إطار وتوهج وليس اللون وحده، هامش آمن 5% "
              "(نحو 48dp جانباً و27dp أعلى وأسفل على لوحة 960×540dp)، صفوف أفقية، والرجوع يعيدك حيث كنت. "
              "التفاصيل في references/10-platform-conventions.md.",
              "TV rules: exactly one focused element, a scale of about 1.05 with an outline and glow rather than colour alone, "
              "a 5% safe margin (about 48dp sides and 27dp top and bottom on the 960×540dp canvas), horizontal rows, "
              "and Back returns you to where you were. Details in references/10-platform-conventions.md.", "p", "fine")
    js = """
(function () {
  var tv = document.getElementById('tv');
  var cards = function (r) { return tv.querySelectorAll('.tv-card[data-r="' + r + '"]'); };
  var navs = tv.querySelectorAll('[data-nav]');
  var last = { r: 0, c: 0 };
  tv.addEventListener('keydown', function (e) {
    var el = document.activeElement, rtl = (tv.closest('[dir]') || document.documentElement).getAttribute('dir') === 'rtl';
    var fwd = rtl ? 'ArrowLeft' : 'ArrowRight', back = rtl ? 'ArrowRight' : 'ArrowLeft';
    if (['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].indexOf(e.key) < 0) return;
    e.preventDefault();
    if (el.hasAttribute('data-nav')) {
      var i = +el.getAttribute('data-nav');
      if (e.key === 'ArrowDown' && navs[i + 1]) navs[i + 1].focus();
      else if (e.key === 'ArrowUp' && navs[i - 1]) navs[i - 1].focus();
      else if (e.key === fwd) cards(last.r)[last.c].focus();
      return;
    }
    var r = +el.getAttribute('data-r'), c = +el.getAttribute('data-c');
    if (e.key === fwd && cards(r)[c + 1]) c += 1;
    else if (e.key === back) { if (c === 0) { navs[0].focus(); return; } c -= 1; }
    else if (e.key === 'ArrowDown' && cards(r + 1).length) r += 1;
    else if (e.key === 'ArrowUp' && r > 0) r -= 1;
    c = Math.min(c, cards(r).length - 1);
    last = { r: r, c: c };
    cards(r)[c].focus();
  });
  cards(0)[0].tabIndex = 0;
})();
"""
    return page("أنماط التلفاز", "TV patterns",
                "شاشة تلفاز تُقاد بالأسهم: تركيز واحد واضح وصفوف أفقية وهامش آمن.",
                "A TV screen driven by arrow keys: one clear focus, horizontal rows and a safe margin.",
                f'{screen}{keys}<div style="margin-block-start:14px">{notes}</div>', TV_CSS, js)


# ---------------------------------------------------------------------------------------------
# Native overlays: dialog, popover, details. Built by the browser, so focus, Escape and
# the top layer come for free; the only script is a fallback for invoker commands.
# ---------------------------------------------------------------------------------------------
OVERLAY_CSS = """
.ov-dialog { inline-size: min(420px, calc(100vw - 32px)); padding: 24px; border: 1px solid var(--line);
  border-radius: var(--r-lg); background: var(--surface); color: var(--ink);
  box-shadow: 0 24px 64px -24px color-mix(in srgb, var(--ink) 40%, transparent);
  opacity: 0; transform: translateY(8px) scale(.98);
  transition: opacity .2s var(--ease), transform .2s var(--ease), overlay .2s allow-discrete, display .2s allow-discrete; }
.ov-dialog[open] { opacity: 1; transform: none; }
@starting-style { .ov-dialog[open] { opacity: 0; transform: translateY(8px) scale(.98); } }
.ov-dialog::backdrop { background: color-mix(in srgb, var(--ink) 45%, transparent); }
.ov-dialog form { display: grid; gap: 12px; }
.ov-dialog p { color: var(--muted); }
.ov-sheet { position: fixed; inset-block: 0; inset-inline: auto 0; margin: 0; block-size: 100dvh; max-block-size: none;
  inline-size: min(380px, 92vw); padding: 24px; border: 0; border-inline-start: 1px solid var(--line);
  background: var(--surface); color: var(--ink); transform: translateX(calc(100% * var(--dir)));
  transition: transform .25s var(--ease), overlay .25s allow-discrete, display .25s allow-discrete; }
.ov-sheet[open] { transform: none; }
@starting-style { .ov-sheet[open] { transform: translateX(calc(100% * var(--dir))); } }
.ov-sheet::backdrop { background: color-mix(in srgb, var(--ink) 30%, transparent); }
.ov-sheet form { display: grid; gap: 14px; }
.ov-menu { margin: 0; padding: 4px; inline-size: 220px; border: 1px solid var(--line); border-radius: var(--r-md);
  background: var(--surface); color: var(--ink); box-shadow: 0 12px 32px -12px color-mix(in srgb, var(--ink) 35%, transparent);
  inset: auto; position: fixed; inset-block-start: 30%; inset-inline-start: 50%; translate: calc(-50% * var(--dir)) 0; }
@supports (position-anchor: --a) {
  .ov-menu { position-anchor: --row-actions; position-area: block-end span-inline-start; translate: none;
    inset: auto; margin-block-start: 6px; position-try-fallbacks: flip-block; }
  #rowActions { anchor-name: --row-actions; }
}
.ov-menu button { display: flex; align-items: center; gap: 10px; inline-size: 100%; min-height: 44px; padding-inline: 10px;
  border: 0; border-radius: var(--r-sm); background: transparent; color: inherit; font: inherit; font-size: 15px;
  text-align: start; cursor: pointer; }
.ov-menu button.danger { color: var(--danger); }
.ov-menu hr { border: 0; border-block-start: 1px solid var(--line); margin: 4px 6px; }
@media (hover: hover) and (pointer: fine) { .ov-menu button:hover { background: var(--surface-2); } }
.faq { display: grid; gap: 8px; }
.faq details { border: 1px solid var(--line); border-radius: var(--r-md); background: var(--bg); }
.faq summary { display: flex; align-items: center; justify-content: space-between; gap: 10px; min-height: 48px;
  padding-inline: 14px; font-weight: 600; cursor: pointer; list-style: none; }
.faq summary::-webkit-details-marker { display: none; }
.faq summary .icon { transition: transform .2s var(--ease); }
.faq details[open] summary .icon { transform: rotate(180deg); }
.faq details p { padding: 0 14px 14px; color: var(--muted); }
.code-note { font-family: var(--font-mono); font-size: 13px; color: var(--muted); direction: ltr; text-align: start; }
@media (prefers-reduced-motion: reduce) { .ov-dialog, .ov-sheet { transition: none; transform: none; } }
"""

OVERLAY_JS = """
(function () {
  // Invoker commands (command / commandfor) arrived in every engine in December 2025.
  // Older browsers get the same behaviour from this short fallback.
  if ('command' in HTMLButtonElement.prototype) return;
  document.addEventListener('click', function (e) {
    var b = e.target.closest('button[commandfor]');
    if (!b) return;
    var d = document.getElementById(b.getAttribute('commandfor'));
    var c = b.getAttribute('command');
    if (!d) return;
    if (c === 'show-modal' && d.showModal) d.showModal();
    if (c === 'close' && d.close) d.close();
  });
})();
(function () {
  // closedby="any" (click outside closes) is not in every engine yet; a backdrop click lands on the dialog itself.
  document.querySelectorAll('dialog[closedby="any"]').forEach(function (d) {
    if ('closedBy' in d) return;
    d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
  });
})();
"""


def overlays_page() -> str:
    open_confirm = 'commandfor="confirmDel" command="show-modal"'
    open_filters = 'commandfor="filters" command="show-modal"'
    confirm = mock("نافذة تأكيد", "Confirm dialog", "زر الأمان يأخذ التركيز أولاً، وEscape يغلق، والتركيز يعود للزر الذي فتحها.",
                   "The safe button gets focus first, Escape closes, and focus returns to the button that opened it.",
                   f'<div class="row">{btn("حذف المشروع", "Delete project", "btn btn-danger", "trash", open_confirm)}</div>'
                   '<p class="code-note">&lt;dialog&gt; + command="show-modal"</p>'
                   '<dialog class="ov-dialog" id="confirmDel" closedby="any" aria-labelledby="confirmTitle">'
                   '<form method="dialog">'
                   + t("حذف «تقرير الربع الثالث»؟", "Delete “Q3 report”?", "h2", extra='id="confirmTitle"')
                   + t("سيُحذف المشروع و14 ملفاً بداخله. لا يمكن التراجع.", "The project and its 14 files will be deleted. This can’t be undone.", "p")
                   + '<div class="row end">'
                   + f'<button class="btn" value="cancel" autofocus>{t("إلغاء", "Cancel")}</button>'
                   + f'<button class="btn btn-danger" value="delete">{ic("trash", 18)}{t("حذف", "Delete")}</button>'
                   + '</div></form></dialog>')
    menu = mock("قائمة منبثقة", "Popover menu", "تفتح فوق كل شيء دون z-index، وتغلق بالنقر خارجها أو Escape، وتلتصق بزرها حيث يدعم المتصفح.",
                "Opens above everything with no z-index, closes on outside click or Escape, and sticks to its button where supported.",
                '<div class="list">'
                + "".join(f'<div class="list-row">{ic(i, 20)}<span class="grow">{t(a, e)}<small>{t(sa, se)}</small></span>'
                          + (f'<button type="button" class="btn icon-btn" id="rowActions" popovertarget="rowMenu" data-ar-label="إجراءات" data-en-label="Actions" aria-label="إجراءات">{ic("ellipsis", 20)}</button>' if n == 0 else "")
                          + '</div>'
                          for n, (i, a, e, sa, se) in enumerate([("file-text", "عقد المورد", "Supplier contract", "عُدّل اليوم", "Edited today"),
                                                                ("file", "ملاحظات الاجتماع", "Meeting notes", "عُدّل أمس", "Edited yesterday")]))
                + '</div><p class="code-note">popover + popovertarget + position-anchor</p>'
                '<div class="ov-menu" id="rowMenu" popover>'
                + "".join(f'<button type="button" popovertarget="rowMenu" popovertargetaction="hide">{ic(i, 18)}{t(a, e)}</button>'
                          for i, a, e in [("pencil", "إعادة تسمية", "Rename"), ("copy", "نسخ", "Duplicate"), ("share-2", "مشاركة", "Share")])
                + f'<hr><button type="button" class="danger" popovertarget="rowMenu" popovertargetaction="hide">{ic("trash", 18)}{t("حذف", "Delete")}</button></div>')
    sheet = mock("لوحة جانبية", "Side sheet", "نافذة من الحافة لعوامل التصفية: تدخل من بداية السطر في الاتجاهين وتُطفأ حركتها عند طلب تقليل الحركة.",
                 "A dialog from the edge for filters: it enters from the inline end in both directions, and its motion stops when reduced motion is asked for.",
                 f'<div class="row">{btn("عوامل التصفية", "Filters", "btn", "sliders-horizontal", open_filters)}</div>'
                 '<p class="code-note">&lt;dialog&gt; + @starting-style</p>'
                 '<dialog class="ov-sheet" id="filters" closedby="any" aria-labelledby="filtersTitle"><form method="dialog">'
                 + t("عوامل التصفية", "Filters", "h2", extra='id="filtersTitle"')
                 + '<div class="plans">'
                 + "".join(f'<label class="plan"><input type="checkbox"{" checked" if n == 0 else ""}><span class="grow">{t(a, e)}</span></label>'
                           for n, (a, e) in enumerate([("مدفوعة", "Paid"), ("بانتظار الدفع", "Pending"), ("متأخرة", "Overdue")]))
                 + '</div><div class="row end">'
                 + f'<button class="btn" value="reset">{t("مسح", "Clear")}</button>'
                 + f'<button class="btn btn-primary" value="apply">{t("عرض 18 فاتورة", "Show 18 invoices")}</button>'
                 + '</div></form></dialog>')
    faq = mock("أسئلة قابلة للطي", "Accordion", "عناصر details بنفس الاسم: يفتح واحد فقط، وتعمل بلوحة المفاتيح والبحث داخل الصفحة.",
               "details elements that share a name: one opens at a time, and they work with the keyboard and find-in-page.",
               '<div class="faq">'
               + "".join(f'<details name="faq"{" open" if n == 0 else ""}><summary>{t(q, qe)}{ic("chevron-down", 18)}</summary>{t(a, ae, "p")}</details>'
                         for n, (q, qe, a, ae) in enumerate([
                             ("هل يمكنني تغيير الباقة لاحقاً؟", "Can I change plans later?", "نعم، ويُحسب الفرق عن الأيام المتبقية فقط.", "Yes. You only pay the difference for the days left."),
                             ("أين تُحفظ بياناتي؟", "Where is my data stored?", "في مراكز بيانات داخل المنطقة التي تختارها عند التسجيل.", "In data centres inside the region you pick at sign-up."),
                             ("هل توجد فترة تجربة؟", "Is there a trial?", "14 يوماً بكل الميزات، دون بطاقة.", "14 days with every feature, no card needed.")]))
               + '</div><p class="code-note">&lt;details name="…"&gt;</p>')
    notes = ('<div class="card" style="margin-block-start:20px">'
             + t("متى تستخدم ماذا", "Which one when", "h2")
             + '<ul class="muted">'
             + "".join(f'<li>{t(a, e)}</li>' for a, e in [
                 ("dialog مع showModal: عندما يجب أن يتوقف المستخدم ويقرر. الصفحة خلفها تصبح غير تفاعلية تلقائياً.",
                  "dialog with showModal: when the user has to stop and decide. The page behind becomes inert on its own."),
                 ("popover: قوائم وتلميحات واختيارات تُغلق بالنقر خارجها. لا يحبس التركيز.",
                  "popover: menus, hints and pickers that close on an outside click. It does not trap focus."),
                 ("details: محتوى يُطوى داخل الصفحة. ليس نافذة.", "details: content that folds inside the page. Not an overlay."),
                 ("الإشعار المؤقت ليس popover: منطقة role=status لا تأخذ التركيز.", "A toast is not a popover: a role=status region that never takes focus.")])
             + '</ul></div>')
    body = f'<div class="mock-grid">{confirm}{menu}{sheet}{faq}</div>{notes}'
    return page("النوافذ الأصلية", "Native overlays",
                "نوافذ وقوائم ولوحات يبنيها المتصفح: التركيز وEscape والطبقة العليا مجاناً، دون مكتبة.",
                "Dialogs, menus and sheets the browser builds: focus, Escape and the top layer for free, with no library.",
                body, PATTERN_CSS + OVERLAY_CSS, OVERLAY_JS)


PATTERN_PAGES = [
    ("states.html", "layout-grid", "حالات الشاشة", "Screen states", "فارغ، خطأ، بلا اتصال، تحميل، نجاح، إذن.", "Empty, error, offline, loading, success, permission.", states_page),
    ("screens.html", "smartphone", "شاشات شائعة", "Common screens", "دخول، تعريف، اشتراك، إعدادات، جدول، نموذج، أوامر، إشعارات، دفع.", "Sign-in, onboarding, paywall, settings, table, form, palette, notifications, checkout.", screens_page),
    ("landing.html", "monitor", "أشكال صفحات الهبوط", "Landing-page shapes", "12 شكلاً أصلياً ومتى تستخدم كلاً منها.", "12 original shapes and when to use each.", landing_page),
    ("frames.html", "laptop", "إطارات الأجهزة", "Device frames", "هواتف ونوافذ ومتصفح بـ CSS فقط.", "Phones, windows and a browser in CSS only.", frames_page),
    ("store-shot.html", "image", "لقطات المتجر", "Store screenshots", "قالب 1320×2868 عربي وإنجليزي.", "A 1320×2868 template in Arabic and English.", store_page),
    ("charts.html", "chart-column", "الرسوم البيانية", "Charts", "ألوان آمنة لعمى الألوان وتسميات مباشرة.", "Colour-blind-safe palette and direct labels.", charts_page),
    ("tv.html", "monitor", "أنماط التلفاز", "TV patterns", "تركيز بالأسهم وصفوف وهامش آمن.", "Arrow-key focus, rows and a safe margin.", tv_page),
    ("desktop.html", "panel-left", "أنماط سطح المكتب", "Desktop patterns", "شريط جانبي وقائمة سياقية وشريط حالة.", "Sidebar, context menu and status bar.", desktop_page),
    ("overlays.html", "maximize-2", "النوافذ الأصلية", "Native overlays", "dialog وpopover وdetails دون مكتبة.", "dialog, popover and details with no library.", overlays_page),
]
