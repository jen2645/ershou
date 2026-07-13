import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask
from flask_wtf.csrf import CSRFProtect
from src.config import Config
from src.models.database import init_db, db
from src.blueprints.users import users_bp
from src.blueprints.products import products_bp
from src.blueprints.orders import orders_bp
from src.blueprints.ai import ai_bp

def create_app():
    app_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app = Flask(__name__, 
                template_folder=os.path.join(app_root, 'templates'), 
                static_folder=os.path.join(app_root, 'static'))
    app.config.from_object(Config)
    
    init_db(app)
    
    CSRFProtect(app)
    
    app.register_blueprint(users_bp, url_prefix='/')
    app.register_blueprint(products_bp, url_prefix='/')
    app.register_blueprint(orders_bp, url_prefix='/')
    app.register_blueprint(ai_bp, url_prefix='/')
    
    @app.context_processor
    def inject_categories():
        from src.models.database import Category
        categories = Category.query.all()
        return dict(categories=categories)
    
    return app

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
