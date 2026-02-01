# CodeCheck - Building Energy Compliance

Building energy code compliance checker for Canadian buildings. Check your designs against NECB 2020 and ASHRAE 90.1-2019 standards.

## Features

- **Compliance Checking**: Verify buildings against NECB 2020 and ASHRAE 90.1-2019
- **Energy Prediction**: ML-based Energy Use Intensity (EUI) prediction
- **All Canadian Provinces**: Complete climate zone coverage
- **Probability Scoring**: Confidence-based compliance assessment
- **Recommendations**: Actionable improvement suggestions

## Tech Stack

- **Frontend**: Next.js 14, React, Tailwind CSS, TypeScript
- **Backend**: FastAPI, Python 3.11
- **Deployment**: Vercel (frontend), Render (backend)

## Quick Start

### Automated Setup (Recommended)

```bash
# Run the setup script
./scripts/setup.sh

# Start both servers (in separate terminals)
./scripts/dev.sh
```

### Manual Setup

**Frontend:**
```bash
npm install
npm run dev
# Opens at http://localhost:3000
```

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
# Opens at http://localhost:8000
# API docs at http://localhost:8000/docs
```

### Environment Variables

Copy the example environment file:
```bash
cp .env.example .env
```

For local development, the defaults work out of the box.

## Deployment

See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed deployment instructions.

### Quick Deploy

**Render (Backend):**
1. Connect your GitHub repository to [Render](https://render.com)
2. Use the `render.yaml` blueprint (auto-detected)
3. Deploy → Note your API URL

**Vercel (Frontend):**
1. Connect your GitHub repository to [Vercel](https://vercel.com)
2. Add environment variable: `NEXT_PUBLIC_API_URL` = your Render URL
3. Deploy

## API Endpoints

- `POST /api/v1/compliance/check` - Full compliance check
- `GET /api/v1/compliance/quick-check` - Quick assessment
- `POST /api/v1/compliance/energy-prediction` - Energy prediction only
- `GET /api/v1/reference/provinces` - Canadian provinces
- `GET /api/v1/reference/building-types` - Building type options
- `GET /api/v1/reference/requirements/necb/{zone}` - NECB requirements

## Standards Covered

- **NECB 2020**: National Energy Code of Canada for Buildings
- **ASHRAE 90.1-2019**: Energy Standard for Buildings

## License

Proprietary - All rights reserved
