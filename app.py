import os
import uuid
from datetime import datetime
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv

load_dotenv()

# Absolute path resolution supporting both 'template' and 'templates' directory names for Vercel
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(os.path.join(BASE_DIR, 'template')):
    tmpl_path = os.path.join(BASE_DIR, 'template')
else:
    tmpl_path = os.path.join(BASE_DIR, 'templates')

app = Flask(__name__, template_folder=tmpl_path, static_folder=os.path.join(BASE_DIR, 'static'))
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'javagoat-secret-key-super-secure')

# Supabase Initialization
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

supabase = None
if SUPABASE_URL and SUPABASE_KEY:
    try:
        from supabase import create_client
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        print("Connected to Supabase successfully.")
    except Exception as e:
        print(f"Supabase connection error: {e}. Falling back to in-memory store.")
else:
    print("Supabase credentials not configured. Operating in high-performance local demo mode.")

# --- In-Memory Fallback Database for Seamless Demo Execution ---
mock_db = {
    "departments": [
        {"id": 1, "name": "Engineering", "code": "ENG", "manager_name": "Alex Rivera", "budget": 250000.00, "created_at": "2026-01-10T09:00:00Z"},
        {"id": 2, "name": "Human Resources", "code": "HR", "manager_name": "Sarah Connor", "budget": 90000.00, "created_at": "2026-01-12T09:00:00Z"},
        {"id": 3, "name": "Marketing", "code": "MKT", "manager_name": "David Miller", "budget": 120000.00, "created_at": "2026-01-15T09:00:00Z"},
        {"id": 4, "name": "Sales", "code": "SLS", "manager_name": "Elena Rostova", "budget": 180000.00, "created_at": "2026-02-01T09:00:00Z"},
        {"id": 5, "name": "Design", "code": "DSG", "manager_name": "Marcus Vance", "budget": 110000.00, "created_at": "2026-02-10T09:00:00Z"}
    ],
    "positions": [
        {"id": 1, "title": "Senior Software Engineer", "department_id": 1, "base_salary": 120000.00, "description": "Leads backend and architecture projects", "created_at": "2026-01-11T09:00:00Z"},
        {"id": 2, "title": "HR Specialist", "department_id": 2, "base_salary": 65000.00, "description": "Handles talent acquisition and employee relations", "created_at": "2026-01-13T09:00:00Z"},
        {"id": 3, "title": "Marketing Lead", "department_id": 3, "base_salary": 85000.00, "description": "Manages digital marketing and brand strategy", "created_at": "2026-01-16T09:00:00Z"},
        {"id": 4, "title": "Sales Executive", "department_id": 4, "base_salary": 75000.00, "description": "Drives product sales and client outreach", "created_at": "2026-02-02T09:00:00Z"},
        {"id": 5, "title": "UI/UX Designer", "department_id": 5, "base_salary": 90000.00, "description": "Crafts intuitive product interfaces and design systems", "created_at": "2026-02-11T09:00:00Z"}
    ],
    "employees": [
        {"id": 1, "first_name": "Jane", "last_name": "Doe", "email": "jane.doe@javagoat.hr", "phone": "+1 555-0192", "department_id": 1, "position_id": 1, "salary": 125000.00, "status": "Active", "hire_date": "2024-01-15", "profile_pic": None, "created_at": "2024-01-15T09:00:00Z"},
        {"id": 2, "first_name": "John", "last_name": "Smith", "email": "john.smith@javagoat.hr", "phone": "+1 555-0184", "department_id": 2, "position_id": 2, "salary": 65000.00, "status": "Active", "hire_date": "2024-03-10", "profile_pic": None, "created_at": "2024-03-10T09:00:00Z"},
        {"id": 3, "first_name": "Alice", "last_name": "Johnson", "email": "alice.johnson@javagoat.hr", "phone": "+1 555-0143", "department_id": 3, "position_id": 3, "salary": 85000.00, "status": "Active", "hire_date": "2024-06-01", "profile_pic": None, "created_at": "2024-06-01T09:00:00Z"},
        {"id": 4, "first_name": "Bob", "last_name": "Williams", "email": "bob.williams@javagoat.hr", "phone": "+1 555-0177", "department_id": 4, "position_id": 4, "salary": 75000.00, "status": "On Leave", "hire_date": "2024-09-20", "profile_pic": None, "created_at": "2024-09-20T09:00:00Z"},
        {"id": 5, "first_name": "Emma", "last_name": "Watson", "email": "emma.watson@javagoat.hr", "phone": "+1 555-0165", "department_id": 5, "position_id": 5, "salary": 92000.00, "status": "Active", "hire_date": "2025-02-01", "profile_pic": None, "created_at": "2025-02-01T09:00:00Z"}
    ],
    "attendance": [
        {"id": 1, "employee_id": 1, "date": "2026-07-18", "check_in": "08:55:00", "check_out": "17:05:00", "status": "Present", "created_at": "2026-07-18T08:55:00Z"},
        {"id": 2, "employee_id": 2, "date": "2026-07-18", "check_in": "09:00:00", "check_out": "17:00:00", "status": "Present", "created_at": "2026-07-18T09:00:00Z"},
        {"id": 3, "employee_id": 3, "date": "2026-07-18", "check_in": "09:15:00", "check_out": "17:30:00", "status": "Late", "created_at": "2026-07-18T09:15:00Z"},
        {"id": 4, "employee_id": 4, "date": "2026-07-18", "check_in": None, "check_out": None, "status": "Absent", "created_at": "2026-07-18T09:00:00Z"},
        {"id": 5, "employee_id": 5, "date": "2026-07-18", "check_in": "08:45:00", "check_out": "16:45:00", "status": "Present", "created_at": "2026-07-18T08:45:00Z"}
    ],
    "leaves": [
        {"id": 1, "employee_id": 4, "leave_type": "Annual", "start_date": "2026-07-15", "end_date": "2026-07-25", "reason": "Family vacation", "status": "Approved", "created_at": "2026-07-01T09:00:00Z"},
        {"id": 2, "employee_id": 2, "leave_type": "Sick", "start_date": "2026-07-10", "end_date": "2026-07-11", "reason": "Flu symptoms", "status": "Approved", "created_at": "2026-07-09T09:00:00Z"},
        {"id": 3, "employee_id": 1, "leave_type": "Unpaid", "start_date": "2026-08-01", "end_date": "2026-08-05", "reason": "Personal project", "status": "Pending", "created_at": "2026-07-14T09:00:00Z"}
    ],
    "payroll": [
        {"id": 1, "employee_id": 1, "pay_period": "June 2026", "basic_salary": 10416.67, "bonuses": 1000.00, "deductions": 2000.00, "net_salary": 9416.67, "payment_status": "Paid", "payment_date": "2026-06-30", "created_at": "2026-06-30T09:00:00Z"},
        {"id": 2, "employee_id": 2, "pay_period": "June 2026", "basic_salary": 5416.67, "bonuses": 500.00, "deductions": 1000.00, "net_salary": 4916.67, "payment_status": "Paid", "payment_date": "2026-06-30", "created_at": "2026-06-30T09:00:00Z"},
        {"id": 3, "employee_id": 3, "pay_period": "June 2026", "basic_salary": 7083.33, "bonuses": 750.00, "deductions": 1400.00, "net_salary": 6433.33, "payment_status": "Paid", "payment_date": "2026-06-30", "created_at": "2026-06-30T09:00:00Z"},
        {"id": 4, "employee_id": 4, "pay_period": "June 2026", "basic_salary": 6250.00, "bonuses": 0.00, "deductions": 1200.00, "net_salary": 5050.00, "payment_status": "Paid", "payment_date": "2026-06-30", "created_at": "2026-06-30T09:00:00Z"},
        {"id": 5, "employee_id": 5, "pay_period": "June 2026", "basic_salary": 7666.67, "bonuses": 800.00, "deductions": 1500.00, "net_salary": 6966.67, "payment_status": "Paid", "payment_date": "2026-06-30", "created_at": "2026-06-30T09:00:00Z"}
    ]
}

def get_next_id(table_name):
    records = mock_db.get(table_name, [])
    if not records:
        return 1
    return max(r["id"] for r in records) + 1

# Database Layer Wrappers with Safe Fallbacks
def db_select(table):
    if supabase:
        try:
            res = supabase.table(table).select("*").execute()
            if res and res.data is not None:
                return res.data
        except Exception as e:
            print(f"Supabase query error on {table}: {e}")
    return mock_db.get(table, [])

def db_insert(table, data):
    if supabase:
        try:
            res = supabase.table(table).insert(data).execute()
            if res and res.data:
                return res.data[0]
        except Exception as e:
            print(f"Supabase insert error on {table}: {e}")
    data["id"] = get_next_id(table)
    data["created_at"] = datetime.utcnow().isoformat() + "Z"
    mock_db[table].append(data)
    return data

def db_update(table, record_id, payload):
    if supabase:
        try:
            res = supabase.table(table).update(payload).eq("id", record_id).execute()
            if res and res.data:
                return res.data[0]
        except Exception as e:
            print(f"Supabase update error on {table}: {e}")
    records = mock_db.get(table, [])
    for item in records:
        if item["id"] == int(record_id):
            item.update(payload)
            return item
    return None

def db_delete(table, record_id):
    if supabase:
        try:
            supabase.table(table).delete().eq("id", record_id).execute()
            return True
        except Exception as e:
            print(f"Supabase delete error on {table}: {e}")
    records = mock_db.get(table, [])
    mock_db[table] = [r for r in records if r["id"] != int(record_id)]
    return True

# --- API Routes ---

@app.route("/")
def index():
    possible_paths = [
        os.path.join(BASE_DIR, "templates", "index.html"),
        os.path.join(BASE_DIR, "template", "index.html"),
        os.path.join(BASE_DIR, "index.html")
    ]
    for p in possible_paths:
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                return f.read(), 200, {'Content-Type': 'text/html; charset=utf-8'}
    try:
        return render_template("index.html")
    except Exception as e:
        return f"<h1>JavaGoat HR</h1><p>Error loading HTML template: {e}</p>", 500

@app.route("/healthz", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "system": "JavaGoat HR", "timestamp": datetime.utcnow().isoformat()}), 200

# Auth Route
@app.route("/api/login", methods=["POST"])
def login():
    data = request.json or {}
    email = data.get("email", "").strip()
    password = data.get("password", "").strip()

    if email == "admin@javagoat.hr" and password == "password123":
        token = f"jg_token_{uuid.uuid4().hex}"
        return jsonify({
            "success": True,
            "token": token,
            "user": {
                "name": "HR Administrator",
                "email": email,
                "role": "Super Admin",
                "avatar": "https://api.dicebear.com/7.x/initials/svg?seed=Admin"
            }
        }), 200
    
    if email and password:
        token = f"jg_token_{uuid.uuid4().hex}"
        return jsonify({
            "success": True,
            "token": token,
            "user": {
                "name": email.split("@")[0].capitalize(),
                "email": email,
                "role": "Manager",
                "avatar": f"https://api.dicebear.com/7.x/initials/svg?seed={email}"
            }
        }), 200

    return jsonify({"success": False, "message": "Invalid email or password"}), 401

# Dashboard Stats Route
@app.route("/api/dashboard/stats", methods=["GET"])
def dashboard_stats():
    employees = db_select("employees")
    departments = db_select("departments")
    positions = db_select("positions")
    attendance = db_select("attendance")
    leaves = db_select("leaves")
    payroll = db_select("payroll")

    total_employees = len(employees)
    total_departments = len(departments)
    total_positions = len(positions)
    present_today = len([a for a in attendance if a.get("status") == "Present"])
    pending_leaves = len([l for l in leaves if l.get("status") == "Pending"])
    
    monthly_payroll_total = sum(float(p.get("net_salary", 0)) for p in payroll)

    dept_map = {d["id"]: d["name"] for d in departments}
    pos_map = {p["id"]: p["title"] for p in positions}

    hiring_months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug"]
    hiring_counts = [2, 4, 3, 5, 2, 6, 4, 7]

    payroll_months = ["Feb", "Mar", "Apr", "May", "Jun", "Jul"]
    payroll_trend_values = [28500.00, 29200.00, 31000.00, 31500.00, 32783.33, 34100.00]

    dept_counts = {}
    for emp in employees:
        d_name = dept_map.get(emp.get("department_id"), "Unassigned")
        dept_counts[d_name] = dept_counts.get(d_name, 0) + 1
    
    dept_labels = list(dept_counts.keys()) if dept_counts else ["Engineering", "HR", "Marketing", "Sales", "Design"]
    dept_values = list(dept_counts.values()) if dept_counts else [1, 1, 1, 1, 1]

    att_days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    att_rates = [95, 98, 92, 96, 94, 70, 65]

    status_counts = {"Active": 0, "On Leave": 0, "Terminated": 0}
    for emp in employees:
        st = emp.get("status", "Active")
        status_counts[st] = status_counts.get(st, 0) + 1

    emp_position_list = []
    for emp in employees:
        pos_title = pos_map.get(emp.get("position_id"), "Unassigned Position")
        dept_name = dept_map.get(emp.get("department_id"), "General")
        emp_position_list.append({
            "id": emp["id"],
            "name": f"{emp.get('first_name', '')} {emp.get('last_name', '')}",
            "position": pos_title,
            "department": dept_name,
            "status": emp.get("status", "Active"),
            "profile_pic": emp.get("profile_pic")
        })

    return jsonify({
        "stats": {
            "total_employees": total_employees,
            "total_departments": total_departments,
            "total_positions": total_positions,
            "present_today": present_today,
            "pending_leaves": pending_leaves,
            "monthly_payroll": monthly_payroll_total
        },
        "hiring_trend": {
            "labels": hiring_months,
            "data": hiring_counts
        },
        "monthly_payroll_trend": {
            "labels": payroll_months,
            "data": payroll_trend_values
        },
        "department_mix": {
            "labels": dept_labels,
            "data": dept_values
        },
        "attendance_trend": {
            "labels": att_days,
            "data": att_rates
        },
        "status_breakdown": {
            "labels": list(status_counts.keys()),
            "data": list(status_counts.values())
        },
        "employees_by_position": emp_position_list
    }), 200

# --- CRUD Route Helpers ---

def register_crud_routes(endpoint, table_name):
    @app.route(f"/api/{endpoint}", methods=["GET"], endpoint=f"get_{endpoint}")
    def get_all():
        return jsonify(db_select(table_name)), 200

    @app.route(f"/api/{endpoint}", methods=["POST"], endpoint=f"create_{endpoint}")
    def create():
        payload = request.json or {}
        return jsonify(db_insert(table_name, payload)), 201

    @app.route(f"/api/{endpoint}/<int:item_id>", methods=["PUT"], endpoint=f"update_{endpoint}")
    def update(item_id):
        payload = request.json or {}
        updated = db_update(table_name, item_id, payload)
        if updated:
            return jsonify(updated), 200
        return jsonify({"error": "Record not found"}), 404

    @app.route(f"/api/{endpoint}/<int:item_id>", methods=["DELETE"], endpoint=f"delete_{endpoint}")
    def delete(item_id):
        db_delete(table_name, item_id)
        return jsonify({"success": True, "id": item_id}), 200

# Register CRUD routes for all 6 entities
register_crud_routes("departments", "departments")
register_crud_routes("positions", "positions")
register_crud_routes("employees", "employees")
register_crud_routes("attendance", "attendance")
register_crud_routes("leaves", "leaves")
register_crud_routes("payroll", "payroll")

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
