## الخطوط والكتابة والأرقام العربية واللاتينية

الخلاصة الأساسية: الحرف العربي في الواجهة يحتاج معاملة خاصة لا ترجمة آلية لقواعد الطباعة اللاتينية. يحتاج حجمًا أكبر بنحو 10%، وارتفاع سطر أوسع، وعدم تباعد بين الحروف، واتجاهًا من اليمين إلى اليسار تُعكس فيه الواجهة دون أن تُعكس الأرقام أو الساعات أو أزرار التشغيل.

يربط هذا الفصل بين تراث الخط العربي، من قلم ابن مقلة المنسوب إلى النسخ المطبعي، وبين قرارات عملية: أي خط نختار، وأي سلّم أحجام نستعمل، وكيف نكتب الأرقام والتواريخ والعملات.

### تشريح الحرف العربي

الحرف العربي متصل بطبيعته، وكل حرف يتخذ حتى أربعة أشكال: منفرد، وأول، ووسط، وآخر. لذلك تكون مكتبات الخطوط العربية أكبر بكثير من اللاتينية.

| العنصر | المقابل اللاتيني التقريبي | الملاحظة التصميمية |
|---|---|---|
| خط القاعدة (Baseline) | Baseline | تتصل عليه الحروف كشريط متموّج؛ بعض الخطوط تستعمل قواعد متعددة المستويات |
| ارتفاع الأسنان والأجسام (مثل ب، س، م) | x-height | يحدد الحجم البصري، وهو عادة أصغر من x-height اللاتيني عند الحجم نفسه |
| الصواعد (ا، ل، ك، ط) | Ascenders | ألف ولام أطول من صواعد اللاتينية |
| النوازل (ر، و، ي، ع، م الأخيرة) | Descenders | أعمق من اللاتينية، فتحتاج مساحة أسفل السطر |
| النقاط (الإعجام) | Dots on i/j | جزء من هوية الحرف لا زخرفة؛ تختفي في الأحجام الصغيرة جدًا إن ضاقت المسافات |
| الحركات (Harakat) | Diacritics | تزيد الارتفاع الكلي؛ تحتاج ارتفاع سطر أكبر عند التشكيل الكامل |
| الكشيدة والتطويل (Kashida / Tatweel U+0640) | لا مقابل | أداة ضبط لا زينة |

تصف وثيقة متطلبات تخطيط النص العربي من W3C أن صواعد العربية ونوازلها "تمتد أبعد بكثير" من اللاتينية. ولهذا يجب العناية بمحاذاة النصين حين يظهران معًا.

#### الكشيدة: لماذا لا نسيء استعمالها

الكشيدة تمدّ الوصلة الأفقية بين حرفين متصلين، وهي أداة الضبط التقليدية في الخط. لكن W3C تحذّر من أن الإفراط فيها أو إطالتها يصنع "لونًا غير متساوٍ" في الصفحة.

أما حرف التطويل U+0640 فعرضه ثابت، ولا يكفي وحده لضبط فقرة. القاعدة العملية: لا تُدخل التطويل يدويًا في النص، لأنه يكسر البحث والنسخ وقارئات الشاشة.

#### التباعد بين الحروف ممنوع عمليًا

تقول W3C إن تمديد النص العربي "لا يقابل" تباعد الحروف في الكتابات غير المتصلة. وتحريك حرفين متصلين يعطي "نتائج غير مرغوبة". وتنصح Apple بتتبّع (Tracking) صفري إن لم يكن الخط مهيأ لذلك.

```css
:lang(ar) {
  letter-spacing: 0;          /* لا تباعد بين الحروف المتصلة */
  font-style: normal;         /* لا مائل مصطنع للعربية */
}
```

### الأساليب الخطية التاريخية وصلاحيتها للواجهات

قنّن ابن مقلة (885-940م) في بغداد ما عُرف بالخط المنسوب. بنى تصميم الحروف على ثلاثة مقاييس: حجم النقطة، وارتفاع الألف، ودائرة قطرها يساوي الألف. وهذه أقدم "شبكة تصميم" معيارية في تاريخ الكتابة العربية.

تشرح متاحف ومراجع الخط أن النقطة المعيّنة (Rhombic Dot) تنتج عن ضغط القلم مرة واحدة. ويحدَّد بها طول الصواعد وعمق النوازل، ومنها نشأت "الأقلام الستة": النسخ، والثلث، والمحقق، والريحاني، والتوقيع، والرقاع.

| الأسلوب | الطابع البصري | الاستعمال التاريخي | صلاحيته للواجهات |
|---|---|---|---|
| الكوفي | هندسي، زوايا قائمة، خطوط أفقية | المصاحف المبكرة والعمارة | ممتاز للشعارات والعناوين والأيقونات؛ ضعيف للمتن |
| النسخ | متوازن، واضح، معتدل التباين | الكتب والمصاحف، ونموذج الطباعة الأساسي | الأفضل للمتن والقراءة الطويلة |
| الثلث | فخم، صواعد طويلة، تداخل كثيف | العناوين المعمارية والمخطوطات الكبرى | للعناوين الاحتفالية فقط |
| الديواني | منحنيات متشابكة، ميل هابط | المراسلات الرسمية العثمانية | للزخرفة والشعارات؛ غير مقروء صغيرًا |
| الرقعة | سريع، قصير، بلا تعقيد | الكتابة اليومية | لمسة إنسانية في العناوين والعبارات القصيرة |
| المغربي | منحنيات واسعة، نقط خاصة لبعض الحروف | شمال أفريقيا والأندلس | للهوية المحلية المغاربية؛ تحقّق من مألوفية القارئ |
| النستعليق | معلّق، منسوب للعالم الفارسي | الفارسية والأردية | ضروري لواجهات الأردية والفارسية التقليدية؛ صعب في الأسطر الضيقة |

النسخ هو "خط الكتب بامتياز" بتعبير W3C، وصار الشكل الافتراضي للعربية في الطباعة. لذلك يقوم معظم خطوط الواجهة الحديثة على هيكل النسخ مع تبسيط التباين، أو على هيكل كوفي هندسي للعناوين.

### خطوط الواجهة العربية الحديثة

جميع الخطوط في الجدول التالي متاحة على Google Fonts برخصة SIL Open Font License 1.1، إلا SF Arabic وخط دبي. تحقّقنا من الرخصة والمصممين والأوزان من صفحات Fontsource ومستودع Google Fonts.

| الخط | الهيكل | المصمم | الأوزان | أفضل استعمال |
|---|---|---|---|---|
| IBM Plex Sans Arabic | نسخ مبسّط منخفض التباين | Mike Abbink و Bold Monday و Khajag Apelian و Wael Morcos | 7 أوزان، 100-700 | التطبيقات التقنية ولوحات البيانات |
| Noto Sans Arabic | نسخ أحادي السماكة (Humanist) | Google | متغير، وزن 100-900، عرض 62.5-100 | التغطية الشاملة والواجهات المتعددة اللغات |
| Noto Naskh Arabic | نسخ تقليدي (Serif) | Google | متغير 400-700 | المتن الطويل والمحتوى الديني والأدبي |
| Noto Kufi Arabic | كوفي هندسي | Google | متغير 100-900 | العناوين والقوائم والعناصر الصغيرة الواضحة |
| Cairo | كوفي معاصر | Mohamed Gaber | متغير 200-1000، مع محور ميل | العناوين والواجهات؛ خفيفه مقروء متنًا |
| Tajawal | هندسي معاصر | Boutros Fonts (Mourad Boutros و Soulaf Khalifeh) | 7 أوزان، 200-900 | الواجهات العامة والتسويق |
| Almarai | هندسي يحترم قواعد الخط | Boutros Fonts (Mourad Boutros) | 300 و400 و700 و800 | تطبيقات الجوال والويب |
| Readex Pro | هندسي موسّع للقراءة | Thomas Jockin و Nadine Chahine وآخرون | متغير 160-700 | القراءة الميسّرة وعسر القراءة؛ يطبّق منهجية Lexend |
| Rubik | غروتسك مستدير الزوايا | Hubert and Fischer و Omaima Dajani وآخرون | متغير 300-900 | الواجهات الودية والألعاب |
| Vazirmatn | Sans مبني على DejaVu | Saber Rastikerdar | متغير 100-900 | الفارسية والعربية معًا؛ لاتينيته Roboto |
| Alexandria | هندسي ملصقي | Mohamed Gaber و Julieta Ulanovsky | متغير 100-900 | رفيق Montserrat؛ عناوين ومتن |
| Amiri | نسخ مطبعة بولاق | Khaled Hosny و Sebastian Kosch | 400 و700 مع مائل | الكتب والنصوص الكلاسيكية |
| Lateef | نسخ للغات جنوب آسيا | SIL International | 7 أوزان، 200-800 | السندية والأردية ولغات جنوب آسيا |
| Reem Kufi | كوفي فاطمي على شبكة | Khaled Hosny و Santiago Orozco | متغير 400-700 | العناوين والزخرفة فقط |
| Aref Ruqaa | رقعة كلاسيكية | Abdullah Aref و Khaled Hosny | 400 و700 | لمسات العناوين والاقتباسات |
| El Messiri | نسخ بفرشاة، منحنيات ناعمة | Mohamed Gaber | متغير 400-700 | العناوين الدافئة والعلامات التجارية |
| SF Arabic | نسخ معاصر بأحجام بصرية | Apple | كل الأوزان، مع نسخة Rounded | خط نظام iOS؛ رخصته للنماذج على منصات Apple فقط |
| خط دبي (Dubai Font) | Sans ثنائي اللغة | Monotype بقيادة Nadine Chahine (2017) | 4 أوزان | مجاني التنزيل برخصة مملوكة؛ ليس على Google Fonts |

ملاحظة رخصة مهمة: رخصة SF Arabic تقصر الاستعمال على تصميم نماذج واجهات لبرامج تعمل على أنظمة Apple. لا يجوز تضمينه في موقع ويب أو تطبيق Android، والأصح في iOS استدعاء خط النظام لا تضمين الملف.

#### توصيات اختيار سريعة

- **تطبيق خدمي عام:** IBM Plex Sans Arabic أو Noto Sans Arabic للمتن، مع Cairo أو Noto Kufi Arabic للعناوين.
- **محتوى قرائي أو ديني:** Noto Naskh Arabic أو Amiri للمتن، مع Reem Kufi للعناوين.
- **علامة تجارية حديثة ودودة:** Tajawal أو Almarai أو Rubik.
- **قراءة ميسّرة:** Readex Pro مع محور التوسيع.
- **فارسي أو أردي:** Vazirmatn للواجهة، وخط نستعليق للعناوين الثقافية.

### التصنيف اللاتيني وقواعد المزاوجة

| الصنف | الخصائص | أمثلة | يزاوَج مع |
|---|---|---|---|
| Serif كلاسيكي | تباين، أطراف مذيّلة | Garamond، Times | Naskh مثل Amiri أو Noto Naskh |
| Sans إنساني (Humanist) | منبعه الخط اليدوي، فتحات واسعة | Gill Sans، Source Sans، Noto Sans | Noto Sans Arabic، IBM Plex Sans Arabic |
| Sans هندسي (Geometric) | دوائر ومربعات | Futura، Montserrat | Alexandria، Almarai، Tajawal |
| غروتسك (Grotesque) | عضوي محايد | Helvetica، Inter، Roboto | Cairo، Rubik، Vazirmatn |
| Slab | أطراف مستطيلة سميكة | Roboto Slab | كوفي سميك للعناوين |
| أحادي العرض (Mono) | عرض ثابت | SF Mono، IBM Plex Mono | للكود والأرقام الجدولية |

أهم قواعد المزاوجة بين العربية واللاتينية:

1. **طابق الهيكل لا الشكل:** النسخ يرافق الـ Serif والإنساني، والكوفي يرافق الهندسي والغروتسك.
2. **طابق اللون الطباعي:** وزن 400 في خط عربي قد يبدو أفتح من 400 اللاتيني؛ اختبر جنبًا إلى جنب وارفع الوزن العربي درجة عند الحاجة.
3. **عوّض فرق الحجم:** تنصح Apple بزيادة الحجم العربي بنحو 10%، أو نحو نقطتين حين يجاور نصًا لاتينيًا بأحرف كبيرة، لأن العربية بلا أحرف كبيرة.
4. **وسّع ارتفاع السطر:** العربية أطول عموديًا بسبب النقاط والحركات. نقطة انطلاق عملية 1.6 إلى 1.8 للمتن العربي مقابل 1.4 إلى 1.5 للاتيني، ثم اختبر بالتشكيل.
5. **فضّل العائلات الثنائية:** Noto و IBM Plex و Cairo مع Titillium و Alexandria مع Montserrat صُممت لتتناسق.

```css
:root {
  --font-ar: "IBM Plex Sans Arabic", "Noto Sans Arabic", system-ui, sans-serif;
  --font-lat: "IBM Plex Sans", system-ui, sans-serif;
}
body           { font-family: var(--font-lat); font-size: 1rem; line-height: 1.5; }
:lang(ar) body,
[lang="ar"]    { font-family: var(--font-ar); font-size: 1.1rem; line-height: 1.75; }
```

### سلّم الأحجام وطول السطر

السلّم المعياري (Modular Scale) يضرب الحجم الأساسي بنسبة ثابتة لكل درجة. النسب الشائعة:

| النسبة | الاسم الموسيقي | الطابع | المناسب له |
|---|---|---|---|
| 1.2 | Minor Third | متقارب ومضغوط | تطبيقات الجوال ولوحات البيانات |
| 1.25 | Major Third | متوازن | معظم المواقع والتطبيقات |
| 1.333 | Perfect Fourth | تراتبية واضحة | المدونات والمحتوى التحريري |
| 1.618 | النسبة الذهبية | قفزات كبيرة | صفحات الهبوط والعناوين الضخمة فقط |

مثال على سلّم 1.25 بقاعدة 16px للاتينية، ونظيره العربي بزيادة 10%:

| الدور | اللاتيني | العربي (+10%) | ارتفاع السطر العربي المقترح |
|---|---|---|---|
| Caption | 12.8px | 14px | 1.7 |
| Body | 16px | 17.6px (عمليًا 18px) | 1.75 |
| Subtitle | 20px | 22px | 1.6 |
| H3 | 25px | 27.5px | 1.5 |
| H2 | 31.25px | 34px | 1.4 |
| H1 | 39px | 43px | 1.3 |

ويقدّم Material 3 خمسة أدوار، لكل منها ثلاثة أحجام: Display و Headline و Title و Body و Label. القيم المرجعية الشائعة لـ Body Large هي 16/24، ولـ Body Medium هي 14/20، ولـ Label Small هي 11/16. وفي Material Web تُضبط هذه الأدوار بمتغيرات مثل `--md-sys-typescale-body-medium-size`.

**طول السطر:** توصي Baymard بنحو 50 إلى 75 حرفًا للسطر اللاتيني مع المسافات، وبحد أعلى 80 حرفًا وفق WCAG 1.4.8. وتقترح عمليًا `max-width: 70ch`.

للعربية لا توجد قاعدة رقمية معيارية، لكن الكلمات العربية أقصر بسبب الاتصال. نقطة انطلاق عملية: 40 إلى 70 حرفًا، أو `max-width: 60ch` إلى `65ch` مع الحجم الأكبر، ثم يُختبر بقراء حقيقيين.

### الاتجاه من اليمين إلى اليسار والنص ثنائي الاتجاه

#### أساسيات HTML و CSS

- ضع `dir="rtl"` و `lang="ar"` على عنصر `html`، ولا تعتمد على خاصية CSS `direction` وحدها.
- غلّف كل عبارة معاكسة الاتجاه بعنصر يحمل `dir`. وإن كان الاتجاه مجهولًا، كأسماء المستخدمين، فاستعمل `dir="auto"` أو عنصر `bdi`.
- حيث لا يمكن الترميز، كعنوان الصفحة، استعمل محارف العزل: RLI U+2067 و LRI U+2066 و FSI U+2068 مع PDI U+2069. وتجنّب محارف التضمين القديمة RLE و LRE و PDF.
- استعمل الخصائص المنطقية (Logical Properties) بدل الفيزيائية، فتنعكس الواجهة تلقائيًا.

```css
.card  { margin-inline-start: 1rem; padding-inline: 1rem 2rem; text-align: start; }
.badge { position: absolute; inset-block-start: 0; inset-inline-end: 0; }
.tab   { border-start-start-radius: 8px; border-start-end-radius: 8px; }
.icon-directional:dir(rtl) { transform: scaleX(-1); }  /* للأيقونات الاتجاهية فقط */
```

#### ماذا نعكس وماذا لا نعكس

جمعنا إرشادات Apple HIG و Material Design في جدول واحد:

| العنصر | يُعكس؟ | السبب |
|---|---|---|
| زر الرجوع والتالي والسابق | نعم | يتبع ترتيب القراءة |
| أشرطة التقدّم والمنزلقات والتقييم بالنجوم | نعم، 0% على اليمين | التقدّم يتبع اتجاه القراءة |
| أيقونات النص (أسطر محاذاة، فقاعة محادثة) | نعم | تمثّل اتجاه الكتابة |
| أيقونة السماعة بموجات الصوت | نعم | تمثّل حركة إلى الأمام |
| أزرار تشغيل الوسائط وشريط تقدّم الوسائط | لا | التشغيل يبقى من اليسار إلى اليمين دائمًا |
| الساعة والتحديث والسجل | لا | الساعات تدور مع عقاربها في كل مكان |
| علامة الصح (Checkmark) | لا | رمز عالمي ثابت |
| أيقونة البحث والأدوات (قلم) | لا | مصممة لمستخدم أيمن، وأغلب الناس يُمنى |
| الأجسام الواقعية (كاميرا، لوحة مفاتيح، يد تحكم) | لا | لا اتجاه فيها |
| الخط المائل للنفي (Slash) | لا | معظم دول RTL لا تعكسه |
| الشعارات والصور الفوتوغرافية | لا | عكسها يغيّر المعنى وقد يخالف الحقوق |
| ترتيب الصور ذات الترتيب الزمني | يُعكس الموضع لا الصورة | يحافظ على معنى الترتيب |
| الأرقام نفسها | لا | الأرقام تُكتب من اليسار إلى اليمين دائمًا |

وتنص Apple على قاعدتين للأرقام: لا تعكس ترتيب أرقام العدد الواحد، كرقم الهاتف أو البطاقة. لكن اعكس ترتيب سلسلة أرقام تدل على تقدّم أو عدّ، كأرقام تحت نجوم التقييم.

وتضيف Apple قاعدة للفقرات: حاذِ الفقرة، أي ثلاثة أسطر فأكثر، حسب لغتها لا حسب سياق الواجهة. فالفقرة الإنجليزية داخل واجهة عربية تبقى محاذاة لليسار.

### الأرقام: ثلاثة أنظمة لا نظام واحد

| النظام | المحارف | Unicode | فئة bidi | الاستعمال الجغرافي |
|---|---|---|---|---|
| الأرقام الغربية (European) | 0 1 2 3 4 5 6 7 8 9 | U+0030-U+0039 | EN | المغرب والجزائر وتونس، والإمارات وفق بيانات CLDR، وكثير من الواجهات الرقمية |
| الهندية العربية (Arabic-Indic) | ٠ ١ ٢ ٣ ٤ ٥ ٦ ٧ ٨ ٩ | U+0660-U+0669 | AN | المشرق: مصر والسعودية والعراق، مع استعمال الغربية أيضًا |
| الهندية العربية الممتدة (Extended) | ۰ ۱ ۲ ۳ ۴ ۵ ۶ ۷ ۸ ۹ | U+06F0-U+06F9 | EN | إيران وأفغانستان، والأردية |

لاحظ اختلاف أشكال ٤ و٥ و٦ بين النظامين الأخيرين، فلا يجوز خلطهما. وتشير Apple إلى أن مصر والسعودية تستعملان النظامين، وأن الاختيار قد يختلف داخل البلد الواحد.

وللفواصل العشرية رموز خاصة مع الأرقام الهندية: U+066B للفاصلة العشرية "٫"، وU+066C لفاصل الآلاف "٬". والأرقام تبقى من اليسار إلى اليمين داخل النص العربي، وقد تُعامل الإشارات كالسالب والعملة جزءًا من العدد.

#### الأرقام الجدولية والنسبية

| القيمة | ميزة OpenType | الاستعمال |
|---|---|---|
| `tabular-nums` | tnum | الجداول والأسعار والعدادات والساعات، لأن الأرقام بعرض واحد |
| `proportional-nums` | pnum | الأرقام داخل الجمل |
| `lining-nums` | lnum | الأرقام على خط القاعدة، للواجهات |
| `oldstyle-nums` | onum | النصوص الأدبية |
| `slashed-zero` | zero | الأكواد والمعرّفات، لتمييز الصفر من O |

```css
.price, .timer, td.num { font-variant-numeric: tabular-nums lining-nums; }
```

#### التنسيق البرمجي بـ Intl

اختبرنا الأمثلة التالية في Node 22، ونتائجها تعتمد على نسخة بيانات ICU/CLDR في بيئة التشغيل:

```js
const n = 1234567.89;
new Intl.NumberFormat("ar-EG").format(n);          // "١٬٢٣٤٬٥٦٧٫٨٩"
new Intl.NumberFormat("ar-MA").format(n);          // "1.234.567,89"
new Intl.NumberFormat("ar-AE").format(n);          // "1,234,567.89"
new Intl.NumberFormat("fa-IR").format(n);          // "۱٬۲۳۴٬۵۶۷٫۸۹"
new Intl.NumberFormat("ar-EG-u-nu-latn").format(n);// "1,234,567.89"
new Intl.NumberFormat("ar-SA", { style: "currency", currency: "SAR" }).format(n);
// "١٬٢٣٤٬٥٦٧٫٨٩ ر.س."
new Intl.DateTimeFormat("ar-SA-u-ca-gregory-nu-latn", { dateStyle: "long" })
  .format(new Date(Date.UTC(2026, 11, 25)));       // "25 ديسمبر 2026"
```

ثلاث ملاحظات من الاختبار. أولًا، اللغة "ar" بلا بلد تعطي أرقامًا غربية في البيانات الحديثة، بينما ar-EG و ar-SA تعطي أرقامًا هندية. ثانيًا، أسماء الأشهر تختلف: "ديسمبر" في المشرق و"دجنبر" في المغرب. ثالثًا، حدّد التقويم والنظام الرقمي صراحة بالامتداد `-u-ca-` و `-u-nu-` إن أردت نتيجة ثابتة.

#### سلوك الأنظمة

- **iOS:** يختار النظام شكل الأرقام حسب بلد المستخدم أو إعداده، وتنصح Apple بدعم الشكلين للتطبيقات المعنية بالأرقام.
- **Android:** منذ Android 14 يستطيع المستخدم ضبط "التفضيلات الإقليمية"، ومنها نظام الأرقام وأول أيام الأسبوع. استعمل مُنسِّقات اللغة المحلية ولا تُركّب الأرقام يدويًا.
- **الويب:** استعمل `Intl.NumberFormat` و `Intl.DateTimeFormat` دائمًا، واحفظ القيم داخليًا بالأرقام الغربية، وحوّل عند العرض فقط.
- **المدخلات:** اقبل الأنظمة الثلاثة في حقول الإدخال وطبّعها إلى أرقام غربية قبل المعالجة.

### قواعد عملية مختصرة

1. اختر خطًا عربيًا بهيكل نسخ للمتن وكوفي للعناوين، وتأكد من رخصة OFL أو ما يعادلها قبل التضمين.
2. لا تضمّن SF Arabic في الويب أو Android؛ استدعِ خط النظام في iOS.
3. اجعل الحجم العربي أكبر بنحو 10% من اللاتيني، وأكبر بنقطتين إذا جاور لاتينيًا بأحرف كبيرة.
4. ارتفاع سطر المتن العربي 1.6 إلى 1.8، وأكثر مع التشكيل الكامل.
5. `letter-spacing: 0` للعربية دائمًا، ولا مائل مصطنع، ولا تطويل يدوي في النص.
6. سلّم أحجام بنسبة 1.2 للجوال و1.25 للعام و1.333 للتحريري، واحتفظ بـ 1.618 للعناوين الضخمة.
7. طول السطر 50 إلى 75 حرفًا للاتيني (70ch)، ونحو 60ch إلى 65ch للعربي مع الاختبار.
8. `dir="rtl"` و `lang="ar"` على `html`، و `dir="auto"` أو `bdi` للنصوص المجهولة الاتجاه.
9. استعمل الخصائص المنطقية: margin-inline و padding-inline و inset-inline و text-align: start.
10. اعكس أيقونات الاتجاه والتقدّم والنص فقط؛ لا تعكس التشغيل والساعة وعلامة الصح والبحث والشعارات والأرقام.
11. نسّق الأرقام والتواريخ والعملات بـ Intl مع امتداد `-u-nu-` و `-u-ca-` صريح عند الحاجة.
12. استعمل `tabular-nums` للأسعار والجداول والعدادات.
13. لا تخلط أرقام U+0660 مع U+06F0 في نص واحد.

### مصادر هذا الفصل

- [Arabic & Persian Layout Requirements — W3C](https://www.w3.org/TR/alreq/)
- [Right to left — Apple Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/right-to-left.md)
- [Design for Arabic — WWDC22, Apple](https://developer.apple.com/wwdc22/110441/)
- [Fonts for Apple platforms (SF Arabic and licence)](https://developer.apple.com/cn/fonts)
- [Bidirectionality — Material Design](https://m1.material.io/usability/bidirectionality.html)
- [Inline markup and bidirectional text in HTML — W3C](https://www.w3.org/International/articles/inline-bidi-markup)
- [CSS logical properties and values — MDN](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_Logical_Properties)
- [font-variant-numeric — MDN](https://developer.mozilla.org/docs/Web/CSS/font-variant-numeric)
- [Intl.Locale numberingSystem — MDN](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/Locale/numberingSystem)
- [Android 14 features: regional preferences](https://developer.android.google.cn/about/versions/14/features?hl=en)
- [Line length readability — Baymard Institute](https://baymard.com/blog/line-length-readability)
- [Material Web typography tokens](https://material-web.dev/theming/typography)
- [Modernizing Arabic typography — Google Design](https://design.google/library/modernizing-arabic-typography-type-design/)
- [Basic principles of Arabic type design — Communication Arts](https://www.commarts.com/features/basic-principles-of-arabic-type-design)
- [Proportional scripts — The Met](https://www.metmuseum.org/learn/educators/curriculum-resources/art-of-the-islamic-world/unit-two/proportional-scripts)
- [Ibn Muqla — Wikipedia](https://en.wikipedia.org/wiki/Ibn_Muqla)
- [Arabic typography — Wikipedia](https://en.wikipedia.org/wiki/Arabic_typography)
- [Dubai (typeface) — Wikipedia](https://en.wikipedia.org/wiki/Dubai_(typeface))
- [Noto Kufi Arabic METADATA — google/fonts](https://raw.githubusercontent.com/google/fonts/2796410152d4f9524b68ed46e69c1b60f8e0f7c3/ofl/notokufiarabic/METADATA.pb)
- [Fontsource: IBM Plex Sans Arabic](https://fontsource.org/fonts/ibm-plex-sans-arabic/about)
- [Fontsource: Noto Sans Arabic](https://fontsource.org/fonts/noto-sans-arabic/about)
- [Fontsource: Noto Naskh Arabic](https://fontsource.org/fonts/noto-naskh-arabic/about)
- [Fontsource: Cairo](https://fontsource.org/fonts/cairo/about)
- [Fontsource: Tajawal](https://fontsource.org/fonts/tajawal/about)
- [Fontsource: Almarai](https://fontsource.org/fonts/almarai/about)
- [Fontsource: Readex Pro](https://fontsource.org/fonts/readex-pro/about)
- [Fontsource: Rubik](https://fontsource.org/fonts/rubik/about)
- [Fontsource: Vazirmatn](https://fontsource.org/fonts/vazirmatn/about)
- [Fontsource: Alexandria](https://fontsource.org/fonts/alexandria/about)
- [Fontsource: Amiri](https://fontsource.org/fonts/amiri/about)
- [Fontsource: Lateef](https://fontsource.org/fonts/lateef/about)
- [Fontsource: Reem Kufi](https://fontsource.org/fonts/reem-kufi/about)
- [Fontsource: Aref Ruqaa](https://fontsource.org/fonts/aref-ruqaa/about)
- [Fontsource: El Messiri](https://fontsource.org/fonts/el-messiri/about)
