from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_absolute_error, r2_score
import joblib
import os
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS untuk frontend React/Flutter

class HousePricePredictor:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = [
            'luas_tanah', 'luas_bangunan', 'jumlah_kamar_tidur', 
            'jumlah_kamar_mandi', 'jumlah_lantai', 'umur_bangunan',
            'jarak_ke_pusat_kota', 'lokasi', 'tipe_rumah'
        ]
        self.is_trained = False
        
    def generate_sample_data(self, n_samples=1000):
        """Generate sample data untuk training"""
        np.random.seed(42)
        
        # Generate random features
        data = {
            'luas_tanah': np.random.normal(150, 50, n_samples).clip(50, 500),
            'luas_bangunan': np.random.normal(100, 30, n_samples).clip(30, 300),
            'jumlah_kamar_tidur': np.random.choice([1, 2, 3, 4, 5], n_samples, p=[0.1, 0.2, 0.4, 0.2, 0.1]),
            'jumlah_kamar_mandi': np.random.choice([1, 2, 3, 4], n_samples, p=[0.2, 0.5, 0.2, 0.1]),
            'jumlah_lantai': np.random.choice([1, 2, 3], n_samples, p=[0.6, 0.3, 0.1]),
            'umur_bangunan': np.random.randint(0, 30, n_samples),
            'jarak_ke_pusat_kota': np.random.normal(10, 5, n_samples).clip(1, 25),
            'lokasi': np.random.choice(['Jakarta Pusat', 'Jakarta Selatan', 'Jakarta Utara', 
                                     'Jakarta Barat', 'Jakarta Timur', 'Bandung', 'Surabaya'], n_samples),
            'tipe_rumah': np.random.choice(['Minimalis', 'Modern', 'Klasik', 'Cluster'], n_samples)
        }
        
        df = pd.DataFrame(data)
        
        # Generate realistic prices based on features
        base_price = 500_000_000  # Base price 500 juta
        
        # Price calculation logic
        price = (
            base_price +
            df['luas_tanah'] * 2_000_000 +  # 2 juta per m2 tanah
            df['luas_bangunan'] * 3_000_000 +  # 3 juta per m2 bangunan
            df['jumlah_kamar_tidur'] * 50_000_000 +  # 50 juta per kamar tidur
            df['jumlah_kamar_mandi'] * 25_000_000 +  # 25 juta per kamar mandi
            df['jumlah_lantai'] * 100_000_000 -  # 100 juta per lantai
            df['umur_bangunan'] * 10_000_000 -  # Depreciation 10 juta per tahun
            df['jarak_ke_pusat_kota'] * 20_000_000  # 20 juta per km dari pusat
        )
        
        # Location multiplier
        location_multiplier = {
            'Jakarta Pusat': 1.5, 'Jakarta Selatan': 1.3, 'Jakarta Utara': 1.1,
            'Jakarta Barat': 1.0, 'Jakarta Timur': 0.9, 'Bandung': 0.7, 'Surabaya': 0.8
        }
        df['location_mult'] = df['lokasi'].map(location_multiplier)
        price *= df['location_mult']
        
        # Type multiplier
        type_multiplier = {'Minimalis': 1.0, 'Modern': 1.2, 'Klasik': 1.1, 'Cluster': 1.3}
        df['type_mult'] = df['tipe_rumah'].map(type_multiplier)
        price *= df['type_mult']
        
        # Add some noise
        price += np.random.normal(0, price * 0.1)
        price = price.clip(100_000_000, 5_000_000_000)  # Limit between 100 juta - 5 miliar
        
        df['harga'] = price.round(-6)  # Round to nearest million
        df = df.drop(['location_mult', 'type_mult'], axis=1)
        
        return df
    
    def preprocess_data(self, df, is_training=True):
        """Preprocess data for training or prediction"""
        df_processed = df.copy()
        
        # Handle categorical variables
        categorical_columns = ['lokasi', 'tipe_rumah']
        
        for col in categorical_columns:
            if is_training:
                # Fit and transform during training
                if col not in self.label_encoders:
                    self.label_encoders[col] = LabelEncoder()
                df_processed[col] = self.label_encoders[col].fit_transform(df_processed[col])
            else:
                # Only transform during prediction
                if col in self.label_encoders:
                    # Handle unseen categories
                    unknown_mask = ~df_processed[col].isin(self.label_encoders[col].classes_)
                    df_processed.loc[unknown_mask, col] = self.label_encoders[col].classes_[0]
                    df_processed[col] = self.label_encoders[col].transform(df_processed[col])
        
        return df_processed
    
    def train_model(self):
        """Train the prediction model"""
        try:
            logger.info("Generating training data...")
            df = self.generate_sample_data(1500)
            
            logger.info("Preprocessing data...")
            df_processed = self.preprocess_data(df, is_training=True)
            
            # Separate features and target
            X = df_processed[self.feature_columns]
            y = df_processed['harga']
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Train model
            logger.info("Training Random Forest model...")
            self.model = RandomForestRegressor(
                n_estimators=100,
                random_state=42,
                max_depth=15,
                min_samples_split=5,
                min_samples_leaf=2
            )
            
            self.model.fit(X_train_scaled, y_train)
            
            # Evaluate model
            y_pred = self.model.predict(X_test_scaled)
            mae = mean_absolute_error(y_test, y_pred)
            r2 = r2_score(y_test, y_pred)
            
            logger.info(f"Model trained successfully!")
            logger.info(f"Mean Absolute Error: Rp {mae:,.0f}")
            logger.info(f"R² Score: {r2:.3f}")
            
            self.is_trained = True
            
            # Save model
            self.save_model()
            
        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            raise
    
    def predict(self, features):
        """Make price prediction"""
        if not self.is_trained:
            raise ValueError("Model belum dilatih. Silakan latih model terlebih dahulu.")
        
        try:
            # Convert to DataFrame
            df = pd.DataFrame([features])
            
            # Preprocess
            df_processed = self.preprocess_data(df, is_training=False)
            
            # Scale features
            X_scaled = self.scaler.transform(df_processed[self.feature_columns])
            
            # Predict
            prediction = self.model.predict(X_scaled)[0]
            
            return max(0, prediction)  # Ensure non-negative price
            
        except Exception as e:
            logger.error(f"Error making prediction: {str(e)}")
            raise
    
    def save_model(self):
        """Save trained model"""
        try:
            os.makedirs('models', exist_ok=True)
            joblib.dump(self.model, 'models/house_price_model.pkl')
            joblib.dump(self.scaler, 'models/scaler.pkl')
            joblib.dump(self.label_encoders, 'models/label_encoders.pkl')
            logger.info("Model saved successfully!")
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
    
    def load_model(self):
        """Load trained model"""
        try:
            if (os.path.exists('models/house_price_model.pkl') and 
                os.path.exists('models/scaler.pkl') and 
                os.path.exists('models/label_encoders.pkl')):
                
                self.model = joblib.load('models/house_price_model.pkl')
                self.scaler = joblib.load('models/scaler.pkl')
                self.label_encoders = joblib.load('models/label_encoders.pkl')
                self.is_trained = True
                logger.info("Model loaded successfully!")
                return True
            return False
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            return False

# Initialize predictor
predictor = HousePricePredictor()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_trained': predictor.is_trained
    })

@app.route('/train', methods=['POST'])
def train_model():
    """Train the model"""
    try:
        predictor.train_model()
        return jsonify({
            'success': True,
            'message': 'Model berhasil dilatih!'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/predict', methods=['POST'])
def predict_price():
    """Predict house price"""
    try:
        # Get data from request
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'Data tidak ditemukan dalam request'
            }), 400
        
        # Validate required fields
        required_fields = [
            'luas_tanah', 'luas_bangunan', 'jumlah_kamar_tidur',
            'jumlah_kamar_mandi', 'jumlah_lantai', 'umur_bangunan',
            'jarak_ke_pusat_kota', 'lokasi', 'tipe_rumah'
        ]
        
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({
                'success': False,
                'error': f'Field berikut diperlukan: {", ".join(missing_fields)}'
            }), 400
        
        # Make prediction
        predicted_price = predictor.predict(data)
        
        return jsonify({
            'success': True,
            'predicted_price': float(predicted_price),
            'formatted_price': f"Rp {predicted_price:,.0f}",
            'input_features': data
        })
        
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Terjadi kesalahan saat melakukan prediksi'
        }), 500

@app.route('/features', methods=['GET'])
def get_feature_info():
    """Get information about required features"""
    feature_info = {
        'required_features': {
            'luas_tanah': {
                'type': 'number',
                'description': 'Luas tanah dalam m²',
                'example': 150
            },
            'luas_bangunan': {
                'type': 'number', 
                'description': 'Luas bangunan dalam m²',
                'example': 100
            },
            'jumlah_kamar_tidur': {
                'type': 'integer',
                'description': 'Jumlah kamar tidur',
                'example': 3
            },
            'jumlah_kamar_mandi': {
                'type': 'integer',
                'description': 'Jumlah kamar mandi', 
                'example': 2
            },
            'jumlah_lantai': {
                'type': 'integer',
                'description': 'Jumlah lantai',
                'example': 1
            },
            'umur_bangunan': {
                'type': 'integer',
                'description': 'Umur bangunan dalam tahun',
                'example': 5
            },
            'jarak_ke_pusat_kota': {
                'type': 'number',
                'description': 'Jarak ke pusat kota dalam km',
                'example': 10.5
            },
            'lokasi': {
                'type': 'string',
                'description': 'Lokasi rumah',
                'options': ['Jakarta Pusat', 'Jakarta Selatan', 'Jakarta Utara', 
                           'Jakarta Barat', 'Jakarta Timur', 'Bandung', 'Surabaya'],
                'example': 'Jakarta Selatan'
            },
            'tipe_rumah': {
                'type': 'string', 
                'description': 'Tipe rumah',
                'options': ['Minimalis', 'Modern', 'Klasik', 'Cluster'],
                'example': 'Modern'
            }
        },
        'sample_request': {
            'luas_tanah': 150,
            'luas_bangunan': 100,
            'jumlah_kamar_tidur': 3,
            'jumlah_kamar_mandi': 2,
            'jumlah_lantai': 1,
            'umur_bangunan': 5,
            'jarak_ke_pusat_kota': 10.5,
            'lokasi': 'Jakarta Selatan',
            'tipe_rumah': 'Modern'
        }
    }
    
    return jsonify(feature_info)

if __name__ == '__main__':
    # Try to load existing model, if not available, train new one
    if not predictor.load_model():
        logger.info("No existing model found. Training new model...")
        predictor.train_model()
    
    # Run the Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)