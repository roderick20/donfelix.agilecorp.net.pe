import os

from waitress import serve

from app import app

if __name__ == '__main__':
    port = int(os.environ.get('HTTP_PLATFORM_PORT', '9018'))
    serve(app, host='127.0.0.1', port=port)
