# Orvyn: cricket intelligence network

Frontend prototype for the Orvyn MVP. Next.js 15, TypeScript, plain CSS. All data is sample data held in `web/src/lib/mock.ts`; there is no backend yet.

## Run it

```bash
cd web
npm install
npm run dev        # http://localhost:3000
```

Or run the full local stack (web, Postgres, Redis, MinIO):

```bash
docker compose up --build
```

The `api` and `worker` services in `docker-compose.yml` are commented out until the FastAPI backend exists.

## Pages

| Route | Purpose |
| --- | --- |
| `/` | Landing |
| `/auth` | Sign in or create an account as athlete, scout or organization (prototype: any valid email and an 8+ character password) |
| `/onboarding` | Three-step sporting profile setup |
| `/dashboard` | Profile progress, opportunities for your age category, network activity |
| `/profile` | Your sporting CV |
| `/athletes/[slug]` | Public profile URL |
| `/community` | Post, like and follow |
| `/studio` | Upload video, view a demo analysis report |
| `/discover` | Filter-based athlete search with transparent sorting |
| `/opportunities` | Trials, academy places, clubs, tournaments, scholarships, sponsorships, with apply |
| `/organization` | Publish listings, shortlist applicants |

## Structure

```
web/src/
├── app/
│   ├── (marketing)/   landing, auth, onboarding (no sidebar)
│   └── (app)/         everything else, wrapped in the sidebar shell
├── components/        Shell, Avatar, PageHead, PoseFigure, ProfileView
└── lib/
    ├── cricket.ts     the sport module: roles, styles, stat labels, analysis protocol and indicators
    ├── types.ts       shared types
    ├── mock.ts        sample athletes, opportunities, posts, demo report
    ├── session.tsx    placeholder session (localStorage)
    └── api.ts         fetch wrapper for the FastAPI backend
```

## Adding a second sport

Everything cricket-specific lives in `lib/cricket.ts` behind the `SportModule` interface, and pages read from `activeSport`. A football module would export its own positions, styles, stat labels and analysis indicators. Two things still assume cricket and need generalising first: the `Athlete` type's `battingStyle`/`bowlingStyle` fields and the stat keys in `mock.ts`.

## Performance Studio: what is real and what is not

The upload and video preview work. The analysis report is **demo data**: the numbers are hand-written, and the figure is a drawn illustration, not model output. The report page states this and carries the caveats from the brief (candidate indicators, not validated against coach-reviewed annotations, no claim of measuring talent). When the Python pipeline exists, `run()` in `studio/page.tsx` should upload to the API and poll for the result.

## Known gaps

- No real authentication, persistence or file storage.
- Not yet checked in a browser at desktop and mobile widths; the build and type-check pass.
- Public profile pages are visible to anyone; privacy controls (especially for under-18 athletes) need designing before launch.
