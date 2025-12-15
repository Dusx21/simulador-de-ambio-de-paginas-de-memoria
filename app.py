from flask import (
    Flask,
    jsonify,
    request,
    make_response,
    render_template
)
from flask_cors import CORS

from src.validate import (
    validate_payload,
    validate_compare_payload,
    ValidationError
)
from src.algorithms import simulate, compare_algorithms


def create_app() -> Flask:
    app = Flask(__name__)

    # CORS habilitado solo para la API
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # =========================================================
    # FRONTEND
    # =========================================================
    @app.get("/")
    def home():
        # Abre templates/index.html
        return render_template("index.html")

    # =========================================================
    # HEALTH CHECK
    # =========================================================
    @app.get("/api/health")
    def health():
        return jsonify({
            "status": "ok",
            "service": "page-replacement-simulator"
        }), 200

    # =========================================================
    # SIMULACIÓN INDIVIDUAL
    # =========================================================
    @app.route("/api/simulate", methods=["POST", "OPTIONS"])
    def simulate_endpoint():
        # 👉 Preflight CORS
        if request.method == "OPTIONS":
            return make_response("", 200)

        try:
            payload = request.get_json(silent=True)
            if payload is None:
                raise ValidationError("JSON inválido o vacío.")

            reference_string, frames, algorithm = validate_payload(payload)
            result = simulate(reference_string, frames, algorithm)

            return jsonify({
                "ok": True,
                "result": result.to_dict()
            }), 200

        except ValidationError as e:
            return jsonify({
                "ok": False,
                "error": {
                    "type": "VALIDATION_ERROR",
                    "message": str(e)
                }
            }), 400

        except Exception as e:
            return jsonify({
                "ok": False,
                "error": {
                    "type": "INTERNAL_ERROR",
                    "message": "Error inesperado en la simulación.",
                    "detail": str(e)
                }
            }), 500

    # =========================================================
    # COMPARACIÓN DE ALGORITMOS
    # =========================================================
    @app.route("/api/compare", methods=["POST", "OPTIONS"])
    def compare_endpoint():
        # 👉 Preflight CORS
        if request.method == "OPTIONS":
            return make_response("", 200)

        try:
            payload = request.get_json(silent=True)
            if payload is None:
                raise ValidationError("JSON inválido o vacío.")

            reference_string, frames, include_steps = validate_compare_payload(payload)
            comparison = compare_algorithms(
                reference_string,
                frames,
                include_steps=include_steps
            )

            return jsonify({
                "ok": True,
                "comparison": comparison
            }), 200

        except ValidationError as e:
            return jsonify({
                "ok": False,
                "error": {
                    "type": "VALIDATION_ERROR",
                    "message": str(e)
                }
            }), 400

        except Exception as e:
            return jsonify({
                "ok": False,
                "error": {
                    "type": "INTERNAL_ERROR",
                    "message": "Error inesperado en la comparación.",
                    "detail": str(e)
                }
            }), 500

    # IMPORTANTE: devolver la app
    return app


# =============================================================
# ENTRY POINT
# =============================================================
if __name__ == "__main__":
    app = create_app()
    app.run(host="127.0.0.1", port=5000, debug=True)
