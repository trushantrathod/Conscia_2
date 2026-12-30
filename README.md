# Conscia

**An AI-powered shopping companion for exploring product reviews and ethical indicators.**

[Live demo](https://consciashop.netlify.app/) · [Read Research Paper](https://drive.google.com/file/d/1IPdSi4gKGQSXaRznPuxg6zhiwH4-qr-o/view?usp=sharing) · [How scoring works](#how-scoring-works) · [Local setup](#local-setup) · [API](#api)

A product can have glowing reviews and still raise questions about how it was made. Conscia puts customer sentiment alongside environmental impact, labor rights, animal welfare, and corporate governance so shoppers can examine each factor separately.

## What you can do

- **Explore the catalog.** Search by product name, filter by category, and browse products ranked by public sentiment.
- **Inspect a product.** Read reviews, compare the five indicators on a radar chart, and request an AI-generated ethical snapshot.
- **Contribute a review.** Submit feedback, see how it affects the public sentiment score, and revisit your submissions in My Reviews.
- **Ask the shopping assistant.** Get answers informed by product data and your review history.

## Research

**[Read Research Paper](https://drive.google.com/file/d/1IPdSi4gKGQSXaRznPuxg6zhiwH4-qr-o/view?usp=sharing)**

Conscia grew out of a computer engineering research project that led to an **IEEE conference publication**. The project evaluated review classification on a dataset of over **10,000 reviews** and reported **84% classification accuracy**. That figure describes the research evaluation. The dashboard displays a separate measure of customer sentiment on a 0–100 scale.

## How scoring works

The [sentiment analyzer](backend/sentiment_analyzer.py) converts two predictions to a common scale. VADER uses a sentiment lexicon and linguistic rules. A Hugging Face Transformers pipeline classifies the first 512 characters of the review.

| Step | Calculation | Example |
| --- | --- | --- |
| Score the new review | 40% VADER + 60% transformer | 0.4 × 70 + 0.6 × 90 = **82** |
| Update public sentiment | 70% previous score + 30% new review | 0.7 × 60 + 0.3 × 82 = **66.6** |

The service limits the result to 0–100. Each new review carries 30% of the updated score, so recent feedback has more influence. The four ethical indicators remain separate. A positive review alone cannot establish how a company treats its workers or the environment.

## Architecture

| Component | Responsibility |
| --- | --- |
| [React frontend](frontend/src/App.js) | Routes, dashboard, protected pages, and Zustand authentication state |
| [Express API](backend/server.js) | Firebase token verification, rate limiting, product search, reviews, and chat |
| [Flask service](backend/server.py) | Review scoring with NLTK VADER and Transformers |
| Firebase Authentication and Firestore | User identity, product documents, profiles, and reviews |
| Gemini | Shopping chat, ethical snapshots, and fallback scoring if the Python request fails |

The [product controller](backend/controllers/productController.js) uses cursor pagination for browsing. It caches a lightweight search index in server memory for ten minutes so the browser can request matches without downloading the full catalog.

## Local setup

Use Node.js with npm, Python 3.11, and a Firebase project with Authentication and Firestore enabled. Configure email/password sign-in and Google sign-in for the login methods you want to use.

```bash
git clone https://github.com/trushantrathod/Conscia_2.git
cd Conscia_2
```

### 1. Configure Firebase and Gemini

Create `backend/.env`. Supply the Firebase Admin service account as single-line JSON inside single quotes. Add a Gemini key for chat, snapshots, and fallback scoring.

```dotenv
PORT=5000
CLIENT_URL=http://localhost:3000
FIREBASE_SERVICE_ACCOUNT='<single-line service account JSON>'
GEMINI_API_KEY=
```

Create `frontend/.env` using the Firebase web app configuration from the same project.

```dotenv
REACT_APP_API_URL=http://localhost:5000/api
REACT_APP_FIREBASE_API_KEY=
REACT_APP_FIREBASE_AUTH_DOMAIN=
REACT_APP_FIREBASE_PROJECT_ID=
REACT_APP_FIREBASE_STORAGE_BUCKET=
REACT_APP_FIREBASE_MESSAGING_SENDER_ID=
REACT_APP_FIREBASE_APP_ID=
```

Keep both environment files out of Git. The service account and Gemini key belong exclusively on the server.

### 2. Add a sample product

A fresh Firestore database has an empty catalog. Create a document named `demo-001` in the `products` collection using these fictional values. Store the scores and price as numbers.

```json
{
  "product_name": "Demo Cotton Tote",
  "category": "Accessories",
  "product_price": 15,
  "public_sentiment_score": 60,
  "environmental_impact": 75,
  "labor_rights": 65,
  "animal_welfare": 80,
  "corporate_governance": 70,
  "reviews": []
}
```

If category filtering prompts for a Firestore index, follow the link in the server error to create the composite index for category and descending public sentiment.

### 3. Start the three services

Open each terminal at the repository root. Keep all three processes running.

**Terminal 1 — Python scoring service**

```bash
cd backend
python -m venv .venv
# Windows PowerShell
./.venv/Scripts/Activate.ps1
# macOS or Linux users should run source .venv/bin/activate instead
python -m pip install -r requirements.txt
python -m pip install transformers torch
python -m flask --app server:app run --port 5001
```

The analyzer imports Transformers, which the current requirements file omits. The first run downloads the model and VADER lexicon. Use port **5001** because Express calls that address and occupies port **5000** itself. Running `python server.py` directly would also select 5000.

**Terminal 2 — Express API**

```bash
cd backend
npm install
node server.js
```

**Terminal 3 — React app**

```bash
cd frontend
npm install
npm start
```

Open [the health endpoint](http://localhost:5000/api/health), then [the app](http://localhost:3000). Sign in, find **Demo Cotton Tote**, and submit a review. Check My Reviews and the updated product score.

## API

The Express base URL is `http://localhost:5000/api`. Apart from the health check, the listed routes require a Firebase ID token in the `Authorization: Bearer <token>` header.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Check Express availability |
| POST | `/auth/sync` | Sync the signed-in user |
| GET | `/products` | Browse with optional `category`, `cursor`, and `limit` |
| GET | `/products/search?q=tote` | Search the catalog |
| GET | `/products/:id` | Read one product |
| GET | `/products/:id/ethical-snapshot` | Generate a product summary |
| POST | `/products/:id/reviews` | Submit a JSON body containing `reviewText` |
| GET | `/products/my-reviews` | Read the signed-in user's reviews |
| POST | `/chat` | Send a JSON body containing `message` |

## Contributing

Start with the [contributor guide](CONTRIBUTING.md). To check the scoring example above without Firebase, API keys, or model downloads, run this from the repository root with Python 3.11.

```bash
python -m unittest discover -s backend/tests -v
```

## Author

**[Trushant Rathod](https://github.com/trushantrathod)** · Computer Engineering, University of Mumbai
