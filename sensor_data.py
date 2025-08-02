from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class SensorData(db.Model):
    __tablename__ = 'sensor_data'
    
    id = db.Column(db.Integer, primary_key=True)
    machine_id = db.Column(db.String(50), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    temperature = db.Column(db.Float, nullable=False)
    vibration = db.Column(db.Float, nullable=False)
    pressure = db.Column(db.Float, nullable=False)
    current = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False)
    anomaly_score = db.Column(db.Float, default=0.0)
    is_anomaly = db.Column(db.Boolean, default=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'machine_id': self.machine_id,
            'timestamp': self.timestamp.isoformat(),
            'temperature': self.temperature,
            'vibration': self.vibration,
            'pressure': self.pressure,
            'current': self.current,
            'status': self.status,
            'anomaly_score': self.anomaly_score,
            'is_anomaly': self.is_anomaly
        }

