# Missing business information (needed before launch)

Each item below is either hidden or shown as a dashed "To be confirmed" tag until supplied.
Add the values in `config/site.json` unless noted, then `npm run build`.

| # | Item | Where it appears | Status now |
|---|---|---|---|
| 1 | Business WhatsApp number | Header/footer, floating button on phones, contact page, forms | **Done:** +971 55 555 1818. Forms send through WhatsApp. |
| 2 | Official email address | Contact page, footer, privacy policy, structured data | **Done:** info@roadone.ae |
| 3 | Phone number | Footer, contact page, structured data | **Done:** +971 55 555 1818 (same as WhatsApp). |
| 4 | Working hours (AR + EN) | Contact page, footer, structured data | **Done:** Monday – Saturday, 8:00 AM – 6:00 PM |
| 5 | Trade licence / legal entity number | — | **Not needed** (business decision). Nothing shown. |
| 6 | Official logo | Header, footer, favicon, app icon, social images, structured data | **Done:** official file supplied; traced to a vector with the logo's own gradient. An original vector file from the designer would be a small upgrade, not a blocker. |
| 7 | Exact English trade name per licence | Everywhere "Road One Tax Consultancy" appears | Brief says it is for design purposes only until checked |
| 8 | Domain confirmation | Canonical URLs, sitemap, structured data | **Done:** https://roadone.ae confirmed. |
| 9 | Instagram handle | Footer, contact page, form notice | **Done:** @roodone.tax confirmed. |
| 10 | Street address | Contact page | Brief says publish city only until confirmed. Showing "Abu Dhabi, UAE". |
| 11 | Licensed activities | All service pages | Confirm every advertised service is within the licence. |
| 12 | FTA Tax Agent status | — | FAQ "Is Road One an FTA-approved Tax Agent?" is **left out**: the source gives an instruction, not an answer. Add only once registration is verified. |
| 13 | Team / specialists (names, qualifications) | Could add a team section and `Person` structured data | Not supplied; nothing published. Named authors would also strengthen article credibility (E-E-A-T). |
| 14 | Fees | — | Not published (quote after assessment, as the brief allows). Confirm. |
| 15 | Form back-end | Forms | Forms hand off to WhatsApp. No email/CRM connected (needs an account or service: not created, per the no-spending rule). Options in `DEPLOYMENT.md`. |
| 16 | Privacy Policy and Terms legal review | /privacy/, /terms/ | Text from the brief. Site switched to launch mode on 14 Dec 2026 at the owner's request (`showPlaceholders: false`), so the "draft" notice is hidden. A legal review is still recommended. |
| 17 | Analytics and cookie consent | — | None installed, so no cookie banner is needed yet. If analytics are added, update the privacy policy and add consent. |
| 18 | Brand colour confirmation | Whole site | Brief: gold #BD955B, background #F5F8FC. Identity sheet: gold #C5A466, warm off-white. Site follows the sheet. |
| 19 | Legal/tax review of articles | /insights/ | Articles show "Last reviewed: 14 November 2026" per the brief. Management sign-off and periodic re-review needed. |

Note: the Arabic name is spelled **روود ون للإستشارات الضريبية** (with hamza), as in the official logo, confirmed by the business. The business then sent an updated Arabic Word document with this spelling (`content/source/ar-content.docx`); its text matches `content/source/ar.md` exactly.
