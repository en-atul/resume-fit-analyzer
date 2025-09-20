# Resume Match Multi-Agent System - Frontend

A Next.js frontend for visualizing AI agent workflows in real-time.

## Features

- **Real-time Agent Visualization**: Watch agents switch and complete tasks in the left sidebar
- **Drag & Drop Resume Upload**: Easy PDF file upload with visual feedback
- **Live Progress Tracking**: See overall workflow progress and individual agent status
- **Priority-based Task Execution**: Visual indicators for task priorities (Critical, High, Medium, Low)
- **Responsive Design**: Clean, modern UI built with Tailwind CSS

## Agent Types

1. **📄 Resume Analyzer** - Extracts skills and experience from resume
2. **💼 Job Parser** - Parses job requirements and skills  
3. **🔍 Similarity Search Agent** - Finds similar resumes and jobs in database
4. **🎯 Match Scorer** - Calculates resume-job match score

## Getting Started

1. **Install dependencies**:
   ```bash
   pnpm install
   ```

2. **Start the development server**:
   ```bash
   pnpm dev
   ```

3. **Open your browser** to `http://localhost:3000`

## How It Works

1. Upload a PDF resume and paste a job description
2. Click "Start Multi-Agent Analysis" 
3. Watch the left sidebar to see agents:
   - Switch between tasks based on priority
   - Show real-time progress with animated indicators
   - Display completion status with color-coded cards
   - Update timestamps as tasks start and complete

## API Integration

The frontend connects to the FastAPI backend at `http://localhost:8000` and polls for workflow status updates every 2 seconds to provide real-time visualization.

## Tech Stack

- **Next.js 15** - React framework
- **TypeScript** - Type safety
- **Tailwind CSS** - Styling
- **React Hooks** - State management