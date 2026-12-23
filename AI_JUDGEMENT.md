# AI judgment

**Where AI helped:** I used Claude. It wrote the cleaning code, SQL queries, experiment code, dashboard and memo draft. I ran them step by step in Colab and deployed the app.

**How I checked it:** I ran each cell and read the output. On the live app, the 00-04 filter (separate pandas code) gave the same AOV, on-time %, margin per order and repeat rate as the SQL answers Q4, Q5, Q6 and Q8.

**Where AI was wrong:** Its first answer-table code printed net GMV as 3.21238e+07, which lost digits. The code was changed to write the full numbers. It also gave a command with a relative path (app.py) that failed because Colab was in another folder.
