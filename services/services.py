#!/usr/bin/python3.11
# -*- coding:utf-8 -*-
import os, sys
print(sys.executable)
print(sys.path)
from pathlib import Path
from flask import Flask

sys.path.insert(0, str(Path(__file__).parent))

def create_app(test_config=None):
    
    app = Flask(__name__, instance_relative_config=True)

    if test_config is None:
        app.config.from_pyfile('config.py', silent=True)
    else:
        app.config.from_mapping(test_config)
    
    app.config['UPLOAD_FOLDER'] = str(Path(__file__).parent.joinpath('upload'))
    
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    from gaia import gaiamerger
    app.register_blueprint(gaiamerger.gm)
    
    return app

application = create_app()
