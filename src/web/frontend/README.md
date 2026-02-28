# AI Content Workflow - Frontend

Vue.js 3 frontend application for the AI Content Workflow system.

## Tech Stack

- **Vue.js 3.3+** - Progressive JavaScript framework with Composition API
- **Vite 4.5+** - Fast build tool and dev server
- **Vue Router 4.2+** - Official router for Vue.js
- **Pinia 2.1+** - State management library
- **Axios 1.5+** - HTTP client for API requests
- **Tailwind CSS 3.3+** - Utility-first CSS framework

## Project Structure

```
src/
├── assets/          # Static assets (CSS, images)
├── components/      # Reusable Vue components
├── composables/     # Vue composables (useWebSocket, etc.)
├── router/          # Vue Router configuration
├── stores/          # Pinia stores for state management
├── utils/           # Utility functions (API client, formatters)
├── views/           # Page-level components
├── App.vue          # Root component
└── main.js          # Application entry point
```

## Development

### Prerequisites

- Node.js 16+ and npm/yarn/pnpm

### Install Dependencies

```bash
npm install
```

### Run Development Server

```bash
npm run dev
```

The development server will start at `http://localhost:3000` with hot module replacement.

### Build for Production

```bash
npm run build
```

The production build will be output to the `dist/` directory.

### Preview Production Build

```bash
npm run preview
```

## Configuration

### Environment Variables

Create a `.env` file in the frontend directory:

```env
VITE_API_BASE_URL=/api
```

### Vite Configuration

The Vite configuration includes:
- Proxy for API requests to backend (`/api` → `http://localhost:8000`)
- Proxy for WebSocket connections (`/ws` → `ws://localhost:8000`)
- Path alias `@` for `src/` directory
- Code splitting for vendor chunks

## Features

### Implemented (Task 17)

- ✅ Vue 3 project structure with Vite
- ✅ Vue Router configuration
- ✅ Pinia stores setup
- ✅ Axios API client
- ✅ Tailwind CSS styling
- ✅ WebSocket composable
- ✅ Basic navigation and layout

### To Be Implemented

- Task 18: API client and WebSocket integration
- Task 19: Complete Pinia stores with API calls
- Task 20: Inspiration management components
- Task 21: Article management components
- Task 22: Article editor component
- Task 23: Progress and error display components
- Task 24: Outline view component
- Task 25: Real-time content generation with WebSocket

## Testing

```bash
npm run test
```

Tests use Vitest with Vue Test Utils and fast-check for property-based testing.

## Code Style

- Use Composition API with `<script setup>`
- Use Tailwind CSS utility classes for styling
- Follow Vue.js style guide
- Use async/await for asynchronous operations
