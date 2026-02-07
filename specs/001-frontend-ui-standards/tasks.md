# Tasks: Frontend UI Standards

**Input**: Design documents from `/specs/001-frontend-ui-standards/`
**Prerequisites**: plan.md (required), spec.md (required for user stories)

**Tests**: Not explicitly requested - tests are OPTIONAL for this feature.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `frontend/` at repository root
- Structure: `frontend/app/`, `frontend/components/`, `frontend/lib/`, `frontend/hooks/`, `frontend/types/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, shadcn/ui setup, and core configuration

- [x] T001 Initialize Next.js 16+ project with TypeScript and App Router in `frontend/`
- [x] T002 Configure Tailwind CSS with dark mode class strategy in `frontend/tailwind.config.ts`
- [x] T003 [P] Setup PostCSS configuration in `frontend/postcss.config.mjs`
- [x] T004 [P] Create global styles with Tailwind imports in `frontend/app/globals.css`
- [x] T005 Initialize shadcn/ui with New York style in `frontend/components.json`
- [x] T006 [P] Add base shadcn components (button, card, input, label) to `frontend/components/ui/`
- [x] T007 [P] Create cn() utility helper in `frontend/lib/utils.ts`
- [x] T008 [P] Create TypeScript types for Task and User in `frontend/types/index.ts`

**Checkpoint**: Project structure ready, shadcn/ui initialized

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T009 Setup next-themes package and create ThemeProvider in `frontend/components/providers/theme-provider.tsx`
- [x] T010 Create root layout with ThemeProvider and Inter font in `frontend/app/layout.tsx`
- [x] T011 Configure Better Auth client with JWT plugin in `frontend/lib/auth-client.ts`
- [x] T012 Create authenticated API client wrapper with Bearer token in `frontend/lib/api.ts`
- [x] T013 [P] Add 401 handling with signOut and redirect to API client in `frontend/lib/api.ts`
- [x] T014 [P] Add toast notifications (sonner) for API errors in `frontend/lib/api.ts`
- [x] T015 [P] Create environment variables template in `frontend/.env.local.example`
- [x] T016 [P] Add sonner component via shadcn in `frontend/components/ui/sonner.tsx`

**Checkpoint**: Foundation ready - auth client, API wrapper, theme provider configured

---

## Phase 3: User Story 1 - View and Manage Tasks (Priority: P1) 🎯 MVP

**Goal**: Authenticated users can see their tasks in a clean dashboard with filters, loading states, and task actions

**Independent Test**: Login → navigate to /tasks → verify dashboard with header, filters, task cards (or empty/loading states)

### Implementation for User Story 1

- [x] T017 [P] [US1] Add remaining shadcn components (checkbox, badge, skeleton, dialog, separator, dropdown-menu) to `frontend/components/ui/`
- [x] T018 [P] [US1] Create Navbar component with logo placeholder in `frontend/components/Navbar.tsx`
- [x] T019 [US1] Create protected tasks layout with auth redirect in `frontend/app/tasks/layout.tsx`
- [x] T020 [US1] Create useTasks hook for fetching tasks with filters in `frontend/hooks/use-tasks.ts`
- [x] T021 [P] [US1] Create TaskFilters component with status and sort dropdowns in `frontend/components/TaskFilters.tsx`
- [x] T022 [P] [US1] Create TaskCard component with checkbox, title, description, actions in `frontend/components/TaskCard.tsx`
- [x] T023 [US1] Create TaskList component that renders TaskCard array in `frontend/components/TaskList.tsx`
- [x] T024 [P] [US1] Create EmptyTasks component with centered CTA in `frontend/components/EmptyTasks.tsx`
- [x] T025 [P] [US1] Create loading.tsx with skeleton cards in `frontend/app/tasks/loading.tsx`
- [x] T026 [US1] Build main tasks page with header, filters, list integration in `frontend/app/tasks/page.tsx`
- [x] T027 [US1] Add toggle complete functionality to TaskCard in `frontend/components/TaskCard.tsx`
- [x] T028 [US1] Wire up empty and loading states in tasks page in `frontend/app/tasks/page.tsx`

**Checkpoint**: Task dashboard fully functional with list, filters, loading/empty states, toggle complete

---

## Phase 4: User Story 2 - Theme Switching (Priority: P2)

**Goal**: Users can switch between light and dark modes with system preference detection and persistence

**Independent Test**: Click theme toggle → verify UI transitions smoothly → refresh page → verify preference persisted

### Implementation for User Story 2

- [x] T029 [US2] Create ThemeToggle component with sun/moon icons in `frontend/components/ThemeToggle.tsx`
- [x] T030 [US2] Add ThemeToggle to Navbar component in `frontend/components/Navbar.tsx`
- [x] T031 [US2] Verify all components have dark mode Tailwind classes in `frontend/components/*.tsx`
- [x] T032 [US2] Test theme persistence across page refreshes

**Checkpoint**: Theme switching works with system detection and user preference persistence

---

## Phase 5: User Story 3 - Authentication Flow (Priority: P2)

**Goal**: Clean login and signup experience with form validation and proper redirects

**Independent Test**: Visit /login → submit form → verify redirect to /tasks on success, error toast on failure

### Implementation for User Story 3

- [x] T033 [P] [US3] Create Zod validation schemas for login/signup in `frontend/lib/validations.ts`
- [x] T034 [US3] Create auth layout with gradient background in `frontend/app/(auth)/layout.tsx`
- [x] T035 [US3] Build Login page with react-hook-form in `frontend/app/(auth)/login/page.tsx`
- [x] T036 [US3] Build Signup page with react-hook-form in `frontend/app/(auth)/signup/page.tsx`
- [x] T037 [US3] Add logout button to Navbar (conditional on auth state) in `frontend/components/Navbar.tsx`
- [x] T038 [US3] Create landing page with auth redirect logic in `frontend/app/page.tsx`

**Checkpoint**: Full auth flow working: signup → tasks, login → tasks, logout → login, protected routes redirect

---

## Phase 6: User Story 4 - Create and Edit Tasks (Priority: P2)

**Goal**: Users can create new tasks and edit existing ones through Dialog forms with validation

**Independent Test**: Click "New Task" → fill form → submit → verify task appears in list; click edit → modify → save → verify changes

### Implementation for User Story 4

- [x] T039 [P] [US4] Add textarea shadcn component in `frontend/components/ui/textarea.tsx`
- [x] T040 [P] [US4] Create Zod validation schema for task form in `frontend/lib/validations.ts`
- [x] T041 [US4] Create TaskForm component with Dialog wrapper in `frontend/components/TaskForm.tsx`
- [x] T042 [US4] Add create task mutation to useTasks hook in `frontend/hooks/use-tasks.ts`
- [x] T043 [US4] Add update task mutation to useTasks hook in `frontend/hooks/use-tasks.ts`
- [x] T044 [US4] Create DeleteConfirmDialog component in `frontend/components/DeleteConfirmDialog.tsx`
- [x] T045 [US4] Add delete task mutation to useTasks hook in `frontend/hooks/use-tasks.ts`
- [x] T046 [US4] Integrate TaskForm dialog (create mode) in tasks page in `frontend/app/tasks/page.tsx`
- [x] T047 [US4] Integrate TaskForm dialog (edit mode) in TaskCard in `frontend/components/TaskCard.tsx`
- [x] T048 [US4] Integrate DeleteConfirmDialog in TaskCard in `frontend/components/TaskCard.tsx`
- [x] T049 [US4] Add success/error toasts for all CRUD operations in `frontend/app/tasks/page.tsx`

**Checkpoint**: Full CRUD working: create, read, update, delete tasks with validation and feedback

---

## Phase 7: User Story 5 - Responsive Mobile Experience (Priority: P3)

**Goal**: Mobile users can manage tasks with same functionality and proper touch-friendly UI

**Independent Test**: Resize browser to 375px width → verify all features work → verify touch targets are adequate

### Implementation for User Story 5

- [x] T050 [US5] Audit and fix Navbar responsive breakpoints in `frontend/components/Navbar.tsx`
- [x] T051 [US5] Audit and fix TaskCard mobile layout and touch targets in `frontend/components/TaskCard.tsx`
- [x] T052 [US5] Audit and fix TaskFilters mobile layout in `frontend/components/TaskFilters.tsx`
- [x] T053 [US5] Audit and fix tasks page responsive spacing in `frontend/app/tasks/page.tsx`
- [x] T054 [US5] Audit and fix auth pages mobile layout in `frontend/app/(auth)/login/page.tsx`
- [x] T055 [US5] Verify Dialog/Modal works well on mobile in `frontend/components/TaskForm.tsx`

**Checkpoint**: All features work on mobile (375px), tablet (768px), and desktop (1024px+)

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Accessibility, final audits, and quality improvements

- [x] T056 Add visible focus rings to all interactive elements in `frontend/app/globals.css`
- [x] T057 [P] Add aria-labels to ThemeToggle icon buttons in `frontend/components/ThemeToggle.tsx`
- [x] T058 [P] Add aria-labels to TaskCard action buttons in `frontend/components/TaskCard.tsx`
- [x] T059 [P] Add aria-labels to Navbar buttons in `frontend/components/Navbar.tsx`
- [x] T060 Verify keyboard navigation works for all interactive elements
- [x] T061 Final dark mode audit - verify WCAG 2.1 AA contrast in both themes
- [x] T062 Performance check - verify task list renders 100+ items smoothly

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - US1 (P1) is MVP - complete first
  - US2, US3, US4 (all P2) can proceed in parallel after US1
  - US5 (P3) depends on US1-US4 being mostly complete
- **Polish (Phase 8)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational - Independent, uses shared ThemeProvider
- **User Story 3 (P2)**: Can start after Foundational - Independent auth flow
- **User Story 4 (P2)**: Depends on US1 (needs TaskCard, useTasks hook)
- **User Story 5 (P3)**: Depends on US1-US4 (responsive audit of all components)

### Within Each User Story

- Components marked [P] can be built in parallel
- Hooks before components that use them
- Components before pages that integrate them
- Integration tasks after component completion

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel
- Within US1: T017, T018, T021, T022, T024, T025 can run in parallel
- Within US3: T033 can run parallel with layout work
- Within US4: T039, T040 can run in parallel
- Within US5: All audit tasks T050-T055 can run in parallel
- Within Polish: T057, T058, T059 can run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch component creation in parallel:
Task: "Add remaining shadcn components to frontend/components/ui/"
Task: "Create Navbar component in frontend/components/Navbar.tsx"
Task: "Create TaskFilters component in frontend/components/TaskFilters.tsx"
Task: "Create TaskCard component in frontend/components/TaskCard.tsx"
Task: "Create EmptyTasks component in frontend/components/EmptyTasks.tsx"
Task: "Create loading.tsx in frontend/app/tasks/loading.tsx"

# Then sequential integration:
Task: "Create TaskList component" (needs TaskCard)
Task: "Build main tasks page" (needs all components)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001-T008)
2. Complete Phase 2: Foundational (T009-T016)
3. Complete Phase 3: User Story 1 (T017-T028)
4. **STOP and VALIDATE**: Test task dashboard independently
5. Demo MVP: protected dashboard with task list, filters, loading/empty states

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add US1 → Test → Demo (MVP with task dashboard!)
3. Add US2 → Test → Demo (now with dark mode!)
4. Add US3 → Test → Demo (full auth flow!)
5. Add US4 → Test → Demo (full CRUD!)
6. Add US5 → Test → Demo (mobile ready!)
7. Polish → Final release

### Suggested Starting Commands

```bash
# Phase 1 - Initialize project
cd frontend
npx create-next-app@latest . --typescript --tailwind --app --src-dir=false

# Phase 1 - shadcn setup
npx shadcn@latest init
npx shadcn@latest add button card input label

# Phase 2 - Additional components
npx shadcn@latest add sonner

# Phase 3 (US1) - Task UI components
npx shadcn@latest add checkbox badge skeleton dialog separator dropdown-menu

# Phase 6 (US4) - Form components
npx shadcn@latest add textarea
```

---

## Summary

| Phase | Story | Tasks | Parallel |
|-------|-------|-------|----------|
| Phase 1: Setup | - | T001-T008 (8) | 5 parallel |
| Phase 2: Foundational | - | T009-T016 (8) | 4 parallel |
| Phase 3: US1 - Tasks Dashboard | P1 | T017-T028 (12) | 6 parallel |
| Phase 4: US2 - Theme Switching | P2 | T029-T032 (4) | 0 parallel |
| Phase 5: US3 - Auth Flow | P2 | T033-T038 (6) | 1 parallel |
| Phase 6: US4 - CRUD | P2 | T039-T049 (11) | 2 parallel |
| Phase 7: US5 - Mobile | P3 | T050-T055 (6) | 6 parallel |
| Phase 8: Polish | - | T056-T062 (7) | 3 parallel |
| **Total** | | **62 tasks** | **27 parallelizable** |

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- MVP scope: Phase 1 + Phase 2 + Phase 3 (US1) = 28 tasks
