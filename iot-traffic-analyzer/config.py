import os

SECRET_KEY = 'iot-traffic-analyzer-secret-key-2024'
UPLOAD_FOLDER = os.path.join('static', 'uploads')
MAX_CONTENT_LENGTH = 512 * 1024 * 1024  # 512MB — large dataset support
ALLOWED_EXTENSIONS = {'csv'}

EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USER = ''
EMAIL_PASS = ''
EMAIL_RECIPIENT = ''

DEBUG = True
SESSION_TYPE = 'filesystem'
TEMP_FOLDER = 'temp_data'

# External CSV folder — files here can be loaded directly without upload
EXTERNAL_CSV_FOLDER = r'E:\CSV'
