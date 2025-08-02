import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random

class DataSimulator:
    def __init__(self):
        self.machine_ids = ['MACHINE_001', 'MACHINE_002', 'MACHINE_003', 'MACHINE_004']
        self.status_options = ['running', 'idle', 'maintenance']
        
        # Normal operating ranges
        self.normal_ranges = {
            'temperature': (20, 80),  # Celsius
            'vibration': (0.1, 2.0),  # mm/s
            'pressure': (1.0, 5.0),   # bar
            'current': (10, 50)       # Amperes
        }
        
        # Anomaly multipliers
        self.anomaly_multipliers = {
            'temperature': (1.5, 2.0),
            'vibration': (3.0, 5.0),
            'pressure': (0.3, 0.7),
            'current': (1.8, 2.5)
        }
    
    def generate_normal_data(self, machine_id, count=100):
        """Generate normal operating data for a machine"""
        data = []
        base_time = datetime.utcnow() - timedelta(hours=count)
        
        for i in range(count):
            timestamp = base_time + timedelta(hours=i)
            
            # Generate normal values with some noise
            temperature = np.random.normal(
                np.mean(self.normal_ranges['temperature']), 
                (self.normal_ranges['temperature'][1] - self.normal_ranges['temperature'][0]) * 0.1
            )
            
            vibration = np.random.normal(
                np.mean(self.normal_ranges['vibration']), 
                (self.normal_ranges['vibration'][1] - self.normal_ranges['vibration'][0]) * 0.1
            )
            
            pressure = np.random.normal(
                np.mean(self.normal_ranges['pressure']), 
                (self.normal_ranges['pressure'][1] - self.normal_ranges['pressure'][0]) * 0.1
            )
            
            current = np.random.normal(
                np.mean(self.normal_ranges['current']), 
                (self.normal_ranges['current'][1] - self.normal_ranges['current'][0]) * 0.1
            )
            
            status = np.random.choice(self.status_options, p=[0.7, 0.2, 0.1])
            
            data.append({
                'machine_id': machine_id,
                'timestamp': timestamp,
                'temperature': max(0, temperature),
                'vibration': max(0, vibration),
                'pressure': max(0, pressure),
                'current': max(0, current),
                'status': status
            })
        
        return data
    
    def generate_anomaly_data(self, machine_id, count=10):
        """Generate anomalous data that could indicate potential failures"""
        data = []
        base_time = datetime.utcnow()
        
        for i in range(count):
            timestamp = base_time + timedelta(minutes=i * 5)
            
            # Introduce anomalies
            temp_multiplier = np.random.uniform(*self.anomaly_multipliers['temperature'])
            vib_multiplier = np.random.uniform(*self.anomaly_multipliers['vibration'])
            press_multiplier = np.random.uniform(*self.anomaly_multipliers['pressure'])
            curr_multiplier = np.random.uniform(*self.anomaly_multipliers['current'])
            
            temperature = np.mean(self.normal_ranges['temperature']) * temp_multiplier
            vibration = np.mean(self.normal_ranges['vibration']) * vib_multiplier
            pressure = np.mean(self.normal_ranges['pressure']) * press_multiplier
            current = np.mean(self.normal_ranges['current']) * curr_multiplier
            
            # Add some noise
            temperature += np.random.normal(0, 5)
            vibration += np.random.normal(0, 0.5)
            pressure += np.random.normal(0, 0.2)
            current += np.random.normal(0, 2)
            
            status = 'running'  # Anomalies typically occur during operation
            
            data.append({
                'machine_id': machine_id,
                'timestamp': timestamp,
                'temperature': max(0, temperature),
                'vibration': max(0, vibration),
                'pressure': max(0, pressure),
                'current': max(0, current),
                'status': status
            })
        
        return data
    
    def generate_mixed_data(self, machine_id, normal_count=100, anomaly_count=10):
        """Generate a mix of normal and anomalous data"""
        normal_data = self.generate_normal_data(machine_id, normal_count)
        anomaly_data = self.generate_anomaly_data(machine_id, anomaly_count)
        
        # Combine and sort by timestamp
        all_data = normal_data + anomaly_data
        all_data.sort(key=lambda x: x['timestamp'])
        
        return all_data
    
    def get_latest_data_point(self, machine_id):
        """Generate a single latest data point for real-time simulation"""
        # 80% chance of normal data, 20% chance of anomaly
        if random.random() < 0.8:
            data = self.generate_normal_data(machine_id, 1)
        else:
            data = self.generate_anomaly_data(machine_id, 1)
        
        return data[0]

