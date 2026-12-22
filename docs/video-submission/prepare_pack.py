"""Create the offline recording aid, narration and handoff guide."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
scenes=json.loads((ROOT/'storyboard.json').read_text())
def mm(t): return f'{t//60:02d}:{t%60:02d}'

intro='''# תסריט הגשה — Engineering Quotation Assistant

**אורך הסרטון: 4:45 דקות; נשארות 15 שניות מתחת למגבלת חמש דקות.**
מוכן לקריינות בגוף ראשון עבור De4Silva, לומד הנדסת AI. התאימו ניסוח לקול ולידע שלכם; אל תצהירו שהבנתם קוד שלא עברתם עליו. אין כאן טענה לפיתוח ללא סיוע AI.

## לפני הקלטה או הגשה

זו **סקירה חזותית מעוצבת, לא הקלטת מסך חיה**. מסך היישום הוא צילום מבדיקת Chromium סינתטית ב־CI, עם ספקים חיצוניים מדומים. יתר המסכים הם תרשים וכרטיסי הסבר שנבנו לתצוגה. צילום הבדיקה אינו ראיה לזמינות הנוכחית של Render.

נכון ל־22.12.2026, כשל אימות מסד הנתונים אחרי החלפת סיסמה עדיין פתוח. אין להגיש את הסרטון כהוכחה שהמוצר זמין כעת. נדרשים שחזור חיבור, חידוש אישורים ובדיקת שתי הרשאות המשתמש, PDF והעלאה חדשה ל־Drive. יש לעדכן את התסריט והווידאו אחרי התיקון, או להשאיר גילוי נאות אם מגישים במצב זה. בדיקת קישור חוזר לא מוכיחה שהרשאת Drive חדשה עובדת.

קצב מכוון: בערך 125 מילים לדקה. שמות טכנולוגיות ומספרים דורשים תרגול. אפשר לשנות ניסוח, אך חייבים לשמור את מגבלת חמש הדקות ואת ההבחנה בין מימוש, בדיקות היסטוריות ותקלה פתוחה.

## קריינות לפי שעון הסרטון
'''
script=intro+'\n'
for s in scenes:
    script+=f"### {mm(s['start'])}–{mm(s['start']+s['duration'])} | {s['title']}\n\n{s['narration']}\n\n"
script+='''## קישורים שנפתחים בבדיקה עצמאית

- [המאגר הציבורי ו־README](https://github.com/De4silva/ai-engineering-quotation-assistant)
- [תרשים הארכיטקטורה](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/main/docs/architecture.md)
- [כל דרישות הקורס והראיות](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/main/docs/requirements-traceability.md)
- [Documentation.md](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/main/Documentation.md)
- [מדריך בדיקה עצמאית למרצה](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/main/docs/instructor-review.md)
- [ראיות בדיקה חיה היסטוריות](https://github.com/De4silva/ai-engineering-quotation-assistant/blob/main/docs/verification-hosted-review.md)
- [המערכת בענן — בכפוף לתקלה הנוכחית](https://ai-engineering-quotation-assistant.onrender.com)

## הכנה לשאלות בראיון

| שאלה | תשובה מדויקת וקצרה |
| --- | --- |
| מה ה־AI עושה מעבר לטופס ומחשבון? | מאחזר היקפי שירות, החרגות ונהלים עם מקורות, ומתאם ארבעה כלים עבור ההצעה הנוכחית. |
| למה לא לתת למודל לחשב? | מחיר דורש עקביות ובדיקה מדויקת. Decimal מחשב; המודל אינו מקור המחיר. |
| איפה RAG? | 11 מסמכים, 22 מקטעים, embeddings של Gemini, pgvector, אחזור מסונן והפניה למקור. |
| מה Pydantic לא מבטיח? | מבנה תקין וציטוט מאומת אינם מבטיחים רלוונטיות או שלמות סמנטית. |
| מה משמעות 11/12? | התאמת סטטוס בסט בדיקה שמור, לא אחוז דיוק כללי. נשארו סירוב־יתר וסקירה עצמאית. |
| איך מונעים אישור לגרסה לא נכונה? | שינוי יוצר גרסה חדשה; PDF וייצוא דורשים את הגרסה המאושרת הנוכחית. |
| האם זה מוצר לתכנון הנדסי? | לא. הוא מתמקד בשירותים שנבחרו על ידי מהנדס ובהצעת המחיר שלהם. |
| האם נמדד חיסכון? | לא בעסק אמיתי; זה יעד עסקי לבדיקה עתידית. |
| האם השתמשת בעוזר AI לפיתוח? | כן. הכנת הפרויקט נעשתה בסיוע עוזר AI; עליי להבין, לבדוק ולהסביר את ההחלטות והמגבלות. |
| מה עוד פתוח? | אימות מסד נתונים, חידוש אישורים ובדיקה חיה אחרי החידוש; חזרה והגשה. |

## ייחוס ומקורות

תוכן מבוסס על שני מסמכי הקורס שסופקו ועל הקוד והתיעוד הציבוריים, גרסת main ‏16e6a42b60e73382a59ca498a790bada60c675ba. תצלום הממשק: `tmp/final-browser/approved-desktop.png` בסביבת העבודה בענן; נתוני בדיקה פיקטיביים, תגובות ספק מדומות. הקובץ המקורי נכלל בחבילת ההפקה בשם `ci-approved-desktop.png`. לא נחשפו הגדרות סודות או פרטי כניסה בסרטון.
'''
(ROOT/'Narration_HE.md').write_text(script)

guide='''# מתחילים כאן — חבילת סרטון 4:45

## מה כבר הוכן

- `De4Silva_AI_Project_4m45_silent.mp4`: סרטון שקט, 1920×1080, אורך 4:45. אין בו קול או הקלטת מסך חיה.
- `Narration_HE.md`: תסריט בעברית לפי השעון, קישורים ותרגול שאלות לראיון.
- `Record_Voice_HE.html`: כלי דפדפן להוספת הקול שלכם בזמן שהסרטון רץ, עם טלפרומפטר מסונכרן. אין צורך בהתקנת סביבת פיתוח.
- `storyboard.json`, `build_video.py`, `prepare_pack.py`: מקורות ההפקה, לעריכה ולהרצה בענן. `ci-approved-desktop.png`: צילום הבדיקה ששימש בסרטון.
- `contact-sheet.jpg`: תצוגת כל עשרת המסכים לביקורת מהירה.

## הפעולות שלכם

1. הורידו וחלצו את החבילה. פתחו את `Record_Voice_HE.html` בדפדפן במחשב.
2. בחרו בתוך הדף את קובץ ה־MP4 המצורף. לחצו הפעלה לתרגול, והקריאו פעם אחת בלי הקלטה.
3. רק כשמוכנים: לחצו **התחלת הקלטה** ואשרו גישה למיקרופון. אחרי ספירה של שלוש שניות הסרטון וההקלטה מתחילים. אין שימוש במצלמה.
4. דברו בקול שלכם מול הווידאו הרץ. הטקסט מוצג ליד הסרטון ומתעדכן בכל מקטע. הפסקת תרגול אינה מעלה שום דבר לרשת.
5. בסיום לחצו על קישור ההורדה שנוצר. קובץ ההגשה יהיה WebM עם הסרטון והקול שלכם. שמרו אותו, נגנו ובדקו קול, תמונה ואורך. הכלי אינו ממיר ל־MP4.
6. אם אתר הקורס דורש MP4 דווקא, בצעו המרה בכלי שכבר עומד לרשותכם או בקשו עזרה בהמרה; אין לרשום מחדש בלי לבדוק מה נתמך באתר הקורס.

אם הדפדפן חוסם גישה למיקרופון מקובץ HTML מקומי, או אינו תומך `captureStream` ו־`MediaRecorder`, הכלי יראה הודעה. במקרה כזה הציגו את ה־MP4 והקליטו אותו עם הקול בעזרת כלי צילום המסך שכבר זמין לכם. אין להחליף את אזהרת המיקרופון בהעלאת סודות או קוד אישי לאתר לא מוכר.

הכלי נבדק לבניית קבצים ולתחביר JavaScript, אך **לא הוקלט ונוגן בו קול מהמיקרופון שלכם**. יש לבצע ניסיון של כמה שניות ולוודא גם את קובץ ההורדה לפני הקלטה מלאה. כדאי להשתמש באוזניות ולהקליט בחדר שקט. אם הקול מאחר, צמצמו ניסוח והקליטו מחדש; אין צורך למלא את כל 4:45 במילים.

## מה אסור להסיק מהסרטון

הוא סקירה חזותית עם מסך CI סינתטי, לא הוכחה למערכת חיה כעת. תקלה באימות PostgreSQL עדיין פתוחה אחרי החלפת הסיסמה. נדרשים שחזור חיבור, חידוש אישורים ובדיקת תהליך חי חדשה, כולל העלאת קובץ חדש ל־Drive. יש גם מגבלת תוקף ל־OAuth במצב Testing. בדיקות אוטומטיות ובדיקות ספק חיות אינן אותו דבר.

לפני ההגשה הסופית: לתקן ולרענן את גילוי הנאות בסרטון; להשלים חזרה; לבדוק מהו פורמט הווידאו שמקבל הקורס; למסור למרצה קישור למאגר ולמערכת ופרטי כניסה בשני התפקידים **באופן פרטי**. אין להכניס סיסמאות לסרטון, ל־README ציבורי או לקובץ ה־ZIP הזה.

## מעבר על הדרישות

| זמן | דרישות והדגמה |
| --- | --- |
| 00:00–00:28 | היכרות, בעיה, תחום וערך עסקי מוגדר |
| 00:28–01:00 | תפקידים, תהליך ואישור גרסה |
| 01:00–01:38 | ארכיטקטורה וגבולות סמכות |
| 01:38–02:20 | RAG, LangChain וארבעה כלים, API חיצוני, Pydantic, הסבר העוזר |
| 02:20–02:52 | Drive, FastAPI, Docker Compose ואירוח |
| 02:52–03:20 | צילום בדיקה סינתטי ודוגמה כספית |
| 03:20–03:40 | חשבונות פיקטיביים והרשאות |
| 03:40–04:00 | README וכל התוצרים הנדרשים ב־GitHub |
| 04:00–04:28 | קשיים, פתרונות, מגבלות הערכה והתקלה הפתוחה |
| 04:28–04:45 | ערך אישי ותנאי סיום לפני הגשה |

## בנייה מחדש בענן

Python עם Pillow ו־RAQM, גופן DejaVu Sans ו־ffmpeg נדרשים. הריצו בסביבת ענן:

```bash
python build_video.py
python prepare_pack.py
```

יש לשמור את שמות הקבצים הנלווים ואת ה־storyboard באותה תיקייה. אורכי המקטעים קבועים ל־285 שניות ונבדקים בבנייה.
'''
(ROOT/'START_HERE_HE.md').write_text(guide)

template='''<!doctype html>
<html lang="he" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>De4Silva — הוספת קריינות</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#edf3f8;color:#142d45;font:18px/1.7 system-ui,sans-serif}header{background:#142d45;color:white;padding:20px 4vw}h1{margin:0;font-size:29px}main{max-width:1550px;margin:auto;padding:24px}button,.download{background:#16788d;border:0;color:white;padding:12px 20px;border-radius:8px;font:inherit;cursor:pointer;margin:6px}button:disabled{opacity:.45;cursor:default}input{font:inherit;max-width:100%}.notice{background:#fff2d8;border-right:5px solid #bf7600;padding:12px 18px;border-radius:8px}.layout{display:grid;grid-template-columns:1.45fr 1fr;gap:22px;margin-top:20px}video{width:100%;background:#142d45;border-radius:12px}.panel{background:white;padding:20px;border-radius:12px}#prompt{font-size:24px;line-height:1.9;min-height:280px}#status{white-space:pre-wrap;font-weight:700}#sceneTitle{color:#16788d}small{font-size:15px}a{color:#126c84}#download{display:none}#download.ready{display:inline-block;color:white;text-decoration:none}.timer{font-variant-numeric:tabular-nums;font-size:26px}#steps{margin-top:24px}details{background:white;padding:16px;border-radius:10px;margin-top:16px}summary{cursor:pointer;font-weight:700}#fullText p{border-bottom:1px solid #dbe4ec;padding:10px 0}footer{font-size:15px;margin-top:28px;color:#536779}@media(max-width:950px){.layout{grid-template-columns:1fr}#prompt{font-size:22px}}
</style>
<header><h1>הסרטון מוכן. נשאר להקליט את הקול שלך.</h1><div>Engineering Quotation Assistant · De4Silva · 4:45</div></header>
<main>
<p class="notice">טיוטת סקירה חזותית, לא הקלטת מסך חיה. מסך היישום הוא בדיקת CI סינתטית. כשל אימות מסד הנתונים טרם נפתר — לפני הגשה נדרשים תיקון ובדיקה חיה חוזרת.</p>
<label>1. בחרו את הסרטון המצורף: <input id="file" type="file" accept="video/mp4,video/webm"></label>
<div class="layout"><section><video id="video" controls playsinline preload="metadata"></video>
<div><button id="record" disabled>2. התחלת הקלטה</button><button id="pause" disabled>השהיה</button><button id="stop" disabled>סיום ושמירה</button></div>
<div id="status" role="status" aria-live="polite">בחרו את קובץ הסרטון. אפשר לתרגל בעזרת כפתור הנגינה, ללא מיקרופון.</div>
<a id="download" class="download" download="De4Silva_AI_Project_with_voice.webm">3. הורדת הסרטון עם הקול</a>
<small>הקול אינו נשלח לשרת. נשמר קובץ WebM במחשב אחרי שלוחצים הורדה. בדקו שהקורס מקבל WebM.</small>
</section><aside class="panel"><div class="timer" id="timer">00:00 / 04:45</div><h2 id="sceneTitle"></h2><div id="prompt"></div><p><small>הטלפרומפטר אינו מוקלט; רק הסרטון והקול שלך נכללים. התאימו את הניסוח לקצב הדיבור שלכם.</small></p></aside></div>
<details id="steps"><summary>ניסיון קצר והוראות שימוש</summary><ol><li>לפני הקלטה מלאה: הקליטו כמה שניות, לחצו סיום ושמירה, הורידו ונגנו. ודאו שהקול נשמע ושהתמונה תקינה.</li><li>לתחילת הסרטון מחדש ולהקלטה מלאה לחצו שוב התחלת הקלטה. אחרי ספירה של שלוש שניות ההקלטה מתחילה.</li><li>אשרו מיקרופון בלבד. אין צורך במצלמה, בחשבון או בסיסמה.</li><li>הקלטה מסתיימת אוטומטית בתום הסרטון. אל תסגרו לשונית לפני הורדת התוצאה.</li><li>לאחר שמירה נגנו את הקובץ ובדקו אורך קטן מחמש דקות. אם נשמרה הקלטה קודמת, הקישור מוחלף בהקלטה החדשה.</li><li>אם תכונת ההקלטה אינה נתמכת או הרשאת המיקרופון חסומה, השתמשו בכלי צילום המסך הזמין לכם עם קובץ ה־MP4 הזה. הפיתוח והפריסה של הפרויקט נשארים בענן.</li></ol></details>
<details><summary>התסריט המלא</summary><div id="fullText"></div></details>
<details><summary>README, ארכיטקטורה ובדיקת המרצה</summary><ul><li><a target="_blank" rel="noopener noreferrer" href="https://github.com/De4silva/ai-engineering-quotation-assistant">README והקוד הציבורי</a></li><li><a target="_blank" rel="noopener noreferrer" href="https://github.com/De4silva/ai-engineering-quotation-assistant/blob/main/docs/architecture.md">תרשים הארכיטקטורה</a></li><li><a target="_blank" rel="noopener noreferrer" href="https://github.com/De4silva/ai-engineering-quotation-assistant/blob/main/docs/requirements-traceability.md">דרישות הקורס והראיות</a></li><li><a target="_blank" rel="noopener noreferrer" href="https://github.com/De4silva/ai-engineering-quotation-assistant/blob/main/docs/instructor-review.md">מדריך בדיקה עצמאי למרצה</a></li></ul><p>פרטי כניסה נמסרים בפרטיות. הקישורים נפתחים רק בעקבות לחיצה שלכם.</p></details>
<footer>נוצר ב־22.12.2026. הכלי נבדק לתחביר וליצירת קבצים; הקלטת המיקרופון בפועל דורשת ניסיון אצלכם. התוכן הוא חומר הכנה לימודי, ולא טענה לזמינות חיה או לחיסכון עסקי מדוד.</footer>
</main>
<script>
const scenes=__SCENES__;
const $=id=>document.getElementById(id),v=$('video');
let sourceUrl=null,outputUrl=null,mic=null,capture=null,rec=null,chunks=[],busy=false;
const fmt=s=>`${Math.floor(s/60).toString().padStart(2,'0')}:${Math.floor(s%60).toString().padStart(2,'0')}`;
const say=s=>$('status').textContent=s;
function update(){const t=v.currentTime||0;const s=scenes.find(s=>t>=s.start&&t<s.start+s.duration)||scenes[scenes.length-1];$('timer').textContent=`${fmt(t)} / ${fmt(Number.isFinite(v.duration)?v.duration:285)}`;$('sceneTitle').textContent=s.title;$('prompt').textContent=s.narration;}
v.addEventListener('timeupdate',update);v.addEventListener('loadedmetadata',update);
scenes.forEach(s=>{const p=document.createElement('p');const h=document.createElement('strong');h.textContent=`${fmt(s.start)} — ${s.title}`;p.append(h,document.createElement('br'),document.createTextNode(s.narration));$('fullText').append(p);});
$('file').addEventListener('change',()=>{if(busy)return;const f=$('file').files[0];if(!f)return;if(sourceUrl)URL.revokeObjectURL(sourceUrl);sourceUrl=URL.createObjectURL(f);v.src=sourceUrl;$('record').disabled=false;say('הסרטון נטען. אפשר לתרגל תחילה ללא הקלטה.');});
function tracksOff(){if(mic)mic.getTracks().forEach(t=>t.stop());if(capture)capture.getTracks().forEach(t=>t.stop());mic=null;capture=null;}
function idle(){busy=false;$('file').disabled=false;$('record').disabled=!sourceUrl;$('pause').disabled=true;$('stop').disabled=true;v.controls=true;$('pause').textContent='השהיה';}
function finish(){if(rec&&rec.state!=='inactive'){v.pause();rec.stop();$('pause').disabled=true;$('stop').disabled=true;say('מסיים ושומר את הסרטון…');}}
$('record').addEventListener('click',async()=>{
 if(busy)return;
 if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder||!(v.captureStream||v.mozCaptureStream)){say('הדפדפן אינו תומך בהקלטה הדרושה. אפשר להפעיל את ה־MP4 ולהשתמש בכלי צילום המסך הזמין לכם.');return;}
 busy=true;$('record').disabled=true;$('file').disabled=true;$('download').classList.remove('ready');
 try{
   v.pause();v.currentTime=0;mic=await navigator.mediaDevices.getUserMedia({audio:true,video:false});
   for(let n=3;n>0;n--){say(`ההקלטה תתחיל בעוד ${n}…`);await new Promise(r=>setTimeout(r,1000));}
   await v.play();await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
   capture=(v.captureStream||v.mozCaptureStream).call(v);
   // Some browsers expose the video track only after playback has progressed.
   for(let i=0;i<20&&capture.getVideoTracks().length===0;i++)await new Promise(r=>setTimeout(r,50));
   if(!capture.getVideoTracks().length)throw new Error('לא התקבל ערוץ וידאו מהדפדפן. השתמשו בכלי צילום מסך זמין.');
   const combined=new MediaStream([...capture.getVideoTracks(),...mic.getAudioTracks()]);
   const mime=['video/webm;codecs=vp9,opus','video/webm;codecs=vp8,opus','video/webm'].find(t=>MediaRecorder.isTypeSupported(t));
   if(!mime)throw new Error('הדפדפן אינו תומך ביצירת קובץ WebM.');
   rec=new MediaRecorder(combined,{mimeType:mime,videoBitsPerSecond:3500000});chunks=[];
   rec.ondataavailable=e=>{if(e.data.size)chunks.push(e.data);};
   rec.onstop=()=>{const b=new Blob(chunks,{type:rec.mimeType});if(outputUrl)URL.revokeObjectURL(outputUrl);outputUrl=URL.createObjectURL(b);$('download').href=outputUrl;$('download').classList.add('ready');tracksOff();idle();say('ההקלטה מוכנה. הורידו ונגנו את הקובץ כדי לבדוק קול, תמונה ואורך.');};
   rec.onerror=e=>{say('אירעה שגיאת הקלטה. נסו הקלטת ניסיון קצרה או כלי צילום מסך זמין.');finish();};
   rec.start(1000);v.controls=false;$('pause').disabled=false;$('stop').disabled=false;say('מקליט את הווידאו ואת הקול שלך. הטלפרומפטר אינו נכלל בקובץ.');
 }catch(e){v.pause();tracksOff();idle();say(`לא ניתן להתחיל: ${e.message||e.name}`);}
});
$('pause').addEventListener('click',async()=>{if(!rec)return;try{if(rec.state==='recording'){v.pause();rec.pause();$('pause').textContent='המשך';say('הסרטון וההקלטה בהשהיה.');}else if(rec.state==='paused'){await v.play();rec.resume();$('pause').textContent='השהיה';say('ממשיך להקליט.');}}catch(e){say('לא ניתן להמשיך את הנגינה. סיימו ושמרו את הניסיון.');}});
$('stop').addEventListener('click',finish);v.addEventListener('ended',finish);
window.addEventListener('beforeunload',e=>{if(busy){e.preventDefault();e.returnValue='';}});
update();
</script></html>
'''
(ROOT/'Record_Voice_HE.html').write_text(template.replace('__SCENES__',json.dumps(scenes,ensure_ascii=False)))
print('Created narration, handoff guide and offline voice recorder.')
