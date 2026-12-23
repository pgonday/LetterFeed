# UI

## Rules

- Tailwind CSS with the tokens of `frontend/src/app/globals.css`, icons from `lucide-react`.
- Reuse the shadcn/ui components of `frontend/src/components/ui/` before writing one.
- Tables follow the shadcn Data Table pattern on TanStack Table, see `frontend/src/components/letterfeed/NewsletterList.tsx`.
- `components.json` sits in `frontend/src/components/ui/`, where the shadcn CLI does not look: copy the component from `npx shadcn view` and import `cn` from `@/lib/utils`.
- Feedback uses `sonner` toasts; API errors already raise one.

## Routing

- Next.js App Router in `frontend/src/app/`; a page needing a login is wrapped in `withAuth`.

## Gotchas

- The clipboard works only over HTTPS or on localhost: keep a plain link beside any copy button.

## See a change

- `make dev`, then `http://localhost:3000`.
