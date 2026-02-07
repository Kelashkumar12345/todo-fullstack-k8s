# Implementation Plan: Frontend UI Standards

**Branch**: `001-frontend-ui-standards` | **Date**: 2026-01-30 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-frontend-ui-standards/spec.md`

## Summary

Build a premium, modern frontend for the Phase 2 Todo app using Next.js 16+ App Router, TypeScript, Tailwind CSS, and shadcn/ui. The implementation includes full dark mode support, Better Auth integration, protected routes, and a responsive task management dashboard with CRUD operations via Dialog/Modal pattern.

## Technical Context

**Language/Version**: TypeScript 5.x, Node.js 20+
**Primary Dependencies**: Next.js 16+, React 19, Tailwind CSS, shadcn/ui, Better Auth, react-hook-form, zod, next-themes, sonner, lucide-react
**Storage**: N/A (frontend only - connects to FastAPI backend)
**Testing**: Vitest + React Testing Library (optional)
**Target Platform**: Web (desktop + mobile responsive)
**Project Type**: Web application (monorepo frontend)
**Performance Goals**: First Contentful Paint < 1.5s, Time to Interactive < 3s
**Constraints**: Mobile-first responsive, WCAG 2.1 AA accessibility

## Constitution Check

*GATE: Must pass before implementation*

- [x] Tech stack matches constitution (Next.js 16+ App Router + TypeScript + Tailwind)
- [x] API client attaches JWT Bearer token automatically
- [x] 401 handling triggers signOut + redirect to /login
- [x] User isolation: frontend never exposes other users' data
- [x] No inline styles - Tailwind CSS only
- [x] Server components by default, 'use client' only when needed

## Project Structure

```text
frontend/
├── app/
│   ├── (auth)/
│   │   ├── login/page.tsx          # Login form
│   │   └── signup/page.tsx         # Signup form
│   ├── tasks/
│   │   ├── page.tsx                # Main dashboard + list + filters
│   │   ├── layout.tsx              # Protected layout wrapper
│   │   └── loading.tsx             # Skeleton loading state
│   ├── layout.tsx                  # Root layout with providers
│   ├── page.tsx                    # Landing / redirect to tasks
│   └── globals.css                 # Tailwind imports
├── components/
│   ├── ui/                         # shadcn/ui components
│   ├── providers/
│   │   └── theme-provider.tsx      # next-themes wrapper
│   ├── Navbar.tsx                  # Logo + theme toggle + logout
│   ├── ThemeToggle.tsx             # Dark/light switch
│   ├── TaskCard.tsx                # Single task display
│   ├── TaskList.tsx                # List with loading/empty states
│   ├── TaskForm.tsx                # Create/edit form (Dialog)
│   ├── TaskFilters.tsx             # Status filter + sort dropdown
│   ├── EmptyTasks.tsx              # Empty state CTA
│   └── DeleteConfirmDialog.tsx     # Delete confirmation
├── lib/
│   ├── api.ts                      # Authenticated fetch wrapper
│   ├── auth-client.ts              # Better Auth client config
│   ├── utils.ts                    # cn() helper
│   └── validations.ts              # Zod schemas
├── hooks/
│   └── use-tasks.ts                # Task fetching/mutation hook
└── types/
    └── index.ts                    # Task, User types
```

---

## Phase 1: Foundation & Setup

### 1. Initialize Next.js project with TypeScript and Tailwind

**Description**: Create the Next.js 16+ project with App Router, configure TypeScript strict mode, and setup Tailwind CSS with dark mode class strategy.

**Files**:
- `frontend/package.json`
- `frontend/tsconfig.json`
- `frontend/tailwind.config.ts`
- `frontend/postcss.config.js`
- `frontend/app/globals.css`

**shadcn components**: None yet

**Depends on**: -

**Complexity**: S

---

### 2. Initialize shadcn/ui and add base components

**Description**: Run shadcn init, configure components.json for New York style, and add essential base components needed across the app.

**Files**:
- `frontend/components.json`
- `frontend/components/ui/button.tsx`
- `frontend/components/ui/card.tsx`
- `frontend/components/ui/input.tsx`
- `frontend/components/ui/label.tsx`
- `frontend/lib/utils.ts`

**shadcn components**: button, card, input, label

**Depends on**: 1

**Complexity**: S

```bash
npx shadcn@latest init
npx shadcn@latest add button card input label
```

---

### 3. Setup next-themes and ThemeProvider

**Description**: Configure next-themes for dark mode with system preference detection, create ThemeProvider wrapper component with suppressHydrationWarning.

**Files**:
- `frontend/components/providers/theme-provider.tsx`
- `frontend/app/layout.tsx` (add provider)

**shadcn components**: None

**Depends on**: 1

**Complexity**: S

---

### 4. Create root layout with providers and global styles

**Description**: Build the root layout.tsx with ThemeProvider, Inter font, and proper HTML structure with dark mode class strategy.

**Files**:
- `frontend/app/layout.tsx`
- `frontend/app/globals.css` (update with theme variables)

**shadcn components**: None

**Depends on**: 2, 3

**Complexity**: S

---

### 5. Create ThemeToggle component

**Description**: Build a theme toggle button with sun/moon icons that smoothly transitions between light/dark modes using next-themes.

**Files**:
- `frontend/components/ThemeToggle.tsx`

**shadcn components**: button (existing)

**Depends on**: 3

**Complexity**: S

---

## Phase 2: Authentication Pages & Session Handling

### 6. Setup Better Auth client configuration

**Description**: Configure Better Auth client with JWT plugin, create auth-client.ts with signIn, signOut, useSession exports.

**Files**:
- `frontend/lib/auth-client.ts`
- `frontend/.env.local` (NEXT_PUBLIC_AUTH_URL)

**shadcn components**: None

**Depends on**: 1

**Complexity**: M

---

### 7. Create shared auth page layout with gradient background

**Description**: Build the (auth) route group layout with centered card positioning and subtle gradient background for login/signup pages.

**Files**:
- `frontend/app/(auth)/layout.tsx`

**shadcn components**: None

**Depends on**: 4

**Complexity**: S

---

### 8. Build Login page with form validation

**Description**: Create login page with email/password form using react-hook-form + zod, Better Auth signIn, error handling with toast.

**Files**:
- `frontend/app/(auth)/login/page.tsx`
- `frontend/lib/validations.ts` (login schema)

**shadcn components**: card, input, label, button + add toast/sonner

**Depends on**: 6, 7

**Complexity**: M

```bash
npx shadcn@latest add sonner
```

---

### 9. Build Signup page with form validation

**Description**: Create signup page with email/password/confirm form, Better Auth signUp, success redirect to /tasks.

**Files**:
- `frontend/app/(auth)/signup/page.tsx`
- `frontend/lib/validations.ts` (signup schema)

**shadcn components**: card, input, label, button, sonner (existing)

**Depends on**: 8

**Complexity**: M

---

## Phase 3: Protected Layout & API Client

### 10. Create authenticated API client wrapper

**Description**: Build /lib/api.ts with automatic Bearer token attachment, 401 → signOut + redirect handling, and toast notifications on errors.

**Files**:
- `frontend/lib/api.ts`
- `frontend/types/index.ts` (Task type)

**shadcn components**: None (uses sonner)

**Depends on**: 6

**Complexity**: M

---

### 11. Create Navbar component with auth state

**Description**: Build responsive navbar with logo, theme toggle, and conditional logout button based on session state.

**Files**:
- `frontend/components/Navbar.tsx`

**shadcn components**: button, dropdown-menu (for mobile menu)

**Depends on**: 5, 6

**Complexity**: M

```bash
npx shadcn@latest add dropdown-menu
```

---

### 12. Create protected tasks layout with auth redirect

**Description**: Build /tasks/layout.tsx that checks session and redirects unauthenticated users to /login.

**Files**:
- `frontend/app/tasks/layout.tsx`

**shadcn components**: None

**Depends on**: 6, 11

**Complexity**: S

---

## Phase 4: Main Tasks Dashboard & List

### 13. Add remaining shadcn components for tasks UI

**Description**: Add all shadcn components needed for the task dashboard: checkbox, badge, skeleton, dialog, separator.

**Files**:
- `frontend/components/ui/*.tsx` (multiple)

**shadcn components**: checkbox, badge, skeleton, dialog, separator

**Depends on**: 2

**Complexity**: S

```bash
npx shadcn@latest add checkbox badge skeleton dialog separator
```

---

### 14. Build TaskFilters component

**Description**: Create filter bar with status dropdown (all/pending/completed) and sort dropdown (created/title/due_date).

**Files**:
- `frontend/components/TaskFilters.tsx`

**shadcn components**: button, dropdown-menu, badge

**Depends on**: 13

**Complexity**: M

---

### 15. Build tasks page header and layout

**Description**: Create the main /tasks/page.tsx with "My Tasks" header, "New Task" button, and TaskFilters integration.

**Files**:
- `frontend/app/tasks/page.tsx`

**shadcn components**: button, badge

**Depends on**: 12, 14

**Complexity**: M

---

### 16. Create useTasks hook for data fetching

**Description**: Build custom hook for fetching tasks with filter/sort params, loading state, error handling, and refetch capability.

**Files**:
- `frontend/hooks/use-tasks.ts`

**shadcn components**: None

**Depends on**: 10

**Complexity**: M

---

## Phase 5: Task Card & Form Components

### 17. Build TaskCard component

**Description**: Create task card with checkbox (toggle complete), title with strikethrough when done, truncated description, edit/delete action icons.

**Files**:
- `frontend/components/TaskCard.tsx`

**shadcn components**: card, checkbox, badge, button

**Depends on**: 13

**Complexity**: M

---

### 18. Build TaskList component

**Description**: Create scrollable task list container that renders TaskCard components with proper spacing and transitions.

**Files**:
- `frontend/components/TaskList.tsx`

**shadcn components**: None (uses TaskCard)

**Depends on**: 17

**Complexity**: S

---

### 19. Build TaskForm component with Dialog

**Description**: Create reusable task form in Dialog/Modal with title (required) and description fields, react-hook-form + zod validation.

**Files**:
- `frontend/components/TaskForm.tsx`
- `frontend/lib/validations.ts` (task schema)

**shadcn components**: dialog, input, label, button, textarea

**Depends on**: 13

**Complexity**: L

```bash
npx shadcn@latest add textarea
```

---

### 20. Build DeleteConfirmDialog component

**Description**: Create confirmation dialog for task deletion with cancel/confirm buttons and warning message.

**Files**:
- `frontend/components/DeleteConfirmDialog.tsx`

**shadcn components**: dialog, button

**Depends on**: 13

**Complexity**: S

---

## Phase 6: States (Loading, Empty, Error) & Feedback

### 21. Build EmptyTasks component

**Description**: Create centered empty state with icon, "No tasks yet" message, and CTA button to create first task.

**Files**:
- `frontend/components/EmptyTasks.tsx`

**shadcn components**: button

**Depends on**: 2

**Complexity**: S

---

### 22. Create loading.tsx with skeleton cards

**Description**: Build the /tasks/loading.tsx with 3-5 skeleton task cards with shimmer animation for loading state.

**Files**:
- `frontend/app/tasks/loading.tsx`

**shadcn components**: skeleton, card

**Depends on**: 13

**Complexity**: S

---

### 23. Integrate all components in tasks page

**Description**: Wire up TaskList, EmptyTasks, loading states, TaskForm dialog, and DeleteConfirmDialog in the main tasks page.

**Files**:
- `frontend/app/tasks/page.tsx` (update)

**shadcn components**: All existing

**Depends on**: 15, 16, 18, 19, 20, 21, 22

**Complexity**: L

---

### 24. Create landing page with redirect logic

**Description**: Build the root page.tsx that redirects authenticated users to /tasks and unauthenticated to /login.

**Files**:
- `frontend/app/page.tsx`

**shadcn components**: None

**Depends on**: 6

**Complexity**: S

---

## Phase 7: Polish, Accessibility & Final Checks

### 25. Add focus rings and keyboard navigation

**Description**: Ensure all interactive elements have visible focus rings (ring-2 ring-indigo-500) and proper keyboard accessibility.

**Files**:
- `frontend/components/*.tsx` (audit all)
- `frontend/app/globals.css` (focus utilities)

**shadcn components**: None

**Depends on**: 23

**Complexity**: M

---

### 26. Add aria-labels and screen reader support

**Description**: Add appropriate aria-labels to icons, buttons, and interactive elements for screen reader compatibility.

**Files**:
- `frontend/components/TaskCard.tsx`
- `frontend/components/ThemeToggle.tsx`
- `frontend/components/Navbar.tsx`

**shadcn components**: None

**Depends on**: 23

**Complexity**: S

---

### 27. Mobile responsive polish

**Description**: Audit and fix responsive breakpoints (sm/md/lg), touch target sizes, and mobile-specific UI adjustments.

**Files**:
- `frontend/components/*.tsx` (audit all)
- `frontend/app/tasks/page.tsx`

**shadcn components**: None

**Depends on**: 23

**Complexity**: M

---

### 28. Final dark mode audit and contrast check

**Description**: Verify all components have proper dark mode classes, check WCAG 2.1 AA contrast ratios in both themes.

**Files**:
- All component files (audit)

**shadcn components**: None

**Depends on**: 25, 26, 27

**Complexity**: M

---

## Dependencies & Execution Order

### Dependency Graph

```
1 (init) → 2 (shadcn) → 13 (more components)
    ↓           ↓
    3 (themes) → 4 (root layout) → 7 (auth layout) → 8 (login) → 9 (signup)
    ↓
    5 (toggle) → 11 (navbar) → 12 (protected layout) → 15 (tasks page)
                      ↓                                       ↓
    6 (auth client) → 10 (api) → 16 (useTasks) ────────────→ 23 (integration)
                                                              ↑
    14 (filters) ─────────────────────────────────────────────┤
    17 (card) → 18 (list) ────────────────────────────────────┤
    19 (form) ────────────────────────────────────────────────┤
    20 (delete dialog) ───────────────────────────────────────┤
    21 (empty) ───────────────────────────────────────────────┤
    22 (loading) ─────────────────────────────────────────────┘
                                    ↓
                      25, 26, 27 (polish) → 28 (final audit)
```

### Critical Path

**Must complete in order** (blocking tasks):

1. Task 1 → Task 2 → Task 4 (Foundation)
2. Task 6 → Task 10 (Auth + API client)
3. Task 12 → Task 15 → Task 23 (Protected layout → Dashboard → Integration)

### Parallel Opportunities

After Task 4 completes, these can run in parallel:
- Tasks 5, 6, 7, 13 (independent setup tasks)

After Task 13 completes, these can run in parallel:
- Tasks 14, 17, 19, 20, 21, 22 (all UI components)

---

## Getting Started

### Suggested first 3-4 tasks to start with:

1. **Task 1**: Initialize Next.js project
2. **Task 2**: Initialize shadcn/ui
3. **Task 3**: Setup next-themes
4. **Task 6**: Setup Better Auth client (can parallel with 3)

### shadcn components to add early:

```bash
# Phase 1 - Foundation
npx shadcn@latest init
npx shadcn@latest add button card input label

# Phase 2 - Auth pages
npx shadcn@latest add sonner

# Phase 3 - Navigation
npx shadcn@latest add dropdown-menu

# Phase 4-5 - Tasks UI
npx shadcn@latest add checkbox badge skeleton dialog separator textarea
```

### Environment Variables Required:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_AUTH_URL=http://localhost:3000/api/auth
BETTER_AUTH_SECRET=your-secret-key
```

---

## Risk Notes

- **Better Auth JWT integration**: Ensure JWT plugin is correctly configured to issue tokens accessible to frontend
- **401 race conditions**: Handle multiple 401s gracefully (debounce signOut to prevent redirect loops)
- **Hydration mismatches**: ThemeProvider must use suppressHydrationWarning and proper mounting
- **API CORS**: Backend must allow frontend origin for API calls

---

## Estimated Effort

| Phase | Tasks | Complexity | Estimate |
|-------|-------|------------|----------|
| Phase 1: Foundation | 1-5 | 5S | ~2 hours |
| Phase 2: Auth Pages | 6-9 | 1S, 3M | ~3 hours |
| Phase 3: Protected Layout | 10-12 | 1S, 2M | ~2 hours |
| Phase 4: Dashboard | 13-16 | 2S, 2M | ~3 hours |
| Phase 5: Components | 17-20 | 2S, 1M, 1L | ~4 hours |
| Phase 6: States | 21-24 | 3S, 1L | ~3 hours |
| Phase 7: Polish | 25-28 | 1S, 3M | ~3 hours |
| **Total** | **28 tasks** | | **~20 hours** |
