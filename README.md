# بومة سند / صحراء سند — Buma Sindh & Sahra Sindh

> ⚠️ **تحذير تجريبي — Experimental warning (2026-12-29):** هذه الخطوط تجريبية إجرائية، حكم خبراء متخصصون أنها **غير صالحة الآن لأي استعمال إنتاجي** (لا متن ولا واجهة ولا عنوان ولا نص قرآني)، ودرجات العينات المفحوصة 0.5–3/10. لا تستعملها إلا للتجريب والتطوير حتى تجتاز بوابات قراءة عمياء ≥95% و7.5/10 عند كل متخصص (و8.5/10 قبل أي وصف قرآني). المتن على Noto Naskh والمشكول على Amiri/Scheherazade.
> These are experimental procedural fonts, judged **not fit for production use** yet (not body, UI, headings, or Qur'anic text). Use only for experimentation/development until they pass blind-reading ≥95% and 7.5/10 from every specialist (8.5/10 before any Qur'anic description).


<!-- downloads:start -->
## ⬇️ التحميل | Download

- [⬇️ `buma-sindh-font-v1.0.0.zip`](https://github.com/owlsfiles-ai/buma-sindh-font/releases/download/v1.0.0/buma-sindh-font-v1.0.0.zip)
- [صفحة الإصدارات | Releases](https://github.com/owlsfiles-ai/buma-sindh-font/releases)
<!-- downloads:end -->

بديل حر وظيفيًا للخط السندي: عادي وسميك، بتغطية كاملة لحروف السندية الخاصة (ٻ ڀ ڄ ڃ ڍ ڙ ڦ ڪ ڳ ڱ ڻ ھ وغيرها) في الإصدارين.

**الأنماط:** Regular (عادي) · Bold (سميك/عريض) لكل إصدار

تحقّق آليًا من وجود 26 حرفًا سنديًا خاصًا في جدول الترميز لكل ملف؛ انظر manifest.

![عينة](specimen/specimen.png)

عينة تفاعلية: افتح `specimen/index.html` محليًا (تستخدم ملفات woff2 المرفقة).

## الملفات

| العائلة | النمط | القاعدة الحرة (OFL) | رموز عربية U+0600–U+06FF | أشكال | TTF | woff2 |
|---|---|---|---|---|---|---|
| Buma Sindh | Regular | Scheherazade New | 256 | 1822 | `fonts/ttf/BumaSindh-Regular.ttf` | `fonts/woff2/BumaSindh-Regular.woff2` |
| Buma Sindh | Bold | Scheherazade New | 256 | 1805 | `fonts/ttf/BumaSindh-Bold.ttf` | `fonts/woff2/BumaSindh-Bold.woff2` |
| Sahra Sindh | Regular | Amiri | 255 | 6710 | `fonts/ttf/SahraSindh-Regular.ttf` | `fonts/woff2/SahraSindh-Regular.woff2` |
| Sahra Sindh | Bold | Amiri | 255 | 6551 | `fonts/ttf/SahraSindh-Bold.ttf` | `fonts/woff2/SahraSindh-Bold.woff2` |

البصمات في `SHA256SUMS`، والبيانات الوصفية في `fonts/manifest.json`.

## الاستخدام في الويب

```css
@font-face {
  font-family: 'Buma Sindh';
  src: url('fonts/woff2/BumaSindh-Regular.woff2') format('woff2');
  font-weight: 400;
}
body { font-family: 'Buma Sindh', sans-serif; }
```

## الأصل والترخيص والحدود

- كل إصدار مشتق معاد التسمية من قاعدة مرخّصة بـ **SIL Open Font License 1.1**
  (انظر الجدول و`licenses/` و`FONTLOG.md`)؛ حقوق القواعد لأصحابها ومحفوظة
  في جدول أسماء كل ملف، وأسماء العائلات الجديدة لا تستخدم أي اسم محفوظ (RFN).
- **لم يؤخذ أي رسم أو ملف أو مقاس أو اسم من خطوط مجمع الملك فهد**، ولا صلة
  ولا اعتماد ولا انتحال: هذه بدائل مستقلة تؤدي الوظيفة نفسها تقريبًا،
  بأسماء بديلة مختلفة. التفاصيل والحدود الصريحة في [`LIMITS.md`](LIMITS.md).
- الخطوط نفسها OFL 1.1: استخدام وتضمين وتعديل وإعادة توزيع بحرية وفق الرخصة،
  دون بيع الخط وحده. كود البناء `src/build.py` برخصة MIT.
- إعادة البناء: `python3 src/build.py sindh` (يحتاج fonttools وbrotli وshapely
  وpillow مع libraqm؛ ينزّل القواعد الحرة من مستودع google/fonts).

## عائلات شقيقة

[buma-kufi-font](https://github.com/owlsfiles-ai/buma-kufi-font) · [buma-dar-font](https://github.com/owlsfiles-ai/buma-dar-font) · [buma-screen-font](https://github.com/owlsfiles-ai/buma-screen-font) · [buma-decor-font](https://github.com/owlsfiles-ai/buma-decor-font)

---

*English: free OFL Arabic typefaces — two visibly different editions, TTF + woff2,
specimen included. Independent functional alternatives; no glyphs, files, metrics
or names taken from King Fahd Complex fonts, and no affiliation. See LIMITS.md.*

## الأرقام واللاتينية / Digits & Latin

- اللاتينية الأساسية (U+0020–U+007E) كاملة في كل خط، فالنص المختلط لا يتأثر.
- الأرقام الغربية 0123456789 والشرقية ٠١٢٣٤٥٦٧٨٩ والفارسية ۰۱۲۳۴۵۶۷۸۹ موجودة كلها.
- التبديل بينها بميزات OpenType: `ss20` شرقي، `ss21` فارسي، `ss22` غربي.
  مثال CSS: `font-feature-settings: "ss20" 1;`
