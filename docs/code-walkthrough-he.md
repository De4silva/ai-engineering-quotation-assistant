# מפת קוד להקלטת הפרויקט — De4Silva

> עדכון קוד ובדיקות — 26.12.2026: שחזור קלטים לאחר פקיעת התחברות, עימוד PDF צפוף יותר ותיקוני מענה העוזר עברו 159 בדיקות בענן ללא דילוגים, Compose מלא ובדיקות Chromium, בגרסה `dbfb21de86cc3ded095adf767072488815e58ab0`. [פירוט, בדיקת הספק, פריסה ומגבלות](polish-closure-2026-12-26.md). אין להסיק מבדיקות קוד בלבד על נכונות כל תשובה; Drive נשאר בהמתנה.

> נקודת ביקורת — 24.12.2026: קובץ ה־PDF המקורי של ההצעה המאושרת, שנמסר כקובץ מצורף, עבר בדיקה חזותית של העברית, הטבלה והסכומים; [ראיות PDF](verification-hosted-pdf-2026-12-24.md). רציפות חיבור Drive בהמתנה לפי החלטת בעל הפרויקט. גרסת הקוד `0b2fe308694b09ff3c52ca41d787ec1e61accde4`, עם גבול הבקשות ההנדסיות במדיניות `source-bound-v4`, עברה 151 בדיקות בענן ללא דילוגים וכן 12 מתוך 12 בדיקות פלט במדגם פיתוח מוגדר, עם 6 מתוך 6 חתימות עקביות בין שתי חזרות. זה אינו מדד דיוק כללי; [מקור ותוצאות](assistant-stability-closure.md).

> נקודת ביקורת היסטורית — 23.12.2026: שחזור המסד, Gemini ובדיקת ה־PDF הושלמו. הסכמת Drive והאסימון חודשו ונפרסו; העלאה חדשה ושימוש חוזר נבדקו עם אירוע ייצוא יחיד. נותרו חלון בדיקת המרצה, הקלטה ובדיקת הסרטון ומסירה פרטית. רשימות קודמות של משימות חידוש הן היסטוריות. [ראיות](verification-renewed-drive-2026-12-23.md).

**להקלטה עצמה: השתמש ב[דף הקריינות הקצר](recording-cue-card-he.md). המסמך הזה הוא מפת העמקה.**

עודכן 23.12.2026: זהו פורמט ההגשה שנבחר — מעבר מוקלט בקבצי הפרויקט, עם קריינות של הסטודנט. תמונות ההדמיה נמצאות בחבילה שנמסרה בצ׳אט; הקישורים כאן פותחים קוד אמיתי ב־GitHub.

**זהו מעבר על הפרויקט עצמו, ולא סרטון מצגת.** פותחים קובץ אמיתי, מסמנים שורות, ומסבירים מדוע הן נכתבו ואיזו דרישה הן מממשות. נוצרו 18 הדמיות נאמנות של קטעי קוד ומסמכי מקור. אלו אינן תמונות מעורך חי: הטקסט, נתיבי הקבצים ומספרי השורות הועתקו בדיוק מגרסת GitHub ‏`bab23db5bc0d067f5a16e9d946940117f249b46a`.

עדכון ניווט בקוד — 26.12.2026: קישורי `assistant.py` ומספרי המיקוד להלן נשארים בגרסת `0b2fe308694b09ff3c52ca41d787ec1e61accde4`; קישורי `pdf_document.py` והקטע החדש על התאוששות ההתחברות מתייחסים לגרסת `b88621bfd0e38d2e8079776b40ad656af33fc92b`. מספרי השורות יכולים להיות שונים בהדמיות המקוריות. קישורי README והתיעוד בכרטיס 14 פותחים את הענף הראשי כדי להציג את מצב הפרויקט המעודכן; שאר קישורי ההדמיות נשארו מוצמדים לגרסת `bab23db5bc0d067f5a16e9d946940117f249b46a`. למצב הזמינות העדכני פתח את [README בענף הראשי](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/main/README.md), ולא צילום או סטטוס היסטורי.

## איך מגיעים לקוד בהקלטה

הדרך הקצרה היא ללחוץ על הקישור "פתח קוד ב־GitHub" בגלריה המצורפת. הקישור פותח את הקובץ ואת השורות המסומנות, בלי צורך בהרשאות למאגר הציבורי. הכינו לשוניות מראש והגדילו תצוגה עד שהקוד קריא. כדי להגיע דרך Codespaces: לחצו `Ctrl+P`, הקלידו את הנתיב המדויק, לחצו `Enter`, ואז `Ctrl+G` ומספר השורה. בחרו עם העכבר את שורות המיקוד. ודאו שהסביבה נמצאת בגרסה תואמת; שורות יכולות לזוז בגרסאות מאוחרות. ב־GitHub יש להשתמש ב־Preview עבור README ותרשים Mermaid.

התחילו במילים: "אציג בקצרה את הבעיה, ואז אראה בקוד איך מומשה כל דרישה." אין צורך לקרוא את הקוד שורה־שורה או את כל ה־README. הסבירו מה נכנס לפונקציה, מה היא עושה ומה הגבול שלה. התמונות נועדו לתרגול ולהכוונה; בהקלטה עדיף לפתוח את קבצי המקור עצמם.

## מסלול מוצע בתוך חמש דקות

| זמן | מה פותחים | מה מסבירים |
| --- | --- | --- |
| 00:00–00:15 | עמוד המאגר | אני De4Silva, לומד הנדסת AI; הבעיה היא תמחור הצעות לשירותי הנדסה והיעד הוא פחות עבודה ידנית וטעויות. אין חיסכון מדוד בעסק אמיתי. |
| 00:15–00:30 | README — תמונה 14 | היקף הפרויקט, תהליך העבודה וקישורי ההרצה והתוצרים. |
| 00:30–00:50 | Architecture ב־Preview — תמונה 16 | ממשק, FastAPI, Supabase, pgvector, LangChain/Gemini, PDF ו־Drive. |
| 00:50–01:25 | knowledge.py — תמונות 01–02 | חלוקה למקטעים, embeddings, אחזור מסונן ומקורות. קישור לקריאת ה־API נמצא בכרטיס 02. |
| 01:25–01:55 | assistant.py — תמונות 03 ו־05 | ארבעה כלים וסוכן LangChain אמיתי; כלי הידע משתמש ב־Gemini API. זה העוזר המשולב, לא בוט הודעות. |
| 01:55–02:15 | assistant.py — תמונה 04 | Pydantic: תשובה עם ראיות או חוסר מידע. בדיקת מקור נוספת נמצאת בתמונה 17. |
| 02:15–02:35 | pricing.py — תמונה 09 | הנחות ו־VAT מחושבים ב־Decimal, לא על ידי ה־LLM. |
| 02:35–02:50 | quotation_api.py — תמונה 07 | FastAPI, מודל קלט ותלות באימות ובמסד. |
| 02:50–03:15 | drive.py — תמונה 06 | אינטגרציה חיצונית: העלאת PDF; קיימים אישור ויומן לשימוש חוזר, בתמונה 18. |
| 03:15–03:30 | compose.yaml — תמונה 08 | שני שירותים, pgvector ונפח נתונים מתמשך. |
| 03:30–03:45 | catalog.py / מדריך המרצה — תמונה 13 | נתונים סינתטיים ושני חשבונות הדגמה; אין שליחת מיילים ללקוחות. |
| 03:45–04:00 | pdf_document.py — תמונה 11 | מסמך לקוח בעברית, RTL, גופנים ואישור לגרסה הסופית. |
| 04:00–04:20 | tests/test_pricing.py — תמונה 15 | קשיים: עיגול, הנחה חסרה, גרסאות וייצוא חוזר. להבחין בין בדיקות קוד לבדיקות ספק חיות. |
| 04:20–04:30 | README — Current availability | לומר ביושר מה עוד פתוח. לא מציגים בדיקת עבר כהוכחת זמינות נוכחית. |

נשארות 30 שניות למעברים או להדגמה אמיתית קצרה לאחר שחזור החיבור. אל תנסה להציג את כל 18 התמונות ברצף: תמונות 10, 12, 17 ו־18 הן השלמות טכניות ותשובות לשאלות. סך הזמנים כאן הוא 4:30, ללא הבטחה לקצב הדיבור האישי.

## גבולות ופרטים שצריך לדייק בהם

- הסכומים מגיעים מקוד ומנתוני קטלוג, לא מחיפוש סמנטי. אין אומדן רווחיות בלי נתוני עלות.
- משתמשי `engineer@example.com` ו־`administration@example.com` הם חשבונות כניסה שהוקמו ב־Supabase Auth. לקוחות `customerN@example.invalid` נוצרים כנתונים פיקטיביים בקטלוג. אין לבלבל בין שתי הקבוצות או להציג מיילים כערוץ אינטגרציה.
- האינטגרציה שנבחרה היא Drive. העוזר המשולב אינו בוט טלגרם, ואין צורך לטעון שקיים בוט כזה.
- יש שש דרישות חובה: RAG, LangChain וכלים עם API חיצוני, Pydantic, אינטגרציה חיצונית, FastAPI, ו־Compose או אירוח. תוצרי המאגר: קוד, README והוראות הרצה, תרשים ארכיטקטורה, Compose ותיעוד רכיבים/כלים/אינטגרציות/קשיים/החלטות; כולם ב־GitHub.
- הערכת 11/12 היא התאמת סטטוס בסט שמור, לא דיוק סמנטי מלא. בסקירה המתועדת קיימים H02 סירוב־יתר ו־K26 תשובה חלקית. סקירה עצמאית טרם בוצעה.
- עדכון 26.12.2026: לאחר תגובת 401 מאומתת, קלטים שלא נשמרו נשארים רק בזיכרון הלשונית. כניסה מחדש לאותו חשבון ותפקיד מאפשרת שחזור רק אחרי בדיקה שהגרסה, הסטטוס והשדות הניתנים לעריכה לא השתנו. אין שמירת אסימון קבועה, חידוש אוטומטי או הפעלה חוזרת של בקשה שנכשלה; רענון או סגירת הלשונית מאבדים קלטים שלא נשמרו. הבדיקות השתמשו בסביבת דפדפן פיקטיבית, לא בהתחברות חיה חדשה.
- עודכן 23.12.2026: חיבור המסד שוחזר ונבדקה זרימה חיה חדשה בשני התפקידים, כולל חישוב, AI, אישור, יצירת PDF והעלאה חדשה ל־Drive ושימוש חוזר. מפתח Gemini חודש ונבדק באפליקציה; המשתמש אישר שהעברית, הטבלה והסכום ב־PDF מוצגים כראוי. גם חידוש Drive ובדיקת העלאה חדשה ושימוש חוזר הושלמו. נותרו התאמת חלון הבדיקה לתוקף ההרשאה, הקלטה ומסירה פרטית. [ראיות התאוששות](verification-recovery-2026-12-23.md).
- הקלט רק חלונות קוד/תיעוד/ממשק בדיקה. אין צורך לפתוח מסכי סודות, קובצי `.env` או אסימוני OAuth. שמות משתני סביבה בקוד אינם ערכי הסודות.

## כל קטעי הקוד, המיקוד וההסבר

### 01 — RAG: חלוקת מסמכים למקטעים

דרישה: Mandatory 1

- [app/knowledge.py — שורות 51–70](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/knowledge.py#L51-L70)

**מה לסמן:** סמן את 51 להגדרות החלון והחפיפה, את 62 לחיתוך הטקסט ואת 65–66 למטא־דאטה של המקור.

**מה לומר:** כאן מסמך הידע מחולק למקטעים. נשמרים מקור, גרסה וסעיף, ויש חפיפה בין חלונות כדי לשמור על הקשר. המגבלה היא לפי מילים, ולא ספירת טוקנים מדויקת.

קוד/תיעוד משלים:

- [app/knowledge.py:141–156 — הפקת embeddings לפני שמירת המקורות](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/knowledge.py#L141-L156)

### 02 — RAG: אחזור ידע מתוך pgvector

דרישה: Mandatory 1

- [app/knowledge.py — שורות 181–200](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/knowledge.py#L181-L200)

**מה לסמן:** סמן את 190 לחישוב הדמיון, את 193 לסינון ואת 195 לדירוג ולהגבלה. הסף 0.55 הוא סף אחזור, לא אחוז דיוק.

**מה לומר:** כאן מתבצע חיפוש סמנטי. אחזור מוגבל לעד חמישה מקטעים, ממקורות פעילים ובהקשר השירותים שבהצעה. מוחזרים גם הטקסט ופרטי המקור לצורך ראיות.

קוד/תיעוד משלים:

- [app/knowledge.py:108–125 — קריאת API חיצונית ל־Gemini embeddings](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/knowledge.py#L108-L125)
- [app/assistant.py:95–99 — כלי הסוכן מפיק וקטור לשאלה ומפעיל את החיפוש](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/0b2fe308694b09ff3c52ca41d787ec1e61accde4/app/assistant.py#L95-L99)

### 03 — LangChain: ארבעת הכלים של העוזר

דרישה: Mandatory 2

- [app/assistant.py — שורות 115–136](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/0b2fe308694b09ff3c52ca41d787ec1e61accde4/app/assistant.py#L115-L136)

**מה לסמן:** סמן את ארבע שורות def ואת הרשימה בשורה 136. הסבר שזה עוזר בתוך היישום, ולא בוט טלגרם או שירות מייל.

**מה לומר:** אלו ארבעת הכלים שהסוכן מקבל: אחזור ידע, שליפת נתוני מחיר, חישוב ואימות. הכלים פועלים על ההצעה הנוכחית לקריאה בלבד; אין כלי שמאשר או מייצא הצעה.

קוד/תיעוד משלים:

- [app/assistant.py:88–110 — מימוש הכלים והקריאה ל־embedder](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/0b2fe308694b09ff3c52ca41d787ec1e61accde4/app/assistant.py#L88-L110)
- [app/knowledge.py:108–125 — ה־API החיצוני של כלי הידע](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/knowledge.py#L108-L125)

### 04 — Pydantic: תשובה מובנית ובדיקת עקביות

דרישה: Mandatory 3

- [app/assistant.py — שורות 29–43](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/0b2fe308694b09ff3c52ca41d787ec1e61accde4/app/assistant.py#L29-L43)

**מה לסמן:** סמן status בשורה 32, evidence בשורה 33 ואת model_validator בשורה 37. בשורות 39–42 נאכפת התאמה בין הסטטוס לראיות.

**מה לומר:** המודל חייב להחזיר מבנה קבוע: תשובה עם ראיות, או חוסר מידע עם סיבה. Pydantic דוחה שדות לא מוכרים ומצבים סותרים. זה לא מוכיח לבדו שהתוכן מדויק או מלא.

קוד/תיעוד משלים:

- [app/assistant.py:23–26 — מבנה ראיה: chunk_id וציטוט](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/0b2fe308694b09ff3c52ca41d787ec1e61accde4/app/assistant.py#L23-L26)

### 05 — הפעלת הסוכן ומבנה התשובה

דרישה: Mandatory 2 + 3

- [app/assistant.py — שורות 235–254](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/0b2fe308694b09ff3c52ca41d787ec1e61accde4/app/assistant.py#L235-L254)

**מה לסמן:** סמן create_agent בשורה 248, tools בשורה 249, ToolStrategy בשורה 251 ו־checked_result בשורה 254.

**מה לומר:** כאן נוצר סוכן LangChain בפועל. הוא מקבל מודל, כלים, הנחיית מערכת ואסטרטגיית פלט מובנה. התוצאה עוברת בדיקה נוספת לפני שהיא מוחזרת למשתמש.

קוד/תיעוד משלים:

- [app/assistant.py:179–223 — הנחיית המערכת וגבולות הסמכות](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/0b2fe308694b09ff3c52ca41d787ec1e61accde4/app/assistant.py#L179-L223)

### 06 — אינטגרציה חיצונית: העלאת PDF ל־Drive

דרישה: Mandatory 4

- [app/drive.py — שורות 89–109](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/drive.py#L89-L109)

**מה לסמן:** סמן את בדיקת הקיום בשורות 94–96 ואת בקשת POST בשורות 107–109. אלה קריאות HTTP בקוד, לא הבטחה שהאישורים תקפים כרגע.

**מה לומר:** זו הקריאה האמיתית ל־Google Drive. קודם נבדק אם הקובץ כבר קיים. אם לא, נשלחים מטא־דאטה ותוכן PDF בבקשת multipart. ייצוא הוא פעולה מפורשת של אדמיניסטרציה, ולא כלי של הסוכן.

קוד/תיעוד משלים:

- [app/export_service.py:11–20 — בדיקת תפקיד ואישור הנדסי לפני ייצוא](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/export_service.py#L11-L20)
- [app/drive.py:40–63 — ניהול בקשה מאומתת ושגיאות ספק](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/drive.py#L40-L63)

### 07 — FastAPI: מסלולים מאומתים להצעות

דרישה: Mandatory 5

- [app/quotation_api.py — שורות 152–170](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/quotation_api.py#L152-L170)

**מה לסמן:** סמן את route בשורה 152 ואת Depends(current_actor) בשורה 153. בשורה 169 מופיעה גם תלות במסד הנתונים.

**מה לומר:** FastAPI חושף יצירה, קריאה ועדכון של הצעה. פרטי המשתמש מתקבלים מתלות אימות בצד השרת, והפעולה מועברת לשכבת העבודה. לא מסתמכים רק על כפתורים בממשק.

קוד/תיעוד משלים:

- [app/main.py:132–149 — חיבור הנתיבים ליישום FastAPI](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/main.py#L132-L149)

### 08 — Docker Compose: יישום ומסד נתונים

דרישה: Mandatory 6

- [compose.yaml — שורות 1–19](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/compose.yaml#L1-L19)

**מה לסמן:** סמן db ושורת image, את volume בשורות 8–9 ואת web בשורה 16. כדי להראות את פקודת ההפעלה, עבור גם לשורה 38.

**מה לומר:** Compose מגדיר שני שירותים: מסד עם pgvector ויישום web. נפח אחסון שומר את נתוני המסד בין הפעלות. הסיסמה נקראת ממשתנה סביבה; הערך עצמו אינו בקובץ.

קוד/תיעוד משלים:

- [compose.yaml:35–48 — תלות בבריאות המסד, הפעלת Uvicorn והגדרת הנפח](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/compose.yaml#L35-L48)

### 09 — ליבת המוצר: הנחות, עיגול ומע״מ

דרישה: Business value / correctness

- [app/pricing.py — שורות 49–71](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/pricing.py#L49-L71)

**מה לסמן:** סמן את חסימת ההנחה החסרה בשורות 61–62, את נוסחת המחיר בשורות 64–65 ואת המע״מ בשורה 70.

**מה לומר:** את הכסף מחשב קוד רגיל, לא מודל שפה. הנחה חסרה אינה הופכת אוטומטית לאפס. כל שורה מעוגלת, אחר כך מחושב סכום הביניים והמע״מ לפי כללים מפורשים.

קוד/תיעוד משלים:

- [app/pricing.py:3–7 — ייבוא Decimal והגדרת יחידות העיגול](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/pricing.py#L3-L7)

### 10 — גרסאות: שינוי מבטל אישור קודם

דרישה: Workflow / engineering boundary

- [app/workflow.py — שורות 103–107](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/workflow.py#L103-L107)
- [app/workflow.py — שורות 199–209](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/workflow.py#L199-L209)

**מה לסמן:** סמן status=Status.DRAFT ו־approved_by=None בקטע הראשון. בקטע השני סמן את בדיקת תפקיד המהנדס והסטטוס Pending.

**מה לומר:** שינוי יוצר גרסת טיוטה חדשה ומנקה את האישור הקודם. מהנדס יכול לאשר רק גרסה שנשלחה לבדיקה. כך נשמר קשר בין התוכן שאושר לבין המסמך הסופי.

### 11 — PDF בעברית: גופנים וכיווניות

דרישה: Hebrew customer output

- [app/pdf_document.py — שורות 48–66](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/b88621bfd0e38d2e8079776b40ad656af33fc92b/app/pdf_document.py#L48-L66)

**מה לסמן:** סמן את add_font בשורות 54–55 ואת direction="rtl" בשורה 56. בשורה 62 רואים גופן גוף בגודל 10 עם ריווח שורות של 4.5 מ״מ. לבדיקת אישור לפני PDF סופי פתח גם את שורות 86–95.

**מה לומר:** המסמך ללקוח נוצר בעברית מהגרסה השמורה ודורש אישור הנדסי. כאן נטענים הגופנים ומופעל RTL. שיפרתי את ריווח השורות, התאים והסעיפים כדי למנוע עמוד כמעט ריק, בלי להקטין את גודל הגופנים או להסיר תוכן. מסמך ארוך עדיין מתחלק לעמודים.

בדוגמה פיקטיבית של ארבעה שירותים נשמרו כל התכולות, ההחרגות והתנאים בעמוד אחד במקום שניים, עם סכום סופי זהה של 4463.35 ₪. דוגמה של שירות אחד נשארה עמוד אחד, ודוגמה מורחבת של 15 שירותים נשארה שישה עמודים. אין להציג זאת כבדיקה חדשה של קובץ מהיישום החי; [ראיות פריסה ומגבלות](polish-closure-2026-12-26.md).

קוד/תיעוד משלים:

- [app/pdf_document.py:86–95 — אישור נדרש להפקת PDF סופי](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/b88621bfd0e38d2e8079776b40ad656af33fc92b/app/pdf_document.py#L86-L95)
- [app/pdf_document.py:123–152 — טבלה, סכומים, תכולות ותנאים](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/b88621bfd0e38d2e8079776b40ad656af33fc92b/app/pdf_document.py#L123-L152)

### 12 — אימות ותפקידים בצד השרת

דרישה: Role enforcement

- [app/auth.py — שורות 18–38](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/auth.py#L18-L38)

**מה לסמן:** סמן את jwt.decode ואת issuer/audience בשורות 27–29, ואת quotation_role בשורה 31. השתמש בספרייה קיימת; אין כאן מנגנון הצפנה חדש.

**מה לומר:** השרת מאמת את אסימון הכניסה ומפיק תפקיד ממטא־דאטה מאומת. המייל הוא מזהה חשבון הדגמה; הוא אינו מעניק הרשאה בעצמו. גם הסתרת כפתור לא מחליפה בדיקה בשרת.

קוד/תיעוד משלים:

- [docs/instructor-review.md:13–13 — שני חשבונות ההדגמה ואופן מסירת הסיסמאות](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/docs/instructor-review.md#L13-L13)

### 13 — נתונים פיקטיביים: לקוחות וחשבונות

דרישה: Synthetic emails and demo data

- [app/catalog.py — שורות 106–120](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/catalog.py#L106-L120)

**מה לסמן:** סמן את Fictional Customer בשורה 115 ואת כתובת הלקוח בשורה 116. בדף ההנחיות למרצה בשורה 13 מופיעים engineer@example.com ו־administration@example.com כמזהי כניסה בלבד.

**מה לומר:** זהו קוד יצירת הלקוחות הפיקטיביים: שמות וכתובות example.invalid, עם הנחות לדוגמה. אלה נתוני לקוחות, לא חשבונות הכניסה. שני משתמשי התפקידים נוצרו בנפרד ב־Supabase Auth.

קוד/תיעוד משלים:

- [docs/instructor-review.md:13–13 — כתובות engineer@example.com ו־administration@example.com; הסיסמאות נמסרות בפרטיות](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/docs/instructor-review.md#L13-L13)

### 14 — README: ההיקף ותהליך העבודה

דרישה: Required README / handoff

- [README.md — תהליך העבודה בענף הראשי](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/main/README.md#approved-workflow)

**מה לסמן:** פתח README במצב Preview ב־GitHub, ולא רק כתמונה. הצג Approved workflow ואז עבור לכותרות Architecture choices, Required deliverables ו־Setup instructions.

**מה לומר:** ה־README הוא נקודת הכניסה למאגר. כאן כתוב תהליך העבודה: בחירת שירותים, הנחות, חישוב, עזרה עם מקורות, אישור וייצוא. אחר כך אראה את קישורי ההרצה והתיעוד, בלי לקרוא את כל הקובץ.

קוד/תיעוד משלים:

- [README.md — מצב הזמינות הנוכחי](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/main/README.md#current-availability)
- [Documentation.md — תיעוד רכיבים, הרצה, החלטות וקשיים](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/main/Documentation.md)

### 15 — קשיים ובדיקות: עיגול והנחה חסרה

דרישה: Challenges / validation evidence

- [tests/test_pricing.py — שורות 15–24](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/tests/test_pricing.py#L15-L24)

**מה לסמן:** סמן את הסכומים הצפויים בשורות 18–19 ואת ההבדל בין None ל־"0" בשורות 21–24. קיום בדיקה בקוד אינו תחליף לתוצאת הרצה ב־Actions.

**מה לומר:** כדי לבדוק את כללי העיגול נבחרו סכומים קטנים שחושפים הבדל בין שיטות חישוב. הבדיקה הבאה מוודאת שהנחה חסרה נכשלת, בעוד אפס אחוז הוא החלטה תקפה.

קוד/תיעוד משלים:

- [docs/verification-semantic-review.md:7–16 — מגבלות הערכת הסוכן: סירוב־יתר H02 ובדיקה חלקית K26](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/docs/verification-semantic-review.md#L7-L16)

### 16 — ארכיטקטורה: מקור התרשים במאגר

דרישה: Architecture deliverable

- [docs/architecture.md — שורות 6–23](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/docs/architecture.md#L6-L23)

**מה לסמן:** בהקלטה פתח את הקובץ ב־GitHub Preview כדי להציג את התרשים המרונדר. כאן רואים את קוד Mermaid שממנו הוא נוצר. אין צורך להסביר תחביר Mermaid.

**מה לומר:** התרשים מפריד בין הממשק, האימות, השרת, מסד הנתונים והעוזר. חישוב ואישור נמצאים בתהליך העסקי. המודל משתמש בידע; ייצוא לדרייב הוא שירות נפרד.

### 17 — ראיות: בדיקת ציטוטים והצמדת סכומים

דרישה: Grounded answers / server checks

- [app/assistant.py — שורות 138–176](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/0b2fe308694b09ff3c52ca41d787ec1e61accde4/app/assistant.py#L138-L176)

**מה לסמן:** סמן את excerpt not in source בשורות 146 ו־164 ואת calculation(self.quote) בשורה 171. בשורות 148–149 מופעל תחילה הגבול לבקשות מזוהות לחישוב הנדסי. בשורות 150–157 רואים שכלל שמחזיר תשובה אינו מוחק סיבת חוסר מידע מהותית ואינו מחליף תשובה קיימת עם ראיות. כך אפשר להסביר את ההפרדה בין ידע סמנטי לחישוב כספי.

**מה לומר:** גם אחרי פלט מובנה השרת בודק שהכלים נקראו ושהציטוט מופיע במקור שנשלף. הסכומים מצורפים מחישוב השרת. עדיין נדרשת בדיקת רלוונטיות; התאמה מילולית אינה מוכיחה תשובה מלאה.

עדכון גבולות העוזר: בסקירה נמצאה תשובה שהתייחסה להנחה אך התעלמה מבקשה למרווחי עיגון באתר. בגרסת `source-bound-v4` נוסף [כלל מצומצם לבקשות לכמויות הנדסיות](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/0b2fe308694b09ff3c52ca41d787ec1e61accde4/app/answer_policy.py#L52-L64): בניסוחים מזוהים בעברית ובאנגלית מוחזר צורך בשיקול דעת הנדסי גם אם המודל בחר ציטוט מדיניות תקין. שאלות על יכולות העוזר ותכולת שירות נשארות במסלול הרגיל. זהו תיאור מנגנון הקוד, לא הצהרת הצלחה של ריצה חיה חדשה; צילומי ההדמיה המקוריים היסטוריים.

### 18 — מניעת ייצוא כפול: שימוש חוזר בקובץ

דרישה: Integration retries / persistence

- [app/export_service.py — שורות 54–72](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/export_service.py#L54-L72)

**מה לסמן:** סמן status == "complete" בשורה 59, reused=True בשורה 61 ו־upload_pdf בשורה 62. בדיקת שימוש חוזר אינה בדיקה להרשאה חדשה; לכך צריך קובץ חדש.

**מה לומר:** בקשת ייצוא חוזרת בודקת את הרשומה השמורה. אם הייצוא הושלם, מוחזר אותו קישור; אחרת מתבצעת העלאה באמצעות המזהה שנשמר מראש. נרשם גם אירוע ביקורת.

קוד/תיעוד משלים:

- [app/export_service.py:36–51 — שמירת מזהה הקובץ ותוכן ה־PDF לפני ניסיון העלאה](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/bab23db5bc0d067f5a16e9d946940117f249b46a/app/export_service.py#L36-L51)

### 19 — התאוששות מהתחברות שפגה: זיכרון הלשונית

זהו קטע קוד נוסף, ללא תמונת הדמיה חדשה. הוא משלים את ההסבר על קשיי ההתחברות ואינו דרישת חובה חדשה של הקורס.

- [app/static/app.js:29–59 — לכידת קלטים והטיפול ב־401](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/b88621bfd0e38d2e8079776b40ad656af33fc92b/app/static/app.js#L29-L59)
- [app/static/app.js:92–115 — בדיקת זהות וגרסה לפני שחזור](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/b88621bfd0e38d2e8079776b40ad656af33fc92b/app/static/app.js#L92-L115)

**מה לסמן:** שורות 33–36 שומרות קלטים וזהות הצעה בזיכרון בלבד; שורות 58–59 מחזירות למסך הכניסה. בשורות 95 ו־103 נבדקים אותו משתמש/תפקיד ואותה גרסה/סטטוס לפני השחזור. החלפת חשבון או שינוי ההצעה מבטלים את הקלטים הישנים.

**מה לומר:** אם פג תוקף הכניסה, המשתמש יכול להתחבר שוב בלי לאבד מיד את הקלטים בלשונית. לפני השחזור אני בודק מחדש את החשבון ואת ההצעה מול השרת. אני לא שומר סיסמאות או אסימונים לשימוש עתידי, ולא מפעיל שוב אוטומטית פעולה שנכשלה. סגירה או רענון של הלשונית עדיין מאבדים קלטים שלא נשמרו.

בדיקות Chromium עברו בסביבה פיקטיבית, יחד עם 152 בדיקות בענן ו־Compose מלא ב[ריצה 51966770047](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51966770047). אין להסיק מכך שהתחברות חיה חדשה או בדיקת Gemini בוצעו; [סיכום סגירה](polish-closure-2026-12-26.md).

## 20. שיפור תשובות לפי כשלים שנמדדו — הרחבה אופציונלית

פתח:

- [app/assistant.py:188–197 — כל חלק בשאלה דורש מקור מתאים](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/dbfb21de86cc3ded095adf767072488815e58ab0/app/assistant.py#L188-L197)
- [app/answer_policy.py:124–145 — סכום תוספת נסיעה חסר מול קיום מדיניות](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/dbfb21de86cc3ded095adf767072488815e58ab0/app/answer_policy.py#L124-L145)
- [סקירת כל ניסיונות הבדיקה](../evaluations/polish-review-v5.md)

משפטים לשינון: ״ציטוט אמיתי עדיין יכול לענות רק על חצי מהשאלה. לכן חידדתי שכל חלק צריך ראיה, ובשאלת יחידות צריך מקור שמגדיר מה סופרים.״ ״אם תוספת נסיעה אינה מוגדרת, המערכת מבקשת החלטה עסקית; היא לא מחליפה אותה במחיר הביקור ולא מניחה אפס.״

בבדיקת הבסיס נשמרו תשובה חלקית, סיווג שגוי ותקלות זמינות ואימות. התיקונים עברו 159 בדיקות בענן ללא דילוגים ב[ריצה 51968640516](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51968640516). את תוצאות ההשוואה עם Gemini מציגים לפי [דוח הליטושים](polish-closure-2026-12-26.md); אין להציג מדגם פיתוח כהוכחת דיוק לכל שאלה.

## עדכון למשפט על קשיי החיבור

אפשר לומר: ״היה פער בין סיסמת המסד לבין הערך בפריסה. בדקתי חיבור אמיתי, סנכרנתי את הסוד וביצעתי שוב את התהליך בשני התפקידים. לאחר חידוש Gemini התקבלה גם שגיאת זמן המתנה אחת; בדיקה חוזרת הצליחה, ובאפליקציה בדקתי תשובה עם מקור וסירוב לשאלה הנדסית ללא מידע.״ אין לטעון שהוכחה הסיבה הפנימית לתקלה הזמנית אצל הספק. חידוש Drive ובדיקתו הושלמו; חלון הבדיקה, ההקלטה והמסירה הפרטית עדיין פתוחים.

