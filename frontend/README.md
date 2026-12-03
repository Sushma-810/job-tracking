# JobTrack – Job Application and Resume Management Platform (Frontend)

## 1. Project overview

JobTrack is a single-page web app for managing a job search from one dashboard: applications, resumes and interviews. This repository contains the **React frontend only**. It is built to be connected later to a FastAPI backend with a PostgreSQL database.

## 2. Features

- Register, log in, log out, protected routes, session restore (JWT from the backend)
- Dashboard with status counts, recent applications and upcoming interviews
- Applications: list, create, view, edit, delete, search, filter by status and location, sort by date, pagination
- Resumes: upload (PDF/DOCX, max 5 MB) with progress, list, download, delete
- Interviews: list, add, edit, delete (per application and across all applications)
- Form validation, loading indicators, empty and error states, delete confirmation dialogs
- Responsive layout (sidebar collapses on mobile)

## 3. Technology stack

React 18, Vite 5, JavaScript, React Router 6, Axios, plain CSS. Tests: Vitest, React Testing Library, jsdom.

## 4. Folder structure

```
frontend/
├── public/               static files (favicon)
├── src/
│   ├── assets/           images and other static assets
│   ├── components/       reusable UI (forms, tables, badges, dialogs, layout)
│   ├── context/          AuthContext (login state and JWT handling)
│   ├── hooks/            useAuth, useFetch, useDebounce
│   ├── pages/            one file per route
│   ├── services/         Axios instance + one file per API area
│   ├── utils/            constants, validators, formatting helpers
│   ├── __tests__/        automated tests
│   ├── App.jsx           route table
│   ├── main.jsx          app entry point
│   └── index.css         all styles
├── .env.example
├── index.html
├── package.json
└── vite.config.js
```

## 5. Prerequisites

- Node.js 18 or newer (20 LTS recommended) and npm
- Optional: the JobTrack FastAPI backend running on `http://localhost:8000`

## 6. Installation

```bash
cd frontend
npm install
```

## 7. Environment variables

```bash
cp .env.example .env        # Windows PowerShell: Copy-Item .env.example .env
```

| Variable | Description | Example |
|---|---|---|
| `VITE_API_BASE_URL` | Base URL of the backend API, no trailing slash | `http://localhost:8000` |

Variables prefixed `VITE_` are embedded in the browser bundle, so **never put secrets in `.env`**. `.env` is git-ignored; only `.env.example` is committed. Restart `npm run dev` after changing `.env`.

## 8. Running locally

```bash
npm run dev
```

Open http://localhost:5173. Without a running backend you can open the pages, see validation and error states, but login will fail with "Cannot reach the server".

## 9. Testing

```bash
npm test            # run all tests once
npm run test:watch  # re-run on change
```

Covered: login and registration validation, protected route, application form, application list/table and list filtering, resume file validation.

## 10. Production build

```bash
npm run build       # output in dist/
npm run preview     # serve dist/ locally at http://localhost:4173
```

`VITE_API_BASE_URL` is read at **build time**, so set it before building for each environment. Because this is a single-page app, the web server must serve `index.html` for unknown paths.

## 11. Backend API configuration

All HTTP calls go through `src/services/api.js`, which adds `Authorization: Bearer <token>` and logs the user out on a 401 response. The token is kept in `localStorage` (key `jobtrack_token`). That is simple but readable by any script on the page, so keep the app free of XSS (React escapes output by default) and consider httpOnly cookies later.

The backend must enable CORS for the frontend origin (e.g. `http://localhost:5173`).

Expected endpoints and shapes (snake_case JSON):

| Purpose | Request | Notes |
|---|---|---|
| Register | `POST /api/auth/register` | body `{full_name, email, password}` |
| Login | `POST /api/auth/login` | body `{email, password}`, returns `{access_token}` |
| Current user | `GET /api/users/me` | `{id, full_name, email, created_at?}` |
| Applications | `GET/POST /api/applications`, `GET/PUT/DELETE /api/applications/{id}` | fields: `company_name, job_title, location, job_type, job_url, application_date, salary_range, status, notes`. GET list receives query params `search, status, location, sort_order (asc/desc), page, page_size`. May return `{items, total}` or a plain array (then the frontend filters/pages it). |
| Resumes | `GET/POST /api/resumes`, `GET/DELETE /api/resumes/{id}` | upload is multipart field `file`; list items: `{id, filename, file_size, uploaded_at}`; `GET /{id}` returns the file |
| Interviews | `GET/POST /api/applications/{id}/interviews` | fields: `interview_date (ISO), interview_type, interviewer, meeting_link, notes, result` |
| Interviews (assumed) | `PUT/DELETE /api/interviews/{id}` | **not in the original API list** – change in `src/services/interviewService.js` if different |
| Dashboard | `GET /api/dashboard/stats` | `{total_applications, by_status: {SAVED: 0, ...}, recent_applications: [], upcoming_interviews: []}` (flat keys like `saved` also work) |
| Health | `GET /api/health` | shown on the Profile page |

Enum values: statuses `SAVED APPLIED SCREENING INTERVIEW OFFER REJECTED ACCEPTED`; job types `FULL_TIME PART_TIME CONTRACT INTERNSHIP FREELANCE`; interview types `HR TECHNICAL MANAGERIAL FINAL`; results `PENDING PASSED FAILED`. Adjust in `src/utils/constants.js`.

The Interviews page has no "all interviews" endpoint to call, so it loads applications and then each application's interviews.

## 12. Troubleshooting

- **"Cannot reach the server"** – backend not running, wrong `VITE_API_BASE_URL`, or CORS not enabled for the frontend origin.
- **Env change has no effect** – restart `npm run dev` (or rebuild).
- **Blank page on refresh in production** – configure the server to fall back to `index.html`.
- **`npm install` fails** – check `node -v` (18+); delete `node_modules` and `package-lock.json`, then retry.
- **Port 5173 in use** – run `npm run dev -- --port 3000`.
- **Logged out unexpectedly** – the backend returned 401 (expired or invalid token); log in again.
