from flask import Flask, request, jsonify, render_template, redirect, url_for
from database import init_db, add_company, update_company, delete_company, get_company, list_companies

app = Flask(__name__)

# ──────────────────────────────────────────────
# Web UI Routes
# ──────────────────────────────────────────────

@app.route("/")
def index():
    search = request.args.get("search", "")
    status = request.args.get("status", "")
    companies = list_companies(search=search or None, status=status or None)
    return render_template("index.html", companies=companies, search=search, status=status)


@app.route("/add", methods=["POST"])
def web_add():
    data = {
        "company_name": request.form.get("company_name", ""),
        "status": request.form.get("status", "Active"),
        "email1": request.form.get("email1", ""),
        "email2": request.form.get("email2", ""),
        "contact_name": request.form.get("contact_name", ""),
        "last_contact_date": request.form.get("last_contact_date", ""),
        "next_steps": request.form.get("next_steps", ""),
    }
    try:
        add_company(data)
    except ValueError:
        pass  # form has required attr, but guard anyway
    return redirect(url_for("index"))


@app.route("/edit/<company_id>", methods=["GET", "POST"])
def web_edit(company_id):
    if request.method == "POST":
        data = {
            "company_name": request.form.get("company_name", ""),
            "status": request.form.get("status", "Active"),
            "email1": request.form.get("email1", ""),
            "email2": request.form.get("email2", ""),
            "contact_name": request.form.get("contact_name", ""),
            "last_contact_date": request.form.get("last_contact_date", ""),
            "next_steps": request.form.get("next_steps", ""),
        }
        try:
            update_company(company_id, data)
        except ValueError:
            pass
        return redirect(url_for("index"))
    company = get_company(company_id)
    if not company:
        return redirect(url_for("index"))
    return render_template("edit.html", company=company)


@app.route("/delete/<company_id>", methods=["POST"])
def web_delete(company_id):
    delete_company(company_id)
    return redirect(url_for("index"))


# ──────────────────────────────────────────────
# REST API (for AI agents / programmatic access)
# ──────────────────────────────────────────────

@app.route("/api/companies", methods=["GET"])
def api_list():
    """List all companies. Query params: ?search=term&status=Active"""
    search = request.args.get("search")
    status = request.args.get("status")
    return jsonify(list_companies(search=search, status=status))


@app.route("/api/companies", methods=["POST"])
def api_add():
    """Add a new company. JSON body with company fields."""
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400
    try:
        company = add_company(data)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify(company), 201


@app.route("/api/companies/<company_id>", methods=["GET"])
def api_get(company_id):
    """Get a single company by ID."""
    company = get_company(company_id)
    if not company:
        return jsonify({"error": "Company not found"}), 404
    return jsonify(company)


@app.route("/api/companies/<company_id>", methods=["PUT", "PATCH"])
def api_update(company_id):
    """Update a company. JSON body with fields to update."""
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request body must be valid JSON"}), 400
    try:
        company = update_company(company_id, data)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    if not company:
        return jsonify({"error": "Company not found"}), 404
    return jsonify(company)


@app.route("/api/companies/<company_id>", methods=["DELETE"])
def api_delete(company_id):
    """Delete a company by ID."""
    if delete_company(company_id):
        return jsonify({"message": "Deleted"}), 200
    return jsonify({"error": "Company not found"}), 404


# ──────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    print("CRM running at http://localhost:5000")
    print("API docs: GET/POST /api/companies, GET/PUT/DELETE /api/companies/<id>")
    app.run(host="0.0.0.0", port=5000, debug=True)
