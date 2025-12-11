# Nokz Portal - LinkedIn Job Search Platform

A modern, responsive job portal built with Next.js that integrates with LinkedIn job search APIs to help users find their dream jobs.

## 🌟 Features

- **Real-time Job Search**: Connect to LinkedIn API for live job listings
- **Interactive Loading**: Progress bar with status updates during searches
- **Mock Data Support**: Demo mode with sample jobs when API is unavailable
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile devices
- **Smart Filtering**: Search by keywords, location, and time period
- **User-Friendly Interface**: Clean, modern design with intuitive navigation

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ 
- npm or yarn
- Access to LinkedIn Job Search API (optional for demo mode)

### Installation

1. Clone the repository
```bash
git clone <repository-url>
cd frontend
```

2. Install dependencies
```bash
npm install
```

3. Set up environment variables
```bash
# Create .env.local file
NEXT_PUBLIC_API_URL=http://localhost:5001
```

4. Start the development server
```bash
npm run dev
```

5. Open your browser and visit `http://localhost:3000`

## 🔧 API Configuration

### Backend API Endpoint

The application expects a POST endpoint at `/api/jobs` that accepts:

```json
{
  "keywords": "MERN Stack",
  "location": "United Kingdom",
  "time_period": 3600
}
```

### Response Format

```json
{
  "jobs": [
    {
      "id": "1",
      "title": "Senior MERN Stack Developer",
      "company": "TechCorp Solutions",
      "location": "London, United Kingdom",
      "description": "Job description...",
      "url": "https://linkedin.com/jobs/1",
      "posted_date": "2025-09-30T10:00:00Z",
      "salary": "£60,000 - £80,000",
      "employment_type": "Full-time",
      "experience_level": "Senior level",
      "skills": ["React", "Node.js", "MongoDB"]
    }
  ],
  "total": 1,
  "page": 1,
  "per_page": 20
}
```

## 📱 How to Use

1. **Enter Keywords**: Type your desired job title or skills (e.g., "MERN Stack", "React Developer")
2. **Set Location**: Specify your preferred work location (e.g., "United Kingdom", "London")
3. **Choose Time Period**: Select how recent you want the job postings to be
4. **Search & Apply**: Click search to find jobs and apply directly on LinkedIn

## 🎨 Design Features

- **Green Theme**: Professional green color scheme matching the reference design
- **Loading Animation**: Interactive progress bar with status messages
- **Job Cards**: Clean, informative job listing cards
- **Responsive Grid**: Adaptive layout for different screen sizes
- **Notifications**: User feedback for API status and errors

## 🛠️ Technology Stack

- **Frontend**: Next.js 15.5.4 with TypeScript
- **Styling**: Tailwind CSS v4
- **State Management**: React Hooks
- **API Integration**: Fetch API with error handling
- **Icons**: Custom SVG icons
- **Responsive**: Mobile-first design approach

## 🌐 Demo Mode

When the LinkedIn API is not available, the application automatically switches to demo mode with sample job data. This ensures users can always explore the interface and functionality.

## 📄 Project Structure

```
src/
├── app/
│   ├── layout.tsx          # Root layout component
│   ├── page.tsx           # Main application page
│   └── globals.css        # Global styles
├── components/
│   ├── Header.tsx         # Site header
│   ├── SearchForm.tsx     # Job search form
│   ├── JobCard.tsx        # Individual job listing
│   ├── JobStats.tsx       # Search results summary
│   ├── Features.tsx       # Features showcase
│   ├── QuickStart.tsx     # How-to guide
│   └── ui/
│       ├── LoadingSpinner.tsx  # Loading indicator
│       └── Notification.tsx    # Toast notifications
├── services/
│   └── jobService.ts      # API communication
├── types/
│   └── job.ts            # TypeScript interfaces
└── data/
    └── mockJobs.ts       # Sample data for demo mode
```

## 🔄 Environment Variables

Create a `.env.local` file with:

```env
NEXT_PUBLIC_API_URL=http://localhost:5001
```

## 🚀 Deployment

1. Build the application:
```bash
npm run build
```

2. Start the production server:
```bash
npm start
```

## 📧 Support

For questions or support, please contact the development team.

---

© 2025 Nokz Portal. Powered by LinkedIn Job Search API.
