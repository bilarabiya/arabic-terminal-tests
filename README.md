<div align="center" dir="rtl">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/header-dark.png">
  <img alt="الاختبارات" width="420" src="images/header-light.png">
</picture>

### كيف ينبغي أن تظهر العربية في الطرفيات

<p align="center" dir="rtl">
<a href="https://github.com/bilarabiya/arabic-terminal-tests/actions/workflows/test.yml"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/arabic-terminal-tests/tests-dark.svg"><img alt="الاختبارات" src="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/arabic-terminal-tests/tests-light.svg"></picture></a>
<a href="https://github.com/bilarabiya/arabic-terminal-tests/blob/main/LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/arabic-terminal-tests/license-dark.svg"><img alt="الرخصة" src="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/arabic-terminal-tests/license-light.svg"></picture></a>
<a href="https://bilarabiya.github.io/projects/arabic-terminal-tests/"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/arabic-terminal-tests/page-dark.svg"><img alt="الشرح في الموقع" src="https://raw.githubusercontent.com/bilarabiya/.github/main/badges/arabic-terminal-tests/page-light.svg"></picture></a>
</p>


</div>

<div dir="rtl">

ست وخمسون حالة: وصل الحروف، والاتجاه، والتشكيل، والفارسية والأردية، والكلمات المقطوعة عند حافة النافذة. يستعملها مَن يبني طرفية ليعرف ما يعمل عنده وما لا يعمل.

</div>

<p align="center"><img alt="عرض حالات عربية ثم نجاح st-arabic في الاختبارات كلها" src="images/demo.gif"></p>

<div dir="rtl">

## اختبر بالنظر

شغّل هذا الأمر في طرفيتك ثم قارن بالصورة:

</div>

```sh
python3 show.py
```

<div dir="rtl">

لا يهم إن كانت الأسطر على يمين النافذة أو يسارها، المهم ترتيب الحروف ووصلها. ويعرض `python3 show.py rtl wide` الحالات التي تبدأ أسماؤها بهاتين الكلمتين فقط.

بعض الطرفيات لا ترتب العربية حتى يطلب البرنامج ذلك، فجرّب معها `python3 show.py --ask`. يرسل أولا `ESC [ 8 h` و `ESC [ ? 2501 h` كما في [BiDi in Terminal Emulators](https://terminal-wg.pages.freedesktop.org/bidi/).

</div>

<p align="center"><img alt="الحالات كما تعرضها st-arabic" src="images/cases.png"></p>

<div dir="rtl">

المربعات الصغيرة حروف صينية ورمز لا توجد في خطوط الجهاز الذي أُخذت عليه الصورة. وحالات الكلمات المقطوعة الأربع تحتاج نافذة ضيقة، فلا يختبرها إلا البرنامج التالي.

## اختبر ببرنامج

</div>

```sh
python3 check.py ./your-adapter
```

<div dir="rtl">

الوصلة برنامج صغير يشغل شفرة العرض في طرفيتك. تقرأ حالة في كل سطر: عدد الأعمدة ثم علامة جدولة ثم النص. وتكتب لكل حالة سطر JSON واحدا، فيه عنصر لكل صف على الشاشة:

</div>

```json
[{"order": [2, 1, 0], "forms": ["initial", "medial", "final"]}]
```

<div dir="rtl">

1. تُرقّم الحروف من الصفر بترتيب كتابتها. ويُعدّ الحرف وتشكيله واحدا، وكذلك علامات الوصل الخفية مع الحرف الذي قبلها.
2. `order` حروف الصف كما تُرى من اليسار إلى اليمين.
3. `forms` شكل كل حرف في الصف بترتيب الكتابة: `isolated` منفرد، و `initial` في أول الكلمة، و `medial` في وسطها، و `final` في آخرها، و `none` لما ليس حرفا عربيا يقبل الوصل. و«لا» المرسومة شكلا واحدا تبقى لاما وألفا.

يتصرف `example-adapter.py` كطرفية لا تدعم العربية، فتفشل معه الحالات كلها. ووصلة [st-arabic](https://github.com/bilarabiya/st-arabic) هي الملف `test/shared.c` فيها.

## مستويان

1. **standard**، 52 حالة. جوابها من قواعد يونيكود للاتجاه ([UAX 9](https://www.unicode.org/reports/tr9/)) والوصل. ويحدد أول حرف له اتجاه اتجاه السطر.
2. **choice**، 4 حالات. لا يحسمها يونيكود للطرفيات: أعمدة الجداول وأسماء الملفات. أجوبتها ما تفعله st-arabic، وقد تختلف طرفية أخرى دون أن تكون مخطئة. ولا تؤثر في نتيجة الأمر.

## النتائج حتى الآن

1. **st-arabic**: تنجح في الحالات الست والخمسين، باختبار البرنامج.
2. **Kitty**، نسخة التطوير ليوم 21 ديسمبر 2026: جُرّبت بالنظر دون حالات الكلمات المقطوعة. مع <code dir="ltr">--ask</code> الترتيب والوصل صحيحان في كل الحالات القياسية، لكن «لا» تأخذ خانة واحدة وتترك فراغا داخل الكلمة. وتتبع أعمدة الجداول واسم الملف المنفرد اتجاه السطر كله، خلافا لاختيارنا هنا. ودون <code dir="ltr">--ask</code> تتصل الحروف، لكن كلمات الجملة تسير من اليسار إلى اليمين.

نرحب بنتائج الطرفيات الأخرى.

## من أين الأجوبة؟

يحسبها `reference.py` بمكتبة ICU، مكتبة يونيكود التي تستعملها المتصفحات، لا بطرفية بعينها. لإضافة حالة أضف سطرا إلى `inputs.tsv` ثم شغّل `python3 reference.py`، ويحتاج إلى ICU على لينكس. أما `check.py` و `show.py` فلا يحتاجان إلا إلى بايثون.

## ما لا تشمله بعد

حركة المؤشر، والتحديد بالفأرة، والنسخ، والبرامج التي تحرك المؤشر أثناء الرسم.

</div>

<br>

<div align="center" dir="rtl">

جزء من [بالعربية](https://github.com/bilarabiya) · رخصة MIT

</div>
