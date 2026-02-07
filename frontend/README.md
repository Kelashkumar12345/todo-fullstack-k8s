# Todo App

A modern, premium task management application with secure authentication and real-time updates.

## Features

- **Task Management** - Create, edit, complete, and delete tasks
- **Secure Authentication** - Email/password auth with Better Auth
- **Dark Mode** - System-synced theme with manual toggle
- **Responsive Design** - Works on desktop and mobile
- **Real-time Updates** - Instant UI feedback

## Getting Started

Install dependencies:

```bash
npm install
```

Run the development server:

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Tech Stack

- **Frontend**: React 19, TypeScript, Tailwind CSS 4
- **UI Components**: shadcn/ui, Radix UI
- **Authentication**: Better Auth
- **Forms**: React Hook Form + Zod validation
- **Icons**: Lucide React

## Project Structure

```
frontend/
├── app/           # Pages and layouts
├── components/    # React components
├── lib/           # Utilities and API client
└── public/        # Static assets
```

## Environment Variables

Create a `.env.local` file:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:3000
```

## License

MIT
