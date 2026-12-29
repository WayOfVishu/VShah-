# Legal and trust reference

This is an engineering checklist, not legal advice. Laws change and depend on location, audience and business size. Use the table to find which rules may apply, then **check the current official source** before stating a requirement to the user.

## 1. Trace the data first

Build this table from the code before writing any policy:

| Data | Collected where | Purpose | Stored where | Sent to | Kept for | Deleted how |
|---|---|---|---|---|---|---|

Look in forms, API handlers, database schemas, logs, cookies, `localStorage`, analytics, error reporting, email tools, payment tools, embedded media, remote fonts and AI APIs. Server logs usually contain IP addresses.

If a field has no purpose, recommend that it is not collected.

## 2. Find rules that may apply

Location of users matters as well as location of the business.

| Region | Start with |
|---|---|
| Canada | PIPEDA; provincial laws including Alberta PIPA, BC PIPA and Quebec Law 25; CASL for commercial email |
| European Union | GDPR; ePrivacy rules on cookies; consumer law on pricing and withdrawal; European Accessibility Act |
| United Kingdom | UK GDPR; PECR; consumer law |
| United States | FTC rules on deceptive practices, reviews and endorsements; CAN-SPAM; COPPA for children under 13; state privacy laws including California; ADA accessibility claims |

App stores, payment providers and API vendors add contract terms of their own.

## 3. Check each item

**Privacy policy**
- Matches the data table, names the types of recipients, and gives a contact
- Linked from the footer and from every form that collects personal data
- Has a real effective date

**Terms of service**
- Describes the real service, acceptable use, termination and payment terms
- Acceptance is recorded if the terms need to be binding

**Cookies and similar storage**
- Consent rules can cover `localStorage` and pixels, not only cookies
- Strictly necessary storage, such as a login session, is commonly exempt from consent but should still be disclosed
- Where consent is required, nothing non-essential loads first. Confirm in the network panel with a fresh profile
- Rejecting is as easy as accepting, and the choice can be changed later

**Forms**
- Consent boxes start unchecked, and marketing consent is separate from terms
- Each field is needed for the stated purpose

**Payments and refunds**
- Total price, including mandatory fees, appears before checkout
- Renewal price and date are clear, and cancelling is as easy as subscribing
- The refund policy does not remove rights that consumer law guarantees

**Email**
- Marketing messages identify the sender and include a working unsubscribe link
- Unsubscribe needs no login, and the send path honors it. Test it

**Children**
- Decide whether children are likely users. An "I am over 13" box is not parental consent
- Get legal review before collecting children's data

**Deletion requests**
- There is a route to ask, and someone receives it
- The process covers third parties and explains what must be kept

**Reviews and claims**
- Reviews come from real customers, and paid or connected reviewers are disclosed
- "Trusted by", user counts, rankings and performance figures have a source the owner can show

**Assets**
- Record the source and license for images, fonts, icons, audio and code
- Images from a web search are not licensed by default

**Dark patterns to remove**
- Prechecked options, guilt-based decline text, false countdowns or scarcity
- Hidden cancellation, disguised ads, costs added late in checkout

## 4. Writing policy text

1. Draft only from the data table and the owner's answers.
2. Mark unknowns as `TODO`, for example `TODO: retention period for support emails`.
3. Do not promise what the code does not do, such as "we never share data" beside an analytics script.
4. Label the draft for review. Do not publish it without the owner's approval.
