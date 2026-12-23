# Challenge: the newsletter list on the LetterFeed home page

## Round 1

Aim: find any newsletter at a glance, to copy its feed or edit it, however many there are.

### Deal breakers

- The order means nothing to a reader: the list sorts on a random nanoid, evidence `backend/app/crud/newsletters.py:42` (`order_by(Newsletter.id)`) with `id=generate(size=10)` at line 64, and `probe.py` creating N000 to N104 in sequence prints `first 6: ['N031', 'N038', 'N051', 'N082', 'N045', 'N057']` → sort by name in `NewsletterList.tsx` with `localeCompare`, so accented names sort correctly
- Finding one newsletter means scanning every card, evidence `frontend/src/components/letterfeed/NewsletterList.tsx:12` maps the whole array with no filter → add one search input above the grid, filtering on name and sender email in the browser, with a "no match" message
- Past 100 newsletters some vanish, so a search would wrongly answer "no match", and email processing skips them too, evidence `probe.py` prints `created 105, returned 100`, and `backend/app/services/email_processor.py:310` calls the same capped `get_newsletters(db)` → default `limit` to `None` in `get_newsletters` and in the `/newsletters` route

### To decide

- Name order helps to find a known newsletter but not to see which ones are active or silent, evidence the API returns `entries_count` but no date (`backend/app/schemas/newsletters.py`) → do you also want a "Last received" sort, which needs a `last_received_at` field computed as `max(Entry.received_at)`?
- "Entries" can mean the newsletter cards or the emails received, and the page never shows the emails, evidence `frontend/src/lib/api.ts` has no call that reads entries → is searching the newsletters enough, or do you want to browse and search the emails inside the app too?

### Suggestions

- Each card spends about 240 px on one name, one address and one link → drop the "Email Addresses" and "RSS Feed" headings and put the master feed on one line, to fit more newsletters per screen
- The feed link opens raw XML, while its use is to be pasted in a reader → add a copy button that copies the absolute URL (the card shows a relative one); browsers block the clipboard API on plain HTTP outside localhost, so keep the link

### Holds

- Filtering in the browser rather than through a search endpoint: the page already loads name, senders and count for every newsletter in one call
- No new dependency: `input.tsx` and `select.tsx` already exist in `frontend/src/components/ui`
