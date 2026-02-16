# AI News Dashboard

A beautiful, modern AI news aggregator dashboard built with Next.js 14, TypeScript, and Tailwind CSS.

## 🎨 Features

- **Gorgeous UI**: Dark theme with neon green (#BFF549) accents
- **Animated Background**: Flow field particle system with mouse interaction
- **Source Filtering**: Filter articles by Ben's Bites, The AI Rundown, and Reddit
- **Save Articles**: Local storage integration for saving favorite articles
- **Responsive Design**: Mobile-first, optimized for all devices
- **Smooth Animations**: Framer Motion for elegant transitions

## 🚀 Tech Stack

- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS v4
- **Animations**: Framer Motion
- **Icons**: Lucide React
- **Font**: Inter (Google Fonts)

## 📦 Installation

```bash
# Install dependencies
cd dashboard
npm install

# Run development server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) to view the dashboard.

## 🏗️ Project Structure

```
scraper/
├── dashboard/              # Next.js dashboard application
│   ├── app/               # Next.js App Router pages
│   ├── components/        # React components
│   │   └── ui/           # shadcn-style UI components
│   └── lib/              # Utilities and data loaders
├── tools/                 # Python scraping tools
│   └── scrape_bens_bites.py
├── architecture/          # Architecture documentation
└── DesignGuidelines/      # Brand design specifications
```

## 🎨 Design System

- **Primary Color**: #BFF549 (Neon Green)
- **Background**: #000000 (Pure Black)
- **Typography**: Inter font family
- **Spacing**: 8px base unit
- **Border Radius**: 0px (sharp, modern edges)

## 📝 Development Phases

- [x] **Phase 0**: Initialization & Discovery
- [x] **Phase 1**: Blueprint (Newsletter Scraping)
- [ ] **Phase 2**: Link (Supabase Integration)
- [ ] **Phase 3**: Architect (3-Layer Architecture)
- [x] **Phase 4**: Stylize (Dashboard UI)
- [ ] **Phase 5**: Trigger (Deployment & Automation)

## 🔧 Scrapers

### Ben's Bites Scraper
- **File**: `tools/scrape_bens_bites.py`
- **Source**: https://www.bensbites.com/archive
- **Status**: Built, ready for testing

### The AI Rundown Scraper
- **Status**: Planned

### Reddit Scraper
- **Status**: Planned

## 📄 License

MIT

## 👨‍💻 Author

Built with ❤️ using the B.L.A.S.T. protocol
