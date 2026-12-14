# Deployment

The site is static: upload the contents of `dist/` to any web host. Nothing has been deployed and
no service has been purchased or signed up for.

## Build

```bash
npm run build        # writes dist/
npm run serve        # optional local preview, http://localhost:4321
npm run check        # optional QA crawl while serve is running
```

## Before the first public deploy

1. Fill `config/site.json` (see `MISSING-INFORMATION.md`), set `"showPlaceholders": false`.
2. Logo: done (traced from the official file). If an original vector file is supplied later, replace `src/assets/img/mark.svg` and run `npm run images`.
3. Confirm `siteUrl` (canonical domain). All canonical, hreflang, sitemap and structured-data URLs use it.
4. `npm run build`, upload `dist/`.
5. Set the host to serve `404.html` for missing pages, and to force HTTPS.
6. Submit `https://<domain>/sitemap.xml` in Google Search Console and Bing Webmaster Tools (free).

## Free hosting options (no cost; each needs an account the client creates)

- **Cloudflare Pages** — upload `dist/` or connect a Git repo; free SSL and CDN.
- **GitHub Pages** — push `dist/` to a repo; free. Custom domain supported.
- **Netlify** — drag-and-drop `dist/`; free tier.
- Existing hosting (cPanel etc.) — upload `dist/` to `public_html/`.

## Connecting the enquiry form

The form never pretends to send. It works in one of two modes, chosen by `config/site.json`:

| Setting | Behaviour |
|---|---|
| `whatsapp` set, `formEndpoint` empty | Form validates, then opens WhatsApp with the request pre-written; the visitor presses Send. No server needed. |
| `formEndpoint` set | Form POSTs JSON (`name, business, mobile, email, emirate, service, message, contact, consent, language, page`) and shows the confirmed success message only after a 2xx response. |
| Neither | Submit button disabled, visible notice that the form isn't connected. (Current state.) |

Endpoint options, decided by the client: a free serverless function on the chosen host that emails
the request (e.g. Cloudflare Pages Functions + an email provider), or a form service. Any provider
that receives personal data must be named in the privacy policy.

## Environment variables

None required. Build-time only, for testing: `RO_WHATSAPP` (overrides the number), `RO_OUT` (output folder).

## Updating content

- Copy: edit `src/copy.mjs` (UI, home, SEO) or `content/extracted.*.json` (services, FAQs, articles).
- Or update the .docx, convert with `pandoc -t gfm --wrap=none file.docx -o content/source/<lang>.md`
  (strip `<span dir="rtl">` wrappers for Arabic) and run `npm run content`.
- Change `reviewedDate` in `config/site.json` when articles are re-reviewed.
