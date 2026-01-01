# Narcotraffic OSINT Monitor - Frontend

This is the frontend dashboard for the Narcotraffic OSINT Monitor project, built with React and TypeScript.

## Features

- **React + TypeScript**: Type-safe React application
- **Tailwind CSS**: Utility-first CSS framework for rapid styling
- **React Query (TanStack Query)**: For data fetching, caching, and server state management
- **Force Graph Visualization**: Network visualization using react-force-graph and three.js
- **Responsive Dashboard**: Modern UI with statistics cards and activity feeds

## Libraries Used

- `react` & `react-dom`: Core React functionality
- `typescript`: Type safety
- `tailwindcss`: Styling framework
- `@tanstack/react-query`: Data fetching and caching
- `react-force-graph`: Network graph visualization
- `three`: 3D library used by react-force-graph
- `@types` packages: TypeScript definitions

## Getting Started

1. Make sure you're in the `frontend` directory
2. Install dependencies: `npm install`
3. Start the development server: `npm start`
4. The app will open in your browser at http://localhost:3000

## Project Structure

```
src/
├── App.tsx          # Main dashboard component with graph visualization
├── App.css          # Custom CSS (non-conflicting with Tailwind)
├── index.tsx        # Entry point of the application
├── index.css        # Global styles including Tailwind directives
├── react-app-env.d.ts
├── reportWebVitals.ts
└── setupTests.ts
```

## Dashboard Components

The dashboard includes:

- **Statistics Cards**: Showing key metrics (sources, destinations, connections, alerts)
- **Network Graph**: Interactive visualization of connections between sources and destinations
- **Activity Feed**: Recent events and system activity
- **Alerts Panel**: System alerts and notifications

## API Integration

The dashboard is designed to work with the backend API. Currently, it uses mock data to demonstrate functionality. To connect to the real backend:

1. Update the API endpoints in the query functions
2. Configure the appropriate authentication headers
3. Adjust data models to match the backend response format

## Available Scripts

- `npm start`: Runs the app in development mode
- `npm test`: Launches the test runner
- `npm run build`: Builds the app for production
- `npm run eject`: Ejects from Create React App (irreversible)