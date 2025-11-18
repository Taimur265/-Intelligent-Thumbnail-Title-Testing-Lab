# Intelligent Thumbnail & Title Testing Lab

A data-driven A/B testing platform for YouTube thumbnails and titles with AI-powered generation, click-through rate prediction, and automated winner selection.

## Features

### AI Thumbnail Generation
- Generate thumbnail variants from video frames
- Text overlay with multiple styles and positions
- Face detection and enhancement
- Color grading presets
- Element suggestions based on top performers

### AI Title Generation
- Multiple title variants per video concept
- Emotion and curiosity triggers
- Keyword optimization for search
- Character count optimization
- Pattern matching to successful titles

### CTR Prediction Engine
- Machine learning model trained on performance data
- Predict CTR before publishing
- Identify weak elements in thumbnails
- Suggest specific improvements
- Confidence scoring for predictions

### Automated A/B Testing
- Thumbnail and title rotation
- Statistical significance calculation
- Automatic winner selection
- Multi-variant testing (A/B/C/D)
- Real-time results dashboard

### Performance Analytics
- Real-time CTR tracking
- Historical test results
- Element performance database
- Competitor thumbnail analysis
- Export functionality

## Tech Stack

### Backend
- **FastAPI** - High-performance Python web framework
- **SQLAlchemy** - Database ORM
- **PostgreSQL** - Primary database
- **Redis** - Caching and job queues
- **Celery** - Background task processing

### Frontend
- **React 18** - UI framework
- **TypeScript** - Type safety
- **TailwindCSS** - Styling
- **React Query** - Data fetching
- **Zustand** - State management
- **Recharts** - Data visualization

### AI/ML
- **Anthropic Claude** - Title generation
- **scikit-learn** - CTR prediction models
- **OpenCV** - Image processing
- **Pillow** - Image manipulation

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- Redis 7+

### Backend Setup

1. Create a virtual environment:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Initialize the database:
```bash
alembic upgrade head
```

5. Run the development server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Start the development server:
```bash
npm run dev
```

The app will be available at `http://localhost:3000`

## Environment Variables

Create a `.env` file in the backend directory:

```env
# Application
SECRET_KEY=your-secret-key-here
DEBUG=true

# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/thumbnail_lab

# Redis
REDIS_URL=redis://localhost:6379/0

# AWS S3 (for image storage)
AWS_ACCESS_KEY_ID=your-aws-key
AWS_SECRET_ACCESS_KEY=your-aws-secret
AWS_REGION=us-east-1
S3_BUCKET_NAME=thumbnail-lab-images

# Anthropic API (for title generation)
ANTHROPIC_API_KEY=your-anthropic-key

# YouTube API (for thumbnail testing)
YOUTUBE_API_KEY=your-youtube-key
YOUTUBE_CLIENT_ID=your-client-id
YOUTUBE_CLIENT_SECRET=your-client-secret
```

## API Documentation

Once the backend is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Key Endpoints

#### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get tokens
- `POST /api/v1/auth/refresh` - Refresh access token

#### Thumbnails
- `POST /api/v1/thumbnails/upload` - Upload thumbnail image
- `POST /api/v1/thumbnails/generate` - Generate AI variants
- `POST /api/v1/thumbnails/predict` - Get CTR prediction
- `GET /api/v1/thumbnails/tests` - List all tests
- `POST /api/v1/thumbnails/tests` - Create new test
- `POST /api/v1/thumbnails/tests/{id}/start` - Start test

#### Titles
- `POST /api/v1/titles/generate` - Generate AI titles
- `POST /api/v1/titles/analyze` - Analyze title
- `GET /api/v1/titles/tests` - List all tests
- `POST /api/v1/titles/tests` - Create new test

#### Analytics
- `GET /api/v1/analytics/dashboard` - Dashboard stats
- `GET /api/v1/analytics/tests/{id}/performance` - Test performance
- `GET /api/v1/analytics/trends` - CTR trends
- `GET /api/v1/analytics/export/{id}` - Export test report

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/      # API endpoints
│   │   ├── core/            # Config, security, database
│   │   ├── models/          # SQLAlchemy models
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── services/        # Business logic
│   │   └── main.py          # FastAPI application
│   ├── ml/
│   │   └── models/          # Trained ML models
│   ├── migrations/          # Alembic migrations
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── services/        # API client
│   │   ├── hooks/           # Custom hooks
│   │   ├── types/           # TypeScript types
│   │   └── styles/          # Global styles
│   ├── package.json
│   └── vite.config.ts
│
└── docker-compose.yml
```

## Docker Deployment

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database
- Redis cache
- Backend API
- Frontend app

## Usage Guide

### Creating a Thumbnail Test

1. Navigate to **Thumbnail Tests** > **New Test**
2. Upload 2-4 thumbnail variants
3. Click **Analyze** to get CTR predictions
4. Review improvement suggestions
5. Save and start the test

### Generating Titles

1. Navigate to **Title Tests** > **Generate Titles**
2. Enter your video topic
3. Select style and target emotions
4. Generate variants
5. Select titles to test
6. Create A/B test

### Viewing Analytics

1. Navigate to **Analytics**
2. View overall performance metrics
3. Analyze CTR trends over time
4. Review element performance insights
5. Export test reports

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## License

MIT License - see LICENSE file for details
