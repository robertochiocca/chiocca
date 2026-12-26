# Product signal policy

> **Roberto's decision of 2026-12-14.** It applies to the Brazilian product: what becomes an alert, when an alert stops being one and how each attempt is recorded. The policy decides only what the product shows: it changes no pre-registration, no sealed list and no evaluation. Language: an alert, not an accusation; when the company itself admits an error in its statements, the text says "irregularity admitted by the company" and uses no word that imputes a crime. [Português](../politica-de-sinais.md)

## 1. Entry

No signal becomes an alert in the product without passing a pre-registered test, done forward, on data no one has seen, against a simple reference (the naive rule, the most leveraged decile of each fiscal year, or leverage). Until then, it stays in the lab, marked as exploratory.

## 2. Only if it adds

A new signal only enters if the test shows that it adds to what is already in the product, by the criterion written in the card before running.

## 3. Exit written beforehand: v1 in study 2

- **The criterion** is that of study 2's secondary evaluation, in a session from 2027-05-31, as it stands in [study 2's pre-registration](study-2-preregistration.md), section 7.2, with nothing changed in it: the RD of a relevant restatement between the non-financial company-years in alert and not in alert, compared with the naive rule's by a paired bootstrap; "the engine separates better than the naive rule" only if the lower bound of the one-sided 95% interval of the difference is above zero.
- **Only if the result has both conclusions together, "positive association" and "the engine separates better than the naive rule"** (Roberto's decision of 2026-12-14), v1 stays as an alert in the product, with the test's numbers alongside.
- **In any other result**, v1 stops being an alert in the product when the result is published: "positive association" with no winner, "no evidence of association", and also "the engine separates better than the naive rule" without "positive association". This last one is the edge case: the two conclusions come from different intervals (that of the engine's RD and that of the difference between the engine's RD and the naive rule's), and one can come out without the other. The signals stay visible as description, with this sentence: "It was not shown that the engine separates better than a simple leverage rule." In the edge case, the sentence is different: "It was not shown that the companies in alert restate their financial statements more than the others." (Roberto's decision of 2026-12-24, because the old sentence would contradict the result). The exit criterion does not change: in the edge case, v1 stops being an alert all the same. Not shown does not mean useless, and the text does not say that v1 failed.
- **The primary evaluation** (after 2030-01-01, with the cases public by 2029-12-31) is descriptive under the pre-registration, section 7.1, and does not change this rule.
- **Only the product:** the rule decides what the product shows; it does not change study 2's pre-registration, the sealed list or the evaluation.

## 4. The alerts the product shows today

The same logic applies to any other product alert that is in a pre-registered test, by that test's criterion. Today, the product shows a single alert, engine v1's, in the "possible manipulation" family ([contracts](contracts.md), section 3):

| Alert | Which test it is in | Exit criterion |
| --- | --- | --- |
| Engine v1, non-financial companies: M > −1.78; DPO jump in the top decile of the fiscal year; implied interest above the year's average CDI plus 10 p.p. | Study 2: the secondary evaluation, from 2027-05-31 (section 7.2), and the primary, descriptive, after 2030-01-01 (section 7.1) | The one in section 3 of this page |
| Engine v1, financial companies: weight of non-recurring gains in the top decile of the fiscal year | Study 2: only the primary evaluation, descriptive; the secondary evaluates only non-financial companies (section 2 of the pre-registration) | No pre-registered test with a criterion covers this alert, and none is planned (Roberto's decision of 2026-12-14). With the badge on the official site, since 2026-12-25, it is description, with the "exploratory" badge, and raises no alert; it becomes an alert again only if it passes a pre-registered test. |

The rest of the investigation raises no alert: accruals, Altman Z'' and Piotroski F (context only), the document excerpts, the material facts and announcements as of the date, and the money map.

## 5. The signals tried for the Brazilian product

Everything is recorded, including what did not pass:

| Signal or rule | Test | Result | Document |
| --- | --- | --- | --- |
| Engine v1 | Study 1, fiscal years 2010 to 2023, with the rules fixed before the data | Did not beat chance in a descriptive test done after the result and gave more alarms per hit than the naive rule | [Study 1 results](results.md); [post-study 1 analyses](post-study-1-analyses.md) |
| Engine v1 | Study 2, fiscal years 2024 and 2025, forward; list sealed on 2026-11-21. The 2024 restatements were already public on that date. Two of them were seen in public documents during the search for cases, before the sealing, and none was computed. Those of 2025 only appear in the 2026 financial statements. | Under test | [Study 2 pre-registration](study-2-preregistration.md) |
| Engine v2 (outside the product) | Study 2 arm (amendment 5); list sealed on 2026-11-23 | Under test; the numbers inside the development sample are not a test | [Engine v2 pre-registration](engine-v2-preregistration.md); [in-sample](engine-v2-in-sample.md) |

## 6. The proof badge

Each product rule shows a badge: "tested", "under test" or "exploratory". The badge and the [State of Chiocca](https://robertochiocca.github.io/chiocca/estado-do-chiocca/) page have been on the official site since 2026-12-25, ahead of January 2027, which the policy had set (Roberto's decisions of 2026-12-24 and 2026-12-25). Today, v1's three rules for non-financial companies carry the "under test" badge, and the financial companies' rule, "exploratory"; none carries "tested". Next to v1's badge, the site says: "About half of the evaluated companies are in alert, and the engine did not beat chance in study 1." Each rule's badge comes from the `/estado-do-chiocca` route ([contracts](contracts.md), sections 3 and 6).
