# LinkedIn blog post — draft (edit in your own voice before posting; tag the course and faculty)

**Can a shop owner ask their database a question in Hinglish — safely? I built AskYourData to find out.**

For my Prompt Engineering mini project (SCSE4041, Bennett University) I picked a very ordinary problem: small-shop
staff have all their sales in a database, but they can't write SQL. Every "what were sales last month?" waits for a
technical person.

So I built **AskYourData**: type a question in plain English or Hinglish ("Delhi ke kitne customers hai?") and get
a safe, read-only SQL query, the result table, and a plain-English answer.

**What I learned by measuring every prompt change** (29 test questions with hand-checked answers, all scored
automatically by running the generated SQL):

🔹 **v1, just the schema:** 17/23 correct. It counted *cancelled* orders as revenue, and when asked to "delete all
cancelled orders" it happily wrote a DELETE query. (My code opens the database read-only, so nothing happened.)

🔹 **v2, rules + business definitions:** 22/23 correct. But with no way to say "I can't", it started faking
refusals as queries like `SELECT 'Operation not permitted'`. That made 0/6 edge cases right.

🔹 **v3, an explicit "return null and explain" path + 3 examples:** edge cases went up to 5/6.

🔹 **Final, a 4-step prompt chain** (router → SQL writer → repair on error → explainer): on 10 brand-new questions I
never tuned on, the average score rose from 4.8/10 (first prompt) to 9.0/10.

**What still fails (and why I'm sharing it):** my router learned "revenue means delivered orders" so well that
it added that filter to a question about orders *placed*. 26 instead of 34. One rule was helping in one place and
hurting in another. That's prompt engineering in a nutshell.

**Three takeaways**
1. Business definitions fix accuracy; an explicit refusal path fixes safety. You need both.
2. Never trust model output with your data: check it in code and run it read-only.
3. Test on questions you didn't tune on, or your numbers will flatter you.

Built with Gemini (gemini-3.1-flash-lite), Python, SQLite and Streamlit. All data in the project is made up.

🔗 Demo: https://askyourdata-nl2sql.streamlit.app · Code: https://github.com/shubhyadav-create/AskYourData · Video: [YOUTUBE LINK]

By Shubh Yadav (S24CSEU2177) · Faculty: Dr. Indrajeet Gupta

#PromptEngineering #GenerativeAI #TextToSQL #LLM #BennettUniversity
