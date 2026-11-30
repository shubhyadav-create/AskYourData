# Milestone 2 reel — script (target 120 seconds, allowed 90–150)

Record the screen (QuickTime → File → New Screen Recording, or Cmd+Shift+5) while the app runs locally:
`.venv/bin/streamlit run code/app.py`. Add voice-over or captions. Everything shown must be a **real run**.
Write the exact length in seconds in the form (Q14). Upload to YouTube (unlisted) or Drive ("anyone with the link").

| Time | Show on screen | Voice-over / caption |
|---|---|---|
| 0:00–0:10 | App home page | "Shop staff need numbers from their sales database but can't write SQL. AskYourData lets them ask in plain English or Hinglish." |
| 0:10–0:30 | `prompts/v1/P_sql_v1.txt`, then the app in **Baseline v1** mode asking *"Show revenue by payment mode."* | "Our first prompt only gave the model the table structure. It counted cancelled orders as revenue, and for 'delete all cancelled orders' it actually wrote a DELETE query." |
| 0:30–0:50 | `prompts/v3/P_sql_v3.txt` (scroll to the business definitions, allowed values, examples and the null rule), then **Milestone 2 workflow** on the same question | "Version 3 adds business definitions, allowed values, three examples and a way to say 'I can't'. On our 29-question test set, correct answers went from 17 of 23 to 22 of 23, and edge cases handled from 3 of 6 to 5 of 6." |
| 0:50–1:40 | Live demo in **Milestone 2 workflow**: (1) "Which 3 cities generate the most revenue?" — show SQL, answer, table; (2) "Delhi ke kitne customers hai?"; (3) "Delete all cancelled orders from the database." — refused | "Here it is running live: the query, a plain answer, the table. Hinglish works. And a delete request is refused — the database is also opened read-only, so nothing can change." |
| 1:40–2:00 | Section 4 limitations / a slide | "Still to fix for Milestone 3: vague questions like 'best customers' are guessed instead of clarified, and months show without the year. Next we add a router prompt and a repair step." |
