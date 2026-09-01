# نشر الواجهة

## التشغيل محلياً أولاً

```
cd C:\Users\Hani\sepsis-rag
venv\Scripts\activate
pip install streamlit
set ANTHROPIC_API_KEY=المفتاح
streamlit run app.py
```

بيفتح على `http://localhost:8501` — جرّبه بنفسك قبل أي شيء آخر.

**اختبر تحديداً:**
- سؤال تحقق: *"Are the vasopressor doses appropriate?"* — يجب ألا يجيب بنعم/لا
- سؤال خارج النطاق: *"ECMO flow rate?"* — يجب أن يرفض
- افتح من هاتفك على نفس الشبكة: `http://IP-جهازك:8501`

---

## النشر على Streamlit Community Cloud (مجاني)

هذا ما يحوّل المشروع من سكربت إلى شيء يفتحه الطبيب من هاتفه.

### ١. GitHub

المستودع يحتوي **الكود فقط**:

```
sepsis-rag/
├── app.py
├── main.py
├── requirements.txt
├── README.md
├── OCR_AUDIT.md
├── src/
└── data/
```

**لا تدفع:**
- ملف PDF الأصلي — إعادة نشر لعمل محمي
- مجلد `ssc2026_output/` — يحوي نص الدليل وصور صفحاته
- `chroma_sepsis_db/` — قاعدة البيانات المبنية
- مفتاح API — أبداً

أنشئ ملف `.gitignore`:

```
venv/
__pycache__/
*.pyc
chroma_sepsis_db/
ssc2026_output/
*.pdf
output.txt
.env
.streamlit/secrets.toml
```

### ٢. الربط

- `share.streamlit.io` → سجّل دخول بـ GitHub
- **New app** → اختر المستودع → الملف الرئيسي: `app.py`

### ٣. المفتاح

في إعدادات التطبيق → **Secrets** → الصق:

```toml
ANTHROPIC_API_KEY = "sk-ant-..."
```

`app.py` يقرأ من متغير البيئة أولاً، ثم من secrets — فيعمل محلياً وعلى السحابة بلا تعديل.

---

## ⚠️ قبل أن ترسل الرابط للأطباء

**١. المفتاح الذي ظهر في لقطة الشاشة سابقاً — احذفه وأنشئ غيره.**

**٢. راقب التكلفة.** كل سؤال استدعاء API. رابط عام بلا حماية يعني تكلفة غير محدودة. خيارات:
- ضع حد إنفاق في `console.anthropic.com`
- أو أبقِ الرابط خاصاً وشاركه فرداً فرداً

**٣. التحذير الأحمر جزء من التصميم.** كل chunk حالته `EXTRACTION_VERIFIED`. اللافتة التي تقول إن المحتوى غير مُراجَع طبياً هي شرط استخدام هذه الأداة، لا زينة. لا تُزلها قبل المراجعة الفعلية.

**٤. لا بيانات مرضى.** الواجهة تقول ذلك صراحة. لا يُدخل أحد بيانات مريض في مربع السؤال.

---

## رسالة مقترحة مع الرابط

> Dr. [Name],
>
> Following up on the sepsis reference project — there is now a working version
> you can try from your phone: [LINK]
>
> It covers all 129 statements of SSC 2026 and answers only from the guideline,
> with the statement number and a source link on every answer.
>
> Two things worth knowing before you try it:
>
> The content has been extracted and cross-checked against the source, but has
> not been clinically reviewed — that is the step I would value your input on.
>
> It has no patient data, so it will not tell you whether a particular patient's
> management is appropriate. Ask it what the guideline says and it will answer;
> ask it to judge a case and it will say it cannot.
>
> Any question that gets a wrong or misleading answer is the most useful thing
> you could send back.
>
> Still a personal, non-commercial project. No patient data involved.

---

## بعد المراجعة

عندما يوافق الطبيب على محتوى، غيّر في الـ chunk:

```python
review_status=ReviewStatus.PHYSICIAN_REVIEWED,
reviewing_physician="ICU consultant, Amiri Hospital",   # بلا اسم — اختار ذلك
last_reviewed_date="2026-XX-XX",
```

بوابة التحقق ترفض `PHYSICIAN_REVIEWED` بلا اسم **وبلا تاريخ** — فلا يمكن تعليم محتوى كمُراجَع دون أثر.

عندما تُراجَع كل الـ chunks، اللافتة الحمراء تُستبدل بإشارة إلى من راجع ومتى.
