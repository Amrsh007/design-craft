# قالب مخرج التصميم الاحترافي (عربي)

> ابدأ دائماً بالمنتج الجاهز (الكود / التصميم / ملف الـ HTML) أولاً، ثم لخّص القرارات الهندسية أدناه بإيجاز.

## 1) الملخص التنفيذي ونطاق التصميم
- **المستخدم المستهدف:** [من سيستخدم الشاشة/المنتج؟]
- **الإجراء الأساسي الواحد (Single Primary CTA):** [فعل صريح واحد]
- **أسوأ حالة (Worst-Case State):** [انقطاع نت / محتوى طويل جداً / شاشة 360px / بيانات فارغة]
- **الاتجاه البصري المختار:** [اسم النظام من المعرض المحلي `showcase/` أو التخصيص]

## 2) رموز التصميم (`Design Tokens`)
```css
:root {
  /* 60 / 30 / 10 — رماديات مصبوغة + لون تمييز واحد */
  --bg: ...;
  --surface: ...;
  --ink: ...;
  --muted: ...;
  --line: ...;
  --accent: ...;
  --accent-ink: ...;

  /* المسافات (4/8pt) والزوايا المتداخلة */
  --space-tight: 8px;
  --space-default: 16px;
  --space-section: 32px;
  --radius-outer: 16px;
  --radius-inner: max(calc(var(--radius-outer) - 6px), calc(var(--radius-outer) / 2));

  /* الحركة */
  --ease-enter: cubic-bezier(0.16, 1, 0.3, 1);
  --dur-fast: 150ms;
  --dur-base: 240ms;
}
```

## 3) تغطية الحالات الإلزامية
- [ ] **Default / Hover / Active (`scale 0.96`) / Focus-Visible (`2px` + `offset 2px`)**
- [ ] **Loading:** Skeleton متوافق مع المحتوى (يظهر بعد `300ms` فقط)
- [ ] **Empty:** رسالة واضحة + زر إجراء أولي
- [ ] **Error & Offline:** وصف المشكلة + خطوة الإصلاح + `aria-describedby`
- [ ] **RTL & Responsive:** اختُبر على `360px` و`1440px` وبخصائص منطقية (`inline-start/end`)
- [ ] **Reduced Motion:** مدعوم عبر `@media (prefers-reduced-motion: reduce)`

## 4) تقرير تدقيق De-AI (`P0 / P1 / P2`) — لإعادة التصميم
| الأولوية | المشكلة المكتشفة | الإصلاح المنفّذ |
|---|---|---|
| **P0** | ... | ... |
| **P1** | ... | ... |
| **P2** | ... | ... |
