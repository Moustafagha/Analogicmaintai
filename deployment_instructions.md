# MaintAI Deployment Instructions

## Overview
This is a complete IoT predictive maintenance application built with Python Flask backend and React frontend. The application demonstrates AI-powered anomaly detection for industrial equipment monitoring.

## Project Structure
```
maintai_backend/
├── src/
│   ├── main.py                 # Flask application entry point
│   ├── models/                 # Database models
│   │   ├── user.py
│   │   └── sensor_data.py
│   ├── routes/                 # API routes
│   │   ├── user.py
│   │   └── sensor.py
│   ├── services/               # Business logic
│   │   ├── data_simulator.py
│   │   └── anomaly_detector.py
│   └── static/                 # Built frontend files
├── requirements.txt            # Python dependencies
├── vercel.json                # Vercel deployment configuration
└── venv/                      # Virtual environment
```

## Features
- **Data Simulation**: Generates realistic IoT sensor data (temperature, vibration, pressure, current)
- **AI/ML Anomaly Detection**: Uses Isolation Forest algorithm to detect equipment anomalies
- **Real-time Dashboard**: Interactive React frontend with charts and monitoring
- **MQTT Concept Integration**: Incorporates the MaintAI MQTT installation analogy
- **Responsive Design**: Works on desktop and mobile devices

## Local Development

### Backend Setup
1. Navigate to the backend directory:
   ```bash
   cd maintai_backend
   ```

2. Activate the virtual environment:
   ```bash
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the Flask application:
   ```bash
   python src/main.py
   ```

The backend will be available at `http://localhost:5000`

### Frontend Development
1. Navigate to the frontend directory:
   ```bash
   cd maintai_frontend
   ```

2. Install dependencies:
   ```bash
   pnpm install
   ```

3. Start the development server:
   ```bash
   pnpm run dev
   ```

The frontend will be available at `http://localhost:5173`

## Deployment to Vercel

### Prerequisites
- Vercel CLI installed: `npm i -g vercel`
- Vercel account

### Deployment Steps

1. **Deploy the Full-Stack Application**:
   ```bash
   cd maintai_backend
   vercel
   ```

2. **Follow the prompts**:
   - Set up and deploy: Yes
   - Which scope: Select your account
   - Link to existing project: No
   - Project name: maintai-predictive-maintenance (or your preferred name)
   - Directory: ./
   - Override settings: No

3. **Set Environment Variables** (if needed):
   ```bash
   vercel env add
   ```

### Important Notes for Vercel Deployment

1. **Static Files**: The built frontend is already copied to the `src/static/` directory
2. **Serverless Functions**: The Flask app is configured to work as a Vercel serverless function
3. **Database**: Uses SQLite for simplicity (consider upgrading to PostgreSQL for production)
4. **CORS**: Already configured to allow cross-origin requests

## API Endpoints

### Machine Management
- `GET /api/machines` - Get list of available machines
- `GET /api/data/{machine_id}` - Get sensor data for a specific machine
- `GET /api/data/latest/{machine_id}` - Get latest sensor reading

### Data Simulation
- `POST /api/data/simulate` - Generate simulated sensor data
  ```json
  {
    "machine_id": "MACHINE_001",
    "count": 100,
    "include_anomalies": true
  }
  ```

### AI/ML Operations
- `POST /api/train` - Train the anomaly detection model
- `POST /api/predict` - Predict anomalies for given data

## Usage Instructions

1. **Select a Machine**: Choose from MACHINE_001 to MACHINE_004
2. **Simulate Data**: Click "Simulate Data" to generate sensor readings
3. **Train AI Model**: Click "Train AI Model" to enable anomaly detection
4. **Monitor**: View real-time charts and anomaly alerts
5. **Analyze**: Switch between sensor data and anomaly detection views

## Technology Stack

### Backend
- **Flask**: Web framework
- **SQLAlchemy**: Database ORM
- **scikit-learn**: Machine learning (Isolation Forest)
- **pandas/numpy**: Data processing
- **Flask-CORS**: Cross-origin resource sharing

### Frontend
- **React**: UI framework
- **Vite**: Build tool
- **Tailwind CSS**: Styling
- **shadcn/ui**: UI components
- **Recharts**: Data visualization
- **Lucide React**: Icons

## Troubleshooting

### Common Issues

1. **CORS Errors**: Ensure Flask-CORS is properly configured
2. **Database Issues**: Delete `src/database/app.db` to reset the database
3. **Model Training**: Ensure sufficient data points (minimum 50) before training
4. **Port Conflicts**: Change ports in configuration if 5000 or 5173 are in use

### Development Tips

1. **Hot Reload**: Frontend supports hot reload during development
2. **API Testing**: Use tools like Postman or curl to test API endpoints
3. **Debugging**: Flask debug mode is enabled for development
4. **Logs**: Check browser console and terminal for error messages

## Production Considerations

1. **Database**: Upgrade from SQLite to PostgreSQL or MongoDB
2. **Security**: Implement proper authentication and authorization
3. **Monitoring**: Add application monitoring and logging
4. **Scaling**: Consider containerization with Docker
5. **Performance**: Implement caching and optimize database queries

## Support

For issues or questions:
1. Check the browser console for frontend errors
2. Check the terminal output for backend errors
3. Verify API endpoints are responding correctly
4. Ensure all dependencies are installed correctly

