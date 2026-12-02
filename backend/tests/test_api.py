def _register_student(client, email, password="Password123!", name="Test Student"):
    return client.post(
        "/api/register/student",
        json={
            "email": email,
            "password": password,
            "name": name,
            "department": "CSE",
            "cgpa": 8.5,
            "graduation_year": 2026,
        },
    )


def test_health_returns_ok(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_student_registration_succeeds(client):
    res = _register_student(client, "student_reg@example.com")
    assert res.status_code == 201
    assert res.get_json() == {"message": "Student registered successfully"}


def test_student_registration_missing_field_rejected(client):
    res = client.post(
        "/api/register/student",
        json={
            "email": "missing_field@example.com",
            "password": "Password123!",
            "name": "Incomplete Student",
            "department": "CSE",
            "graduation_year": 2026,
        },
    )
    assert res.status_code == 400
    assert res.get_json() == {"error": "cgpa is required"}


def test_duplicate_student_registration_rejected(client):
    first = _register_student(client, "duplicate@example.com")
    assert first.status_code == 201

    second = _register_student(client, "duplicate@example.com")
    assert second.status_code == 409
    assert second.get_json() == {"error": "Email already exists"}


def test_login_succeeds_with_correct_credentials(client):
    reg = _register_student(client, "login_ok@example.com", password="SecretPass1!")
    assert reg.status_code == 201

    res = client.post(
        "/api/login",
        json={"email": "login_ok@example.com", "password": "SecretPass1!"},
    )
    assert res.status_code == 200
    assert res.get_json() == {"message": "Login successful", "role": "student"}


def test_login_fails_with_wrong_password(client):
    reg = _register_student(client, "wrong_pw@example.com", password="CorrectPass1!")
    assert reg.status_code == 201

    res = client.post(
        "/api/login",
        json={"email": "wrong_pw@example.com", "password": "WrongPassword"},
    )
    assert res.status_code == 401
    assert res.get_json() == {"error": "Invalid password"}


def test_login_fails_with_unknown_email(client):
    res = client.post(
        "/api/login",
        json={"email": "nobody@example.com", "password": "AnyPassword"},
    )
    assert res.status_code == 401
    assert res.get_json() == {"error": "Invalid email"}


def test_default_admin_can_login(client):
    res = client.post(
        "/api/login",
        json={"email": "admin@placement.com", "password": "admin123"},
    )
    assert res.status_code == 200
    assert res.get_json() == {"message": "Login successful", "role": "admin"}


def test_protected_endpoint_without_login_returns_401(client):
    student_res = client.get("/api/student/dashboard")
    assert student_res.status_code == 401
    assert student_res.get_json() == {"error": "Please login first"}

    admin_res = client.get("/api/admin/dashboard")
    assert admin_res.status_code == 401
    assert admin_res.get_json() == {"error": "Please login first"}


def test_student_cannot_access_admin_endpoint(client):
    reg = _register_student(client, "nonadmin@example.com", password="StudentPass1!")
    assert reg.status_code == 201

    login = client.post(
        "/api/login",
        json={"email": "nonadmin@example.com", "password": "StudentPass1!"},
    )
    assert login.status_code == 200

    res = client.get("/api/admin/dashboard")
    assert res.status_code == 403
    assert res.get_json() == {"error": "Unauthorized"}


def test_app_initialization_uses_isolated_temp_database(app):
    assert app.config["CACHE_TYPE"] == "NullCache"
    assert "db.sqlite3" not in app.config["DATABASE_PATH"]
    assert app.config["DATABASE_PATH"].endswith("test.sqlite3")

    from models.user import User

    with app.app_context():
        admin = User.query.filter_by(role="admin").first()
        assert admin is not None
        assert admin.email == "admin@placement.com"


def test_logout_clears_session(client):
    reg = _register_student(client, "logout_user@example.com", password="LogoutPass1!")
    assert reg.status_code == 201

    login = client.post(
        "/api/login",
        json={"email": "logout_user@example.com", "password": "LogoutPass1!"},
    )
    assert login.status_code == 200

    dash_before = client.get("/api/student/dashboard")
    assert dash_before.status_code == 200

    logout = client.post("/api/logout")
    assert logout.status_code == 200
    assert logout.get_json() == {"message": "Logged out"}

    dash_after = client.get("/api/student/dashboard")
    assert dash_after.status_code == 401


def test_company_registration_and_admin_approval(app, client):
    reg = client.post(
        "/api/register/company",
        json={
            "email": "hr@acme.example.com",
            "password": "CompanyPass1!",
            "company_name": "Acme Corp",
            "hr_contact": "Jane Doe",
            "website": "https://acme.example.com",
        },
    )
    assert reg.status_code == 201
    assert reg.get_json() == {"message": "Company registered (pending approval)"}

    from models.company import Company
    from models.user import User

    with app.app_context():
        company_user = User.query.filter_by(email="hr@acme.example.com").first()
        assert company_user is not None
        company = Company.query.filter_by(user_id=company_user.id).first()
        assert company is not None
        assert company.approval_status == "pending"
        company_id = company.id

    admin_login = client.post(
        "/api/login",
        json={"email": "admin@placement.com", "password": "admin123"},
    )
    assert admin_login.status_code == 200

    approve = client.post(f"/api/admin/approve-company/{company_id}")
    assert approve.status_code == 200
    assert approve.get_json() == {"message": "Company approved"}

    with app.app_context():
        updated = Company.query.filter_by(id=company_id).first()
        assert updated.approval_status == "approved"
