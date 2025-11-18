# Intelligent Thumbnail & Title Testing Lab

A data-driven A/B testing platform for YouTube thumbnails and titles with AI-powered generation, click-through rate prediction, and automated winner selection to maximize video performance.

## Features

### AI Thumbnail Generation
- Generate thumbnail variants from video frames
- Text overlay with multiple styles and positions
- Face detection and enhancement
- Background removal and replacement
- Color grading presets (vibrant, dramatic, warm, cool)

### AI Title Generation
- Multiple title variants per video concept
- Emotion and curiosity triggers analysis
- Keyword optimization for search
- Character count optimization
- Pattern matching to successful titles

### CTR Prediction Engine
- Machine learning model for CTR prediction
- Predict CTR before publishing
- Identify weak elements in thumbnails
- Suggest specific improvements
- Confidence scoring for predictions

### Automated A/B Testing
- Thumbnail rotation on YouTube
- Statistical significance calculation
- Automatic winner selection
- Test scheduling and duration
- Multi-variant testing (A/B/C/D)

### Performance Analytics
- Real-time CTR tracking during tests
- Historical test results
- Element performance database
- Competitor thumbnail analysis
- Export test reports

### Template Library
- Save winning thumbnails as templates
- Brand kit integration (fonts, colors, logos)
- Community template sharing

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Primary database
- **SQLAlchemy** - Async ORM
- **Redis** - Caching and sessions
- **Anthropic Claude** - AI title generation
- **scikit-learn** - CTR prediction model
- **OpenCV + Pillow** - Image processing
- **boto3** - AWS S3 storage

### Frontend
- **React 18** - UI framework
- **Vite** - Build tool
- **TailwindCSS** - Styling
- **React Query** - Data fetching
- **Zustand** - State management
- **Recharts** - Analytics charts
- **Fabric.js** - Canvas editing

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- Redis 6+

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Run database migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### Environment Variables

Create a `.env` file in the backend directory:

```env
# Application
APP_NAME=Thumbnail Testing Lab
SECRET_KEY=your-secret-key

# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/thumbnail_lab

# Redis
REDIS_URL=redis://localhost:6379/0

# AWS S3
AWS_ACCESS_KEY_ID=your-key
AWS_SECRET_ACCESS_KEY=your-secret
S3_BUCKET_NAME=thumbnail-lab-storage

# Anthropic Claude API
ANTHROPIC_API_KEY=your-api-key

# YouTube API
YOUTUBE_CLIENT_ID=your-client-id
YOUTUBE_CLIENT_SECRET=your-client-secret
```

## API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Key Endpoints

#### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get token
- `GET /api/v1/auth/me` - Get current user

#### Thumbnails
- `POST /api/v1/thumbnails/upload` - Upload thumbnail
- `POST /api/v1/thumbnails/process/add-text` - Add text overlay
- `POST /api/v1/thumbnails/process/color-grade` - Apply color preset
- `POST /api/v1/thumbnails/analyze` - Analyze composition

#### Titles
- `POST /api/v1/titles/generate` - Generate title variants
- `POST /api/v1/titles/analyze` - Analyze title

#### A/B Tests
- `POST /api/v1/tests/thumbnail` - Create test
- `POST /api/v1/tests/thumbnail/{id}/start` - Start test
- `GET /api/v1/tests/thumbnail/{id}/results` - Get results

#### Predictions
- `POST /api/v1/predictions/ctr` - Predict CTR
- `POST /api/v1/predictions/compare` - Compare thumbnails

#### Analytics
- `GET /api/v1/analytics/summary` - Get summary
- `GET /api/v1/analytics/trends` - Get CTR trends

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── endpoints/    # API route handlers
│   │   ├── core/             # Config, security, database
│   │   ├── models/           # SQLAlchemy models
│   │   ├── schemas/          # Pydantic schemas
│   │   ├── services/         # Business logic
│   │   └── main.py           # FastAPI app
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/            # Page components
│   │   ├── services/         # API client
│   │   ├── context/          # React context
│   │   └── App.jsx           # Root component
│   └── package.json
│
└── README.md
```

## Database Models

- **User** - User accounts and YouTube integration
- **ThumbnailTest** - A/B test configuration
- **ThumbnailVariant** - Individual test variants
- **TitleTest** - Title A/B tests
- **TitleVariant** - Title variants
- **Template** - Saved thumbnail templates
- **BrandKit** - Brand assets and colors
- **ElementLibrary** - Reusable elements
- **PredictionModelData** - ML training data
- **CompetitorThumbnail** - Competitor analysis

## CTR Prediction Model

The prediction model uses a Random Forest Regressor trained on thumbnail features:
- Brightness, contrast, saturation
- Face count and expressions
- Text presence and coverage
- Color vibrancy
- Image complexity

Features are extracted using OpenCV and fed into the model for prediction.

## License

MIT License

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request
