from flask import Blueprint, request, jsonify
from src.models.sensor_data import db, SensorData
from src.services.data_simulator import DataSimulator
from src.services.anomaly_detector import AnomalyDetector
from datetime import datetime, timedelta
import os

sensor_bp = Blueprint('sensor', __name__)

# Initialize services
data_simulator = DataSimulator()
anomaly_detector = AnomalyDetector()

# Try to load pre-trained model, if not available, we'll train on first request
model_path = os.path.join(os.path.dirname(__file__), '..', 'models', 'anomaly_model.pkl')
anomaly_detector.load_model(model_path)

@sensor_bp.route('/machines', methods=['GET'])
def get_machines():
    """Get list of available machines"""
    machines = data_simulator.machine_ids
    return jsonify({
        'success': True,
        'machines': machines
    })

@sensor_bp.route('/data/simulate', methods=['POST'])
def simulate_data():
    """Generate and store simulated sensor data"""
    try:
        data = request.get_json()
        machine_id = data.get('machine_id', 'MACHINE_001')
        count = data.get('count', 100)
        include_anomalies = data.get('include_anomalies', True)
        
        if include_anomalies:
            simulated_data = data_simulator.generate_mixed_data(machine_id, count, count // 10)
        else:
            simulated_data = data_simulator.generate_normal_data(machine_id, count)
        
        # Store in database
        for data_point in simulated_data:
            sensor_data = SensorData(
                machine_id=data_point['machine_id'],
                timestamp=data_point['timestamp'],
                temperature=data_point['temperature'],
                vibration=data_point['vibration'],
                pressure=data_point['pressure'],
                current=data_point['current'],
                status=data_point['status']
            )
            db.session.add(sensor_data)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Generated {len(simulated_data)} data points for {machine_id}',
            'count': len(simulated_data)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sensor_bp.route('/data/<machine_id>', methods=['GET'])
def get_sensor_data(machine_id):
    """Get sensor data for a specific machine"""
    try:
        # Get query parameters
        limit = request.args.get('limit', 100, type=int)
        hours = request.args.get('hours', 24, type=int)
        
        # Calculate time range
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        # Query database
        query = SensorData.query.filter(
            SensorData.machine_id == machine_id,
            SensorData.timestamp >= start_time,
            SensorData.timestamp <= end_time
        ).order_by(SensorData.timestamp.desc()).limit(limit)
        
        sensor_data = query.all()
        
        return jsonify({
            'success': True,
            'machine_id': machine_id,
            'data': [data.to_dict() for data in sensor_data],
            'count': len(sensor_data)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sensor_bp.route('/data/latest/<machine_id>', methods=['GET'])
def get_latest_data(machine_id):
    """Get the latest sensor data point for a machine"""
    try:
        # Generate a new data point
        latest_data = data_simulator.get_latest_data_point(machine_id)
        
        # If model is trained, predict anomaly
        if anomaly_detector.is_trained:
            is_anomaly, anomaly_score = anomaly_detector.predict_single(latest_data)
            latest_data['is_anomaly'] = bool(is_anomaly)
            latest_data['anomaly_score'] = float(anomaly_score)
        else:
            latest_data['is_anomaly'] = False
            latest_data['anomaly_score'] = 0.0
        
        # Store in database
        sensor_data = SensorData(
            machine_id=latest_data['machine_id'],
            timestamp=latest_data['timestamp'],
            temperature=latest_data['temperature'],
            vibration=latest_data['vibration'],
            pressure=latest_data['pressure'],
            current=latest_data['current'],
            status=latest_data['status'],
            anomaly_score=latest_data['anomaly_score'],
            is_anomaly=latest_data['is_anomaly']
        )
        db.session.add(sensor_data)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': latest_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sensor_bp.route('/train', methods=['POST'])
def train_model():
    """Train the anomaly detection model"""
    try:
        # Get training data from database
        training_data = SensorData.query.limit(1000).all()
        
        if len(training_data) < 50:
            return jsonify({
                'success': False,
                'error': 'Not enough data for training. Need at least 50 data points.'
            }), 400
        
        # Convert to list of dictionaries
        training_data_list = [data.to_dict() for data in training_data]
        
        # Train the model
        success = anomaly_detector.train(training_data_list)
        
        if success:
            # Save the model
            os.makedirs(os.path.dirname(model_path), exist_ok=True)
            anomaly_detector.save_model(model_path)
            
            return jsonify({
                'success': True,
                'message': f'Model trained successfully with {len(training_data)} data points'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to train model'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sensor_bp.route('/predict', methods=['POST'])
def predict_anomalies():
    """Predict anomalies for given data"""
    try:
        if not anomaly_detector.is_trained:
            return jsonify({
                'success': False,
                'error': 'Model not trained. Please train the model first.'
            }), 400
        
        data = request.get_json()
        machine_id = data.get('machine_id')
        
        if machine_id:
            # Get recent data for the machine
            recent_data = SensorData.query.filter(
                SensorData.machine_id == machine_id
            ).order_by(SensorData.timestamp.desc()).limit(100).all()
            
            if not recent_data:
                return jsonify({
                    'success': False,
                    'error': f'No data found for machine {machine_id}'
                }), 404
            
            # Convert to list of dictionaries
            data_list = [data.to_dict() for data in recent_data]
            
        else:
            # Use provided data
            data_list = data.get('data', [])
        
        if not data_list:
            return jsonify({
                'success': False,
                'error': 'No data provided for prediction'
            }), 400
        
        # Make predictions
        is_anomaly, anomaly_scores = anomaly_detector.predict(data_list)
        
        # Combine results
        results = []
        for i, data_point in enumerate(data_list):
            result = data_point.copy()
            result['is_anomaly'] = bool(is_anomaly[i])
            result['anomaly_score'] = float(anomaly_scores[i])
            results.append(result)
        
        return jsonify({
            'success': True,
            'predictions': results,
            'anomaly_count': int(sum(is_anomaly))
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

