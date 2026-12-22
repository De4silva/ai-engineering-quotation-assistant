"""Build a silent, explicitly labelled 4:45 project walkthrough in a cloud workspace.

Requires Python/Pillow with RAQM, DejaVu Sans and ffmpeg. This generates designed
frames, not a live screen recording. The optional UI image is a synthetic CI
screenshot with mocked external providers; that provenance is burned into video.
"""
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, features

ROOT = Path(__file__).resolve().parent
W, H = 1920, 1080
NAVY, BG, WHITE = '#142d45', '#f2f6fb', '#ffffff'
INK, MUTED, TEAL, BORDER, AMBER = '#142d45', '#536779', '#16788d', '#d3deea', '#f3b85b'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SCENES = json.loads((ROOT / 'storyboard.json').read_text())
assert features.check('raqm'), 'RAQM is required for correct Hebrew shaping'
assert sum(s['duration'] for s in SCENES) == 285

def font(n, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, n)

def txt(d, text, x, y, size=36, fill=INK, rtl=True, bold=False, anchor=None):
    d.text((x,y), text, font=font(size,bold), fill=fill,
           direction='rtl' if rtl else 'ltr', language='he' if rtl else 'en',
           anchor=anchor or ('ra' if rtl else 'la'))

def wrap(d, text, width, size):
    lines=[]; line=''
    for word in text.split():
        proposed=(line+' '+word).strip()
        if d.textlength(proposed,font=font(size),direction='rtl')>width and line:
            lines.append(line); line=word
        else: line=proposed
    return lines+[line] if line else lines

def para(d,text,x,y,width=1650,size=36,fill=INK):
    for line in wrap(d,text,width,size):
        txt(d,line,x,y,size,fill); y+=int(size*1.55)
    return y

def card(d, box, title, lines, accent=TEAL, title_size=39, body_size=33):
    x1,y1,x2,y2=box
    d.rounded_rectangle(box, radius=22, fill=WHITE, outline=BORDER,width=2)
    d.rounded_rectangle((x2-11,y1+24,x2-5,y2-24),radius=3,fill=accent)
    txt(d,title,x2-35,y1+25,title_size,accent,bold=True)
    y=y1+92
    for line in lines:
        y=para(d,line,x2-35,y,x2-x1-70,body_size)+15
    assert y <= y2+15, (title,y,y2)

def base(i,s):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,178),fill=NAVY)
    txt(d,'ENGINEERING QUOTATION ASSISTANT',70,30,26,'#81d9e4',False)
    txt(d,s['title'],1850,80,52,WHITE,bold=True)
    txt(d,f'{i+1:02d} / {len(SCENES):02d}',70,111,27,WHITE,False)
    d.rectangle((0,982,W,H),fill=NAVY)
    txt(d,'סקירה חזותית • נתונים סינתטיים • לא הקלטת מסך חיה',1850,1000,29,WHITE)
    txt(d,'DRAFT • 22 DEC 2026',70,1005,24,'#f3b85b',False)
    return im,d

def node(d,box,label,sub=None,fill=WHITE):
    d.rounded_rectangle(box,radius=18,fill=fill,outline=TEAL,width=3)
    x1,y1,x2,y2=box
    txt(d,label,(x1+x2)/2,y1+22,32,INK,rtl=False,anchor='ma',bold=True)
    if sub: txt(d,sub,(x1+x2)/2,y1+72,25,MUTED,rtl=False,anchor='ma')

def arrow(d,a,b,label=None):
    import math
    d.line((a,b),fill=TEAL,width=5)
    angle=math.atan2(b[1]-a[1],b[0]-a[0]); L=18
    p=[b,(b[0]-L*math.cos(angle-.45),b[1]-L*math.sin(angle-.45)),
        (b[0]-L*math.cos(angle+.45),b[1]-L*math.sin(angle+.45))]
    d.polygon(p,fill=TEAL)
    if label: txt(d,label,(a[0]+b[0])/2,(a[1]+b[1])/2-26,24,MUTED,False,anchor='ma')

def render(i,s):
    im,d=base(i,s); k=s['kind']
    if k=='intro':
        txt(d,'De4Silva',1850,235,44,TEAL,False,True,anchor='ra')
        txt(d,'לומד הנדסת AI',1850,303,34,MUTED)
        txt(d,'AI Business Assistant',1850,391,69,INK,False,True,anchor='ra')
        para(d,'תמחור שירותים הנדסיים והכנת הצעות מחיר מבוקרות',1850,505,size=47)
        card(d,(70,656,1850,917),'הערך העסקי המבוקש',[
            'פחות העתקה וחישוב ידני • שקיפות בהנחות • אישור לגרסה הנכונה',
            'החברה פיקטיבית; החיסכון בזמן ובטעויות טרם נמדד בעסק אמיתי.'
        ])
    elif k=='workflow':
        card(d,(990,220,1850,490),'01  מהנדס',['בחירת לקוח, שירותים וכמויות לחיוב','בחינה ואישור של גרסה שמורה'])
        card(d,(70,220,930,490),'02  אדמיניסטרציה',['הנחות לפי לקוח וקבוצת שירות','נוסח עברי, הגשה לבדיקה והפקת מסמך'])
        card(d,(70,535,1850,840),'כל שינוי מחייב גרסה ואישור מחדש',[
            'Draft  →  Pending Review  →  Approved',
            'PDF סופי וייצוא רק לגרסה המאושרת; אפשר להחזיר לתיקונים.'
        ])
        txt(d,'תחום ממוקד: הכנת הצעה • ללא תכנון מבנים או שרטוט הנדסי',1850,885,33,MUTED)
    elif k=='architecture':
        node(d,(650,210,1270,335),'Browser UI','Engineering / Administration')
        node(d,(70,415,620,555),'Supabase Auth','Signed role verification')
        node(d,(700,415,1220,555),'FastAPI on Render','Workflow / Decimal / Hebrew PDF')
        node(d,(1300,415,1850,555),'LangChain + Gemini','Read-only tools / structured output')
        node(d,(400,700,1000,840),'PostgreSQL + pgvector','Snapshots / audit / knowledge vectors')
        node(d,(1180,700,1780,840),'Google Drive API','Explicit approved-PDF export')
        arrow(d,(805,335),(390,415)); arrow(d,(960,335),(960,415))
        arrow(d,(620,485),(700,485)); arrow(d,(1220,485),(1300,485))
        arrow(d,(850,555),(750,700)); arrow(d,(1110,555),(1400,700))
        arrow(d,(1490,555),(910,700))
        txt(d,'GitHub: source + CI     |     Codespaces: cloud development',960,895,29,MUTED,False,anchor='ma')
        txt(d,'תרשים רכיבים לוגי; חיבור מסד הנתונים כרגע דורש שחזור',1850,935,26,'#995b00')
    elif k=='requirements-ai':
        card(d,(70,215,1850,420),'01  RAG',[
            '11 מסמכי ידע → 22 מקטעים → Gemini embeddings → pgvector',
            'מקורות עם גרסאות וציטוטים; תשובת חוסר מידע כשאין בסיס מתאים.'
        ],body_size=32)
        card(d,(70,443,1850,665),'02  LangChain: ארבעה כלים לקריאה בלבד',[
            'אחזור ידע • נתוני תמחור • חישוב • אימות',
            'כלי האחזור משתמש ב־API חיצוני; העוזר משולב ביישום, לא בוט הודעות.'
        ],body_size=32)
        card(d,(70,688,1850,921),'03  Pydantic + בדיקת מקור בשרת',[
            'מבנה מוגדר לתשובה או סירוב, עם מקור וציטוט מאומת.',
            'מבנה תקין אינו הוכחה לאיכות מלאה; נתוני כסף מצורפים בנפרד.'
        ],body_size=32)
    elif k=='requirements-platform':
        card(d,(70,220,1850,425),'04  Google Drive — אינטגרציה מקצה לקצה',[
            'OAuth • PDF מאושר • מזהה קובץ מתמשך • שימוש חוזר בייצוא',
            'בדיקת העלאה חיה היסטורית מתועדת; לאחר חידוש נדרשת העלאה חדשה.'
        ],body_size=32)
        card(d,(70,448,1850,660),'05  FastAPI',[
            'מסלולים להצעות, תהליך אישור, עוזר, PDF וייצוא.',
            'הרשאות וכללי עסק נאכפים בשרת, לא רק בממשק.'
        ],body_size=32)
        card(d,(70,683,1850,920),'06  Docker Compose או אירוח',[
            'Compose: יישום + PostgreSQL/pgvector; בדיקת התמדה לאחר restart.',
            'Render Free: אירוח לבדיקה עצמאית, עם זמני התעוררות ומגבלות מכסה.'
        ],body_size=32)
    elif k=='example':
        shot=ROOT/'ci-approved-desktop.png'
        if shot.exists():
            crop=Image.open(shot).convert('RGB').crop((490,300,1290,731))
            crop=crop.resize((1140,614),Image.Resampling.LANCZOS); im.paste(crop,(70,250))
            txt(d,'מקור: צילום בדיקת Chromium סינתטית ב־CI',1200,878,27,MUTED)
            txt(d,'תגובות ספק חיצוני מדומות; לא צילום חי מ־Render',1200,921,26,MUTED)
        card(d,(1250,220,1850,787),'תוצאה צפויה',[
            'סכום ביניים: 3,158.00 ₪',
            'מע״מ בדוגמה: 18%',
            'מע״מ: 568.44 ₪',
            'סה״כ: 3,726.44 ₪'
        ],body_size=34)
        txt(d,'Decimal • כללי עיגול מפורשים',1850,843,30,TEAL)
    elif k=='accounts':
        card(d,(70,230,930,625),'Engineering',[
            'engineer@example.com',
            'בחירת שירותים וכמויות',
            'אישור / בקשת תיקונים'
        ],body_size=35)
        card(d,(990,230,1850,625),'Administration',[
            'administration@example.com',
            'הנחות ונוסח ההצעה',
            'PDF וייצוא ל־Drive'
        ],body_size=35)
        para(d,'כתובות פיקטיביות לצורכי כניסה והדגמת תפקידים; לא שירות שליחת מייל.',1850,700,size=37)
        para(d,'נתוני לקוחות ומחירון סינתטיים • סיסמאות נמסרות למרצה בפרטיות',1850,823,size=34,fill=MUTED)
    elif k=='readme':
        d.rounded_rectangle((70,220,1100,890),radius=20,fill=WHITE,outline=BORDER,width=2)
        txt(d,'README.md — selected headings',110,250,35,TEAL,False,True)
        headings=['Current availability','Instructor access','Problem and scope','Approved workflow','Pricing and discount rules','Architecture choices','Required deliverables and grading tracker','Setup instructions']
        for j,line in enumerate(headings): txt(d,line,110,326+j*62,29,INK,False)
        card(d,(1150,220,1850,890),'מסירה מסודרת',[
            'קוד מקור + הוראות הרצה',
            'תרשים ארכיטקטורה + Compose',
            'Documentation.md',
            'מיפוי דרישות וראיות',
            'מדריך בדיקה עצמאי למרצה',
            'מצב זמינות גלוי בראש README'
        ],body_size=31)
        txt(d,'סיכום כותרות אמיתי; לפתיחת הקובץ המלא השתמשו בקישור בחבילת ההקלטה.',1850,926,27,MUTED)
    elif k=='challenges':
        card(d,(70,220,950,670),'קושי → פתרון ממומש',[
            'עיגול סכומים → Decimal',
            'אישור מיושן → גרסאות שמורות',
            'עברית ומספרים → RTL ועיצוב גופן',
            'ייצוא כפול → מזהה וקובץ מתמשכים'
        ],body_size=32)
        card(d,(1010,220,1850,670),'איכות: מדד עם מגבלות',[
            'סט בדיקה שמור: 11/12 התאמת סטטוס',
            'לא מדד דיוק סמנטי מלא',
            'סירוב־יתר מתועד במקרה H02',
            'סקירה סמנטית עצמאית טרם בוצעה'
        ],body_size=32)
        card(d,(70,710,1850,925),'פתוח לפני הגשה',[
            'כשל אימות מסד נתונים אחרי החלפת סיסמה; נדרש שחזור חיבור.',
            'חידוש אישורים ובדיקה חדשה של שתי הרשאות המשתמש, PDF והעלאה ל־Drive.'
        ],accent='#9c5700',body_size=31)
    elif k=='closing':
        txt(d,'צורך עסקי. AI מבוסס מקורות. תהליך מבוקר.',1850,269,49,INK,bold=True)
        para(d,'הדגמת הנדסת AI שמחברת ידע, חישוב והרשאות בתוך מוצר ממוקד.',1850,395,size=43)
        card(d,(70,563,1850,815),'לפני גרסת ההגשה',[
            'שחזור חיבור וחידוש אישורים → בדיקה חיה מלאה → הקלטת קריינות והגשה',
            'הסרטון הנוכחי הוא טיוטת סקירה חזותית; אינו הוכחת זמינות חיה.'
        ],accent='#9c5700',body_size=33)
        txt(d,'De4silva/ai-engineering-quotation-assistant',960,886,34,TEAL,False,anchor='ma')
    path=ROOT/'frames'/f'{i+1:02d}.png'; im.save(path)
    return path

def main():
    (ROOT/'frames').mkdir(exist_ok=True)
    frames=[render(i,s) for i,s in enumerate(SCENES)]
    listing=[]
    for frame,s in zip(frames,SCENES): listing += [f"file '{frame.as_posix()}'",f"duration {s['duration']}"]
    listing.append(f"file '{frames[-1].as_posix()}'")
    (ROOT/'concat.txt').write_text('\n'.join(listing)+'\n')
    subprocess.run(['ffmpeg','-y','-v','warning','-f','concat','-safe','0','-i',str(ROOT/'concat.txt'),
        '-t','285','-vf','fps=15','-c:v','libx264','-preset','fast','-crf','22',
        '-pix_fmt','yuv420p','-movflags','+faststart','-an',str(ROOT/'De4Silva_AI_Project_4m45_silent.mp4')],check=True)
    # Contact sheet uses 2 columns x 5 rows without gaps.
    compact=Image.new('RGB',(960,1350),'white')
    for j,p in enumerate(frames):
        thumb=Image.open(p);thumb.thumbnail((480,270));compact.paste(thumb,((j%2)*480,(j//2)*270))
    compact.save(ROOT/'contact-sheet.jpg')
    print(json.dumps({'frames':len(frames),'duration_seconds':285,'resolution':[W,H]}))

if __name__=='__main__': main()
