# The reasons rule

> Written and pushed on 2026-12-25, before reading the reason of any case. It holds for the cards BR-EXP-006, BR-EXP-007 and BR-EXP-008 of the Brazil laboratory. Once pushed, it does not change.

Two questions, from two messages by Roberto of 2026-12-25:

1. Why did the company file the same annual statements (DFP) again?
2. Why did the prior year's number come out corrected in the next document?

The answers separate what may be a problem from what is only form or only a new standard. No signal, alert or ingredient of these companies is computed or looked at before the reading ends.

## 1. The DFP filed again (BR-EXP-007)

**The cases.** The company-years evaluated in study 1, from 2012 to 2022, with a new version of the DFP in the 12 months after the cutoff, as in [new data](new-data.md). If there was more than one new version in that window, all of them are read.

**What is read.** The field "Motivo de Reapresentação" (reason for refiling), which the CVM site (ENET) shows at the top of the document.

**The three classes.**

- **Changes a number, a note or the auditor's report.** The reason says that a number, a statement, a note to the statements or the auditor's report changed, came in or was replaced. One of them is enough, even if the reason also mentions a matter of form.
- **Form only.** The reason says what changed, and none of it is in the first class: signature, declaration, annex, proposal or registration data. The management report, the performance comments and the opinions of the fiscal council and of the audit committee count as annexes. The capital composition, the dividends table and the identification of the company or of the auditor count as registration data. A note or the auditor's report sent again only for a missing signature or a defective file is also form, if the reason says so.
- **Reason not stated.** The field is empty or does not say what changed. "In response to a CVM letter", "voluntary refiling" and "correction", with nothing else, stay here.

**When in doubt,** the class that keeps counting holds: between the first and the second, the first; between the second and the third, the third.

**With more than one new version,** one in the first class is enough for the case to be in it. Otherwise, one with no stated reason is enough for the case to be in the third. Only the case in which all of them are form is "form only".

**What changes.** Only the class "form only" stops counting as a problem in the filing, in the choice and in the measurement. If the case also had another of the outcome's five things, it keeps counting because of it.

**The 80%.** A case counts as read and classified when the site opened the document, the field was there and the case received one of the three classes, including that of reason not stated. If this holds for fewer than 80% of the cases, the DFP filed again leaves the outcome entirely, in both periods. The share of cases with a stated reason is published alongside.

## 2. The corrected number (BR-EXP-006 and BR-EXP-008)

**The cases.** Three sets, all of company-years evaluated in study 1:

- the falls in the annual restatement of fiscal years 2010 to 2016;
- the quarters restated downward of fiscal years 2011 to 2016;
- the quarters restated downward of fiscal years 2018 to 2022.

**What is read.** The notes to the statements of the document that brought the corrected number. In the annual restatement, it is the next fiscal year's DFP, in the version used in the count. In the quarter, it is the quarterly statements (ITR) of the same quarter of the next year, in the version the CVM keeps. If more than one quarter of the fiscal year fell, the first of them is read.

**The four classes.**

- **New accounting standard or policy.** The note says that the prior period's number was redone because the company started using a new standard (pronouncement, interpretation, law or regulator's rule) or changed an accounting policy or criterion.
- **Error correction.** The note says that the number was wrong, or that the change corrects an error.
- **Another reason.** The note gives another reason: for example, corporate reorganization, purchase or sale of a business, discontinued operation or the end of an acquisition's price allocation.
- **Not stated.** The note was read and does not say why the number changed, or does not even say that it changed.

**The reason that counts** is the one the note links to the change in the prior period's net income or equity. Moving an amount from one account to another, without changing either of them, only counts when it is the only reason given, and then it is "another reason".

**With more than one reason:** if there is an error, it is "error correction"; without an error, but with another reason besides the standard, it is "another reason". Only the case in which the note gives this reason alone stays in "new accounting standard or policy".

**When in doubt,** the class that keeps counting as an event holds.

**What changes.** Only "new accounting standard or policy" stops counting as an event, with the same rule in the three uses: the learning (BR-EXP-008), the choice and the measurement (BR-EXP-006). The company-year stays in the count, without the event. In the learning, a company-year with both the annual fall and the quarter only stops counting if both are in this class.

**The 80%.** A case counts as read and classified when the notes were downloaded, the text could be extracted and read, and the case received one of the four classes, including that of not stated. If this holds for fewer than 80% of the cases in any of the three sets, the classification is not used in any. Then fiscal year 2012 leaves the learning and the choice entirely, and the measurement stays as it was. The share of cases with a stated reason is published alongside.

## 3. How it is read

- A program (`chiocca/v2/motivos.py`) finds in the notes the passages with correction words and shows each one with its page. The AI agent reads these passages, puts the case in a class and stores the literal passage, the page and the document number. It only organizes what the text says.
- The same program classifies the same texts by words alone. This decides nothing: it serves to count in how many cases the two readings agree.
- The documents, the pages and the table with the passages stay in the private repository, on the same day, because they may carry people's names. Only counts by class and by fiscal year come out in public, with the mask: 0 appears as 0, and 1 to 4, as "fewer than 5".
- **Limit:** the reading sees one document per case. A reason explained in another document, or in words outside the program's list, appears as not stated.
- **What had already been seen:** to find the field on the site, the agent opened a few documents of companies outside the cases. In one of them it read the reason: "Retificação do Relatório da Administração" (correction of the management report).
