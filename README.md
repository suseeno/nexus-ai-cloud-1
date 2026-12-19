# NEXUS AI Cloud

Private personal AI workspace for business, projects, development, marketing, research, and creative work.

## Current stage

This repository contains the first frontend dashboard prototype built with React and Vite. The interface is a demo only: OpenAI, authentication, database, and external media-generation services are not connected yet.

## Run locally

```bash
npm install
npm run dev
```

## Build

```bash
npm run build
```

## Deployment

Import this repository into Vercel. Framework preset: Vite. Build command: `npm run build`. Output directory: `dist`.

## Planned integrations

- Supabase Auth and database with row-level security
- OpenAI API through a server-side backend
- Optional media generation and workflow integrations

Never expose API keys in frontend code or commit secrets to this repository.