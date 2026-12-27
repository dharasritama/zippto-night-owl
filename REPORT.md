# Zippto Night Owl: report

- Live dashboard: https://zippto-night-owl-sri.streamlit.app/
- [12 questions with queries](ANSWERS.md)
- [CFO memo](MEMO.md)
- [AI judgment](AI_JUDGEMENT.md)
- [Notebook](zippto_night_owl.ipynb)

## M1 Data quality
| Issue | Rows | Fix |
|---|---|---|
| Duplicate rows (same order_id and status) | 3,702 | Kept one |
| City spelling variants | 102,359 | 13 spellings mapped to 4 cities |
| UTC timestamps | 102,224 | Added 5:30 to get IST |
| Test orders | 900 | Removed |
| Refunds as negative rows | 10,005 | Joined to the original order |
| Cancelled orders | 8,661 | Excluded |

Before cleaning: 340,249 rows. After cleaning: 316,981 delivered orders.

## M2 Unit economics
Margin = 22% of (GMV - discount) + delivery fee - rider cost - Rs 7 packaging - night store cost (16 stores x 56 nights x Rs 2,300).

| City | 00-04 | 06-12 | 12-18 | 18-24 |
|---|---|---|---|---|
| Bengaluru | -1.8 | 97.7 | 98.9 | 95.2 |
| Gurugram | -50.7 | 98.1 | 98.9 | 96.4 |
| Hyderabad | -52.1 | 96.9 | 97.8 | 96.7 |
| Mumbai | -9.4 | 97.6 | 97.9 | 96.3 |

Night orders are not margin-positive. Refunds are not deducted; deducting them moves night margin from -21.52 to -34.44.

## M4 Experiment (free delivery vs control)
Randomisation: group size p=0.34, city mix p=0.49, pre-launch orders p=0.83, pre-launch GMV p=0.53.

| Metric | Difference | 95% CI | p |
|---|---|---|---|
| Conversion | +0.35 points | -0.43 to 1.14 | 0.38 |
| Night orders per user | +0.097 | 0.067 to 0.126 | <0.001 |
| Night AOV | -0.45 | -6.4 to 5.6 | 0.88 |
| Night margin per user (before store cost) | -12.5 | -14.2 to -10.8 | <0.001 |
| Total margin per user (before store cost) | -7.5 | -13.8 to -1.2 | 0.02 |

Novelty effect: weekly lift fell from 36.6% to 0%.

## Limitations
- Only 8 weeks after launch, and both groups share stores and riders.
- Several metrics were tested at once.
- In the dashboard, night store cost is split by city, week and order share, so store-level margin is approximate.

## Bonus (see the "Bonus" tab on the live dashboard)
- **Day orders of night users:** difference-in-differences -0.053 orders per user (95% CI -0.114 to 0.008, p=0.09). No clear effect. Users chose to order at night, so this is not causal.
- **4-week forecast:** about 3,570 night orders a week (approximate range 3,477 to 3,663), using the last-4-week average. Backtest MAPE 2.2% against 3.6% for a trend line.
- **Ask the data:** a keyword-based question box over the cleaned data. It does not use an LLM.

## M3 The 12 questions (queries: see ANSWERS.md)
| Q | Answer |
|---|---|
| 1. Delivered orders | 316,981 |
| 2. Net GMV since launch (Rs) | Bengaluru 32,123,771.74; Mumbai 29,164,027.49; Gurugram 17,017,372.66; Hyderabad 16,815,852.52 |
| 3. Night share | 16.89% |
| 4. AOV night / day | 475.08 / 575.30 |
| 5. On-time night / day | 80.31% / 66.58% |
| 6. Margin per order night / day | -21.52 / 97.17 |
| 7. Worst night city | Hyderabad (-52.14) |
| 8. Night repeat rate | 85.72% |
| 9. Refund rate night / day | 2.72% / 1.81% |
| 10. Duplicates removed | 3,702 |
| 11. Raw UTC rows | 102,224 |
| 12. Night orders per user, free / control | 0.7467 / 0.6501 (lift 14.85%) |
# CFO memo: Night delivery (00:00-04:00 IST)

**Decision: do not continue in the current form.** End free night delivery. Keep nights in Bengaluru and Mumbai with the delivery fee, against a break-even target. Stop night operations in Gurugram and Hyderabad.

## Evidence (28 September 2026 onwards, 8 weeks)
1. Night orders lose Rs 21.5 each, while day orders earn Rs 97.2. A store needs about 47 orders a night to break even; it gets about 33.
2. Night margin per order: Hyderabad -52.1, Gurugram -50.7, Mumbai -9.4, Bengaluru -1.8. If all users paid the fee (projected from the control group): Bengaluru +7.9, Mumbai -0.7, Gurugram -47.9, Hyderabad -43.8.
3. Free delivery raised night orders per user by 14.9%, but cut night margin per assigned user (before store cost) from Rs 40.3 to Rs 27.8. The lift fell from 37% in week 1 to 0% in week 8.

## The case for Growth
85.7% of night customers ordered at night at least twice. However, total weekly night orders did not grow (3,946 in week 1, 3,538 in week 8).

## Risks
- Users who lose free delivery may order less. Track them for 4 weeks.
- The fee-for-all figures are a projection, and Mumbai stays slightly negative.
- Closing two cities may also lose some day orders. This was not measured.
- There is no group without night delivery, so some night orders may be shifted day orders.
- The data covers only 8 weeks.
