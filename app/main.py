# Import custom module
from ais_analyticsCH import *

# Create API
from flask import Flask, jsonify, request
from flask_restful import Api
from flask_swagger_ui import get_swaggerui_blueprint

app = Flask(__name__)
api = Api(app)

SWAGGER_URL = '/swagger'  # URL for exposing Swagger UI (without trailing '/')
API_URL = '/static/swagger.json'  # Our API url (can of course be a local resource)

# Call factory function to create our blueprint
swaggerui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,  # Swagger UI static files will be mapped to '{SWAGGER_URL}/dist/'
    API_URL,
    config={  # Swagger UI config overrides
        'app_name': "PyJPB rest-API Management Gateway"
    },
)


app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)


@app.route("/ptp/vessels/all/20nm", methods=['GET'])
def getAll20nm():
    result, data = PyCH.get_all_within_rad(20.0)  
    referer = request.headers.get("Referer")
    datalen = 10

    if result < datalen:
        datalen = result

    return jsonify(data[:datalen]) if referer != None and ('swagger' in referer.lower()) else jsonify(data)


    
if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=3838)