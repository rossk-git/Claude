---
name: "site-preflight"
description: "Use whenever building, redesigning or reviewing a website, landing page or web app, so legal, privacy, accessibility and anti-AI-slop design checks are handled before and during the build."
---

# Site preflight

Run this before writing any site code, apply it while building, and report against it before handing over. It covers two things: not getting sued (legal, privacy, accessibility, honesty) and not looking vibe coded (design craft).

If the `impeccable-design` skill is available, load it too and follow it for design craft. This skill sets the minimum bar; Impeccable goes deeper.

## Step 1: Get the facts (before any code)

Work these out from the request, memory and any existing site. Ask only for what is missing and actually blocks the build, in one short batch.

- Who operates the site: legal name, business number (ABN in Australia), contact email, address or region
- Where the operator is and where the visitors are (decides which laws apply)
- What the site does: sells things, takes payments, collects emails, has accounts, shows reviews, makes claims
- What data it collects and why
- Which third parties it loads: analytics, pixels, fonts, maps, video embeds, chat widgets, payment providers
- Any reference site, brand assets, real photos, real copy

Never invent business details, reviews, testimonials, customer counts, stats, awards, logos of clients, or certifications. If the real thing is not supplied, leave a clearly marked placeholder like `[ABN]` or `[TESTIMONIAL - real one needed]` and list it in the handover report.

## Step 2: Design brief and system first

Before components, write down (briefly, in a comment block or DESIGN.md):

- Brief: who it is for, the one thing the page must do, the tone
- Reference: one or more real sites or brand assets to take direction from. If the user gave none, pick a direction and say which
- Tokens: colours (one accent colour, plus neutrals), type (a deliberate font choice, not Inter by default), one spacing scale (e.g. 4/8/12/16/24/32/48/64), one corner radius, shadows

Then build only from those tokens.

## Step 3: Build rules

### Design (the 20 vibe-code fixes)

1. No purple or indigo gradients as the default look
2. Real icons (one SVG icon set), never emojis as UI icons
3. Set a real tab title and a favicon
4. Fewer cards, more whitespace. Do not box everything
5. A font that is not Inter, chosen for the brief
6. One accent colour
7. Every margin, padding and gap comes from the spacing scale
8. One corner radius used everywhere
9. Rewrite the copy: specific, plain, in the brand's voice. No "Unlock the power of", "Seamless", "Elevate"
10. Real photos or the user's own assets. If none, use labelled placeholders, not stock-looking AI filler
11. Tell the user to put it on their own domain; do not hardcode a builder subdomain into links, canonical tags or metadata
12. Design empty states (no data, no results, first run)
13. Proper loading states (skeletons or progress, not a frozen screen)
14. A custom 404 page
15. Real error messages: say what went wrong and what to do next
16. Animation only where it explains something (state change, feedback). Respect `prefers-reduced-motion`
17. Work from a reference
18. Work from the written brief
19. Design system before components
20. Apply the Impeccable skill

### Accessibility (target WCAG 2.2 AA)

- Colour contrast: 4.5:1 for body text, 3:1 for large text and UI components. Actually compute it for the chosen palette, in light and dark
- Alt text on every meaningful image; `alt=""` on decorative ones
- Forms fully usable by keyboard: logical tab order, visible focus ring, every input has a `<label>`, errors announced and tied to the field
- Clear button and link labels: "Download invoice", not "Click here" or an icon with no accessible name
- Semantic HTML: one `h1`, ordered headings, landmarks, `lang` attribute, real `<button>` and `<a>` elements
- Tap targets at least 24x24 CSS px, text resizable to 200%, nothing conveyed by colour alone

### Privacy and data

- Collect only the data the feature needs. Every form field must have a reason; drop the rest
- Form consent: say what the data is for at the point of collection, link the privacy policy, and use an unticked opt-in box for marketing. Never pre-tick
- Analytics and tracking: list every tracker. Do not load non-essential ones (analytics, ad pixels, session replay) before consent where the applicable law requires consent. Prefer privacy-friendly, cookieless analytics when the user has no preference
- Third-party embeds: list each one (fonts, maps, YouTube, social widgets, chat). Self-host fonts. Use click-to-load or privacy-enhanced modes for video and maps. Each embed that sets cookies or sends visitor data goes in the cookie and privacy policies
- Cookie consent: if non-essential cookies exist, add a banner with accept and reject equally easy, no dark patterns, and the choice actually gating the scripts. If there are none, no banner is needed; say so

### Legal pages

Create these pages and link them in the footer when they apply:

- Privacy policy: always, if any personal data is collected (including contact forms and analytics)
- Terms and conditions: when there are accounts, purchases, bookings or user content
- Cookie policy: when any cookies or similar storage are used (can be a section of the privacy policy on small sites)
- Refund and returns policy: when anything is sold

Draft them from the facts in Step 1, matched to what the site actually does. Mark each as a draft for the owner to review, and recommend a lawyer review for anything that takes payments or handles sensitive data. Do not paste a generic template that describes practices the site does not have.

### Honesty and content

- No fake reviews or testimonials, ever. Only real ones the user supplies
- No unsupported claims: "#1", "best", "guaranteed", "clinically proven", fake scarcity or countdown timers, made-up user counts. Each claim needs a source the user can stand behind, or it is cut or softened
- Real business details visible: legal or trading name, business number, a working contact method
- Image, font and icon copyright: use only assets the user owns, has licensed, or that are openly licensed. Record the source and licence for each. Never pull images from a search or another site. No other brand's logos or characters without permission

### Local law check

Work out the jurisdictions from Step 1 and check the current rules with a web search before finalising legal pages and consent behaviour; laws change and this skill is not legal advice. Starting points:

- Australia (default for this user): Privacy Act and Australian Privacy Principles; Australian Consumer Law (consumer guarantees cannot be excluded, so no blanket "no refunds"; misleading claims and fake reviews are breaches); Spam Act (consent, sender identity, working unsubscribe); Disability Discrimination Act (accessibility); display the ABN
- EU or UK visitors: GDPR and ePrivacy (prior opt-in consent for non-essential cookies, lawful basis, data subject rights)
- US visitors: CCPA/CPRA and other state privacy laws, ADA accessibility claims, FTC rules on endorsements and reviews, COPPA if children could use it

Also scan for other legal risk specific to the site: regulated industries (health, finance, alcohol, gambling), children as users, user-generated content, email marketing, payments, trademarks in the name or domain, AI-generated content disclosure.

## Step 4: Handover report

After building, check the actual output against everything above (compute contrast, tab through the forms, list the network requests the page makes). Then give a short report:

- Done: what was handled
- Needs you: placeholders to fill, real assets or reviews to supply, claims to substantiate
- Needs a professional: legal pages to review, anything jurisdiction-specific that was uncertain
- Not applicable: items skipped and why (e.g. no cookie banner because no non-essential cookies)

Keep the report scannable. Do not claim the site is legally compliant; say what was checked.