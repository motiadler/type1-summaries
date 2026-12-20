---
description: Fetch, summarize, verify and build one Type One Talks food video. Usage: /new-video <url-or-id> [slug] [eval]
argument-hint: <url-or-id> [slug] [eval]
---

הוסף לאתר סיכום של הסרטון: $ARGUMENTS

הארגומנט הראשון הוא הסרטון. השני (לא חובה) הוא ה-slug באנגלית, למשל `fruit`. אם המילה `eval` מופיעה, זו הרצת הערכה: כתוב את הסיכום ל-`evals/runs/<slug>.json` במקום ל-`data/videos/`, ואל תבנה את האתר.

עבוד בשלבים. בסוף כל שלב דווח בשורה אחת מה יצא. בכשל: עצור ודווח, ואל תעקוף.

1. **חומר גלם:** `python scripts/fetch.py <id>`. דווח: סוג הכתוביות (manual/auto), מספר שורות, פריימים ו-sheets. אם YouTube חוסם, עצור. לא מנסים שוב מיד, ולא משנים את ההשהיות.
2. **בדיקה מקדימה:** האם הסרטון באמת עוסק באוכל? אם לא, כתוב failure מסוג `not_food` ועצור.
3. **סיכום:** הפעל את ה-skill `summarize-video`. **בהרצת eval אסור לפתוח את `data/videos/<slug>.json` של אותו סרטון:** זו התשובה הנכונה, וקריאה שלה מבטלת את המדידה. מותר להשתמש בשני סיכומי הייחוס האחרים כדוגמה. התוצר: `<slug>.json`, `work/<id>/screen_candidates.txt` ותמונות ב-`docs/img/`.
4. **אימות ערכי מסך:** הפעל את ה-subagent `screen-verifier` על `work/<id>/`. כל שורה שנדחתה: חזור לפריים, תקן את הסיכום או הסר את הטענה. לעולם לא מוסיפים בעצמך שורה ל-`screen.txt`.
5. **בדיקת נאמנות:** `python scripts/check_fidelity.py <slug.json> work/<id>/transcript.txt work/<id>/screen.txt`. כל כשל: פתח את המקור בחותמת הזמן. אם הסיכום טעה, תקן. אם המקור סותר את עצמו, סמן `reviewed` עם הסבר גלוי בדף. הרץ שוב עד 0 כשלים, אבל לא יותר מ-3 סבבים. מה שנשאר עובר למשתמש.
6. **verification:** מלא את השדה בסיכום עם התוצאות האמיתיות (מספר הבדיקות, מה עבר, דחיות של ה-verifier), `reviewed_by_human: false` ו-`checked_at`.
7. **בנייה:** (לא בהרצת eval) `python scripts/build_site.py`. עדכן ב-`data/catalog.json` את `status` ל-`draft`.
8. **סיכום למשתמש:** טבלה קצרה עם מספר הפריטים והמתכונים, בדיקות שעברו, דחיות, ופריטים לבדיקה ידנית (סתירות, שמות לא ברורים מהכתוביות). בהרצת eval: הרץ גם `python scripts/compare.py evals/runs/<slug>.json data/videos/<slug>.json` והצג את התוצאה.
9. **עצור.** אל תבצע commit ואל תבצע push. המשתמש עובר על הסיכום ב-`python -m http.server 8000 -d docs`, מסמן `reviewed_by_human: true`, ומבצע commit ו-push בעצמו.
