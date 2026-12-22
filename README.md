# שטיינזלץ — מאגר מקומי ומחולל PDF

מאגר עצמאי של **ביאור שטיינזלץ בעברית** במהדורת William Davidson Edition - Hebrew של ספריא, מתוך מהדורת מתנאל של הוצאת קורן ירושלים. אין תלות ב־API, בחיבור לאינטרנט, ב־Sefaria או באתר הדף היומי בזמן יצירת הספרים: כל קובצי המקור והגופנים הדרושים כלולים בריפו.

## מצב הנתונים — 21.12.2026

| מדד | ערך |
|---|---:|
| מסכתות במסלול ברכות–נידה שנרשמו בקטלוג | 40 |
| קובצי ביאור עם רישיון מתאים שנשמרו | 37 |
| עמודי מקור עם תוכן | 5,349 |
| קובצי מקור שטרם ניתן לכלול | 3 |
| עמוד מקור ריק באופן צפוי (נזיר לג ע״ב) | 1 |

הנתונים הם עותקים מדויקים של יצוא ספריא הרשמי, ללא המרה או שינוי של הטקסט, עם תיעוד הרישיון ו־SHA-256 לכל קובץ ב־[manifest.json](manifest.json). הסדר הוא סדר הדף היומי, מברכות ועד נידה. **אין כאן טענה שהמהדורה זהה בכל תו לפירוש שבאתר daf-yomi.com או למהדורה מודפסת מסוימת.**

- **שקלים:** קובץ המהדורה המדויקת אותר אבל המטא־דאטה שלו מציין `license: unknown`. פורטל הדף היומי מציג ביאור עם הצהרת רישיון כללית לבבלי; נדרש אישור מפורש למהדורת הירושלמי המדויקת לפני הפצה.
- **קינים ומידות:** לא נמצא יצוא מקביל של הביאור המדויק. גם דוגמאות בפורטל הדף היומי מציינות שאין טקסט שטיינזלץ זמין. לא מילאנו בפירוש אחר.
- **נזיר לג ע״ב:** העמוד המודפס מוקדש לתוספות ואין בו גמרא; הריק במקור צפוי. ה־PDF מסמן זאת, ללא טקסט חלופי.
- **תמיד:** מערך המקור מכיל תוכן מכה ע״ב עד לג ע״ב; אינדקסי ההקדמה הריקים אינם מוצגים כגמרא.
- מקור הנתונים: [Sefaria-Export](https://github.com/Sefaria/Sefaria-Export). ראו גם [בדיקת פורטל הדף היומי](docs/DafYomi-source-audit.md).

## מבנה

```text
data/
  Seder Zeraim/Berakhot/source.json
  Seder Moed/Shabbat/source.json
  Seder Moed/Eruvin/source.json
  ...
  Seder Tahorot/Niddah/source.json
manifest.json
scripts/
  verify_data.py       # אימות מקומי של הקבצים והמטא-דאטה
  generate.py          # מחולל PDF עצמאי, לכל המסכתות הזמינות
  package_shas.py      # אימות ואריזת כל הספרים ל-ZIP
  import_snapshot.py   # אופציונלי: שחזור נתונים חסרים מהיצוא הסטטי
fonts/                 # גופני Liberation 2.1.5 ורישיון OFL
examples/              # דוגמאות וספרים מלאים של מסכת שבת בלבד
verification/          # דוחות אימות מהרצה במאק
build/                 # ספרים מלאים שנוצרים מקומית (לא נשמרים ב-Git)
```

## שלוש חלופות לבדיקה — מסכת שבת בלבד

כולן מציגות בדיוק את אותם שישה עמודי מקור (ב ע״א עד ד ע״ב), כולל הדגשת לשון הגמרא, עברית מימין לשמאל, סימניות וחיפוש טקסט. להפקה הנוכחית נבחר עיצוב A (classic) כברירת מחדל; אפשר לשנות אותו בכל הרצה.

| חלופה | מאפיינים | תצוגה קצרה | שבת מלאה |
|---|---|---|---|
| A — classic | שני טורים, גופן ספר 12pt; דומה לקובץ הראשון | [PDF לדוגמה](examples/Seder%20Moed/Shabbat/Shabbat-classic-preview.pdf) | [568 עמודים](examples/full/Shabbat-classic-full.pdf) |
| B — reader | טור אחד, 14pt ומרווח גדול; לקריאה נוחה | [PDF לדוגמה](examples/Seder%20Moed/Shabbat/Shabbat-reader-preview.pdf) | [785 עמודים](examples/full/Shabbat-reader-full.pdf) |
| C — compact | שני טורים, גופן Sans 10.5pt; חיסכון בנייר | [PDF לדוגמה](examples/Seder%20Moed/Shabbat/Shabbat-compact-preview.pdf) | [484 עמודים](examples/full/Shabbat-compact-full.pdf) |

| A | B | C |
|---|---|---|
| ![A](examples/gallery/classic.png) | ![B](examples/gallery/reader.png) | ![C](examples/gallery/compact.png) |

[דוחות אימות](verification/) — 37 קובצי מקור אומתו, 3 עיצובי שבת מלאים נוצרו ונבדקו, ובדיקת הפקה של עמוד ראשון לכל 37 המסכתות עברה במאק.

## מהדורת הש״ס המקומית — classic v1

כל 37 המסכתות הזמינות (5,349 עמודי מקור בעלי תוכן) הופקו במאק עם חסימת פעולות רשת של Python.

- [מהדורת ההפצה להורדה](https://github.com/MeiRR17/Steinsaltz/releases/tag/shas-classic-v1)
- [דוח הפקה לפי מסכת](verification/shas-classic-v1-report.json)
- [סיכום אימות ו-SHA-256 של הארכיון](verification/shas-classic-v1-summary.json)
- שלוש המסכתות שלא נכללו מתועדות לעיל ובדוח; אין להשלים את הכיסוי על ידי הצגת מהדורה אחרת כשטיינזלץ.

## התקנה חד־פעמית במאק

```bash
git clone https://github.com/MeiRR17/Steinsaltz.git
cd Steinsaltz
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

התקנת התלות הראשונית דורשת אינטרנט (או wheel מקומי); מכאן ואילך אין צורך באינטרנט כלל. את קובצי המקור אין צורך להוריד שוב לאחר שכפול הריפו. הקוד אינו מבצע בקשות רשת במהלך הרינדור.

## אימות ובנייה

```bash
# אימות כל 37 הקבצים לפי SHA-256, מהדורה, רישיון, נתונים וכיסוי
.venv/bin/python scripts/verify_data.py

# דוגמה קצרה של שישה עמודי מקור
.venv/bin/python scripts/generate.py --book Shabbat --style classic --preview-sides 6 --output-dir examples

# בדיקת הפקה עם חסימת פעולות רשת של Python
.venv/bin/python scripts/offline_smoke.py --book Shabbat --style classic --preview-sides 1

# מסכת שבת כולה
.venv/bin/python scripts/generate.py --book Shabbat --style classic

# כל המסכתות הזמינות, בסדר הקטלוג, עם חסימת רשת
.venv/bin/python scripts/offline_smoke.py --book all --style classic --output-dir build/shas-v1 --report build/shas-v1/report.json

# יצירת ארכיון מאומת
.venv/bin/python scripts/package_shas.py --report build/shas-v1/report.json --output build/releases/Steinsaltz-Shas-classic-v1.zip --summary build/releases/summary.json
```

אפשר לבחור `reader` או `compact` במקום `classic`. קובצי ה־PDF המלאים נשמרים ב־`build/Seder .../Tractate/`. קובץ התוצאה מועבר לשם רק אחרי אימות פלט. בדיקת ה־PDF כוללת ספירת תווים נראים בכל עמוד מקור, התאמת סימניות, פתיחה מחדש של הקובץ והשוואה לאחר השמירה (פירוק Unicode קנוני NFD משווה אות וניקוד לצורת התצוגה השקולה; סוגריים מקובצים בגלל שיקוף RTL; סימני פורמט בלתי נראים אינם נספרים). בדיקה זו מגלה איבוד או תוספת של תווים אבל אינה הוכחת זהות סדר תווים או ביקורת טקסטואלית של מהדורה.

לשחזור אופציונלי של קבצים שנמחקו, ורק כאשר יש אינטרנט, ניתן להריץ `python3 scripts/import_snapshot.py`. כלי זה מוריד קבצים סטטיים מהמקור הרשמי ומסרב לקבל קובץ עם checksum שונה או להחליף נתונים קיימים בעלי hash שונה.

## זכויות ושימוש

הביאור: הרב עדין אבן ישראל שטיינזלץ, מהדורת ויליאם דיוידסון בעברית מתוך מהדורת מתנאל, קורן ירושלים; דיגיטציה: ספריא. הקבצים שהוכנסו מסומנים במקור **CC BY-NC**. ההפצה במאגר וה־PDF מיועדים לשימוש לא מסחרי בכפוף לייחוס ולתנאי הרישיון. אין לייחס רישיון כזה לספרים או למהדורות אחרות שלא נבדקו. לפרטים ראו [RIGHTS.md](RIGHTS.md). הגופנים תחת SIL OFL 1.1; רישיון הגופנים נמצא בתיקיית fonts.

## Offline combined volumes

Build six seder volumes and one combined partial collection from the verified classic report:

```sh
.venv/bin/python scripts/merge_volumes.py --report build/shas-v1/report.json --output build/volumes-v2
```

The collection excludes Shekalim, Kinnim and Middot. See verification/volumes-v2.json.
