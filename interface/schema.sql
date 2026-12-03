
-- ============================================================
-- GESTION-NOTES 1.1.0
-- Schéma évolutif de gestion académique
-- SQLite 3
-- ============================================================

PRAGMA foreign_keys = ON;

-- ------------------------------------------------------------
-- 1. ETABLISSEMENT ET ORGANISATION
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS institutions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    acronym TEXT,
    address TEXT,
    email TEXT,
    phone TEXT,
    logo_path TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS campuses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    institution_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    address TEXT,
    active INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (institution_id) REFERENCES institutions(id)
);

CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT
);

-- ------------------------------------------------------------
-- 2. ORGANISATION ACADEMIQUE
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS academic_years (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    status TEXT NOT NULL DEFAULT 'planned'
        CHECK (status IN ('planned', 'active', 'closed')),
    CHECK (end_date > start_date)
);

CREATE TABLE IF NOT EXISTS semesters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    academic_year_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    start_date DATE,
    end_date DATE,
    FOREIGN KEY (academic_year_id) REFERENCES academic_years(id),
    UNIQUE (academic_year_id, name)
);

CREATE TABLE IF NOT EXISTS programs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    department_id INTEGER,
    name TEXT NOT NULL,
    code TEXT NOT NULL UNIQUE,
    description TEXT,
    duration_years INTEGER DEFAULT 3,
    active INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (department_id) REFERENCES departments(id)
);

CREATE TABLE IF NOT EXISTS levels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    program_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    code TEXT NOT NULL,
    position INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (program_id) REFERENCES programs(id),
    UNIQUE (program_id, code)
);

CREATE TABLE IF NOT EXISTS classes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    level_id INTEGER NOT NULL,
    campus_id INTEGER,
    name TEXT NOT NULL,
    code TEXT NOT NULL UNIQUE,
    capacity INTEGER,
    active INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (level_id) REFERENCES levels(id),
    FOREIGN KEY (campus_id) REFERENCES campuses(id)
);

-- ------------------------------------------------------------
-- 3. ADMISSIONS
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS admissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    application_number TEXT NOT NULL UNIQUE,
    last_name TEXT NOT NULL,
    first_name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    date_of_birth DATE,
    requested_program_id INTEGER,
    application_date DATE DEFAULT CURRENT_DATE,
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN (
            'pending', 'accepted', 'rejected', 'waitlisted'
        )),
    decision_date DATE,
    notes TEXT,
    FOREIGN KEY (requested_program_id) REFERENCES programs(id)
);

-- ------------------------------------------------------------
-- 4. INSCRIPTIONS ET REINSCRIPTIONS
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS enrollments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    academic_year_id INTEGER NOT NULL,
    program_id INTEGER NOT NULL,
    level_id INTEGER NOT NULL,
    class_id INTEGER,
    enrollment_date DATE DEFAULT CURRENT_DATE,
    status TEXT NOT NULL DEFAULT 'active'
        CHECK (status IN (
            'active', 'completed', 'suspended', 'cancelled'
        )),
    UNIQUE (student_id, academic_year_id),
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (academic_year_id) REFERENCES academic_years(id),
    FOREIGN KEY (program_id) REFERENCES programs(id),
    FOREIGN KEY (level_id) REFERENCES levels(id),
    FOREIGN KEY (class_id) REFERENCES classes(id)
);

-- ------------------------------------------------------------
-- 5. UNITES D'ENSEIGNEMENT ET MATIERES
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS course_units (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    semester_id INTEGER,
    credits REAL NOT NULL DEFAULT 0,
    coefficient REAL NOT NULL DEFAULT 1 CHECK (coefficient > 0),
    FOREIGN KEY (semester_id) REFERENCES semesters(id)
);

CREATE TABLE IF NOT EXISTS course_unit_subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_unit_id INTEGER NOT NULL,
    subject_id INTEGER NOT NULL,
    UNIQUE (course_unit_id, subject_id),
    FOREIGN KEY (course_unit_id) REFERENCES course_units(id),
    FOREIGN KEY (subject_id) REFERENCES subjects(id)
);

-- ------------------------------------------------------------
-- 6. ENSEIGNANTS ET AFFECTATIONS
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS teachers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE,
    employee_number TEXT UNIQUE,
    last_name TEXT NOT NULL,
    first_name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    specialty TEXT,
    active INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS teaching_assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    teacher_id INTEGER NOT NULL,
    subject_id INTEGER NOT NULL,
    class_id INTEGER NOT NULL,
    academic_year_id INTEGER NOT NULL,
    FOREIGN KEY (teacher_id) REFERENCES teachers(id),
    FOREIGN KEY (subject_id) REFERENCES subjects(id),
    FOREIGN KEY (class_id) REFERENCES classes(id),
    FOREIGN KEY (academic_year_id) REFERENCES academic_years(id),
    UNIQUE (teacher_id, subject_id, class_id, academic_year_id)
);

-- ------------------------------------------------------------
-- 7. EVALUATIONS ET NOTES
-- Les anciennes notes restent dans la table grades.
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS assessments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL,
    academic_year_id INTEGER NOT NULL,
    semester_id INTEGER,
    class_id INTEGER,
    title TEXT NOT NULL,
    assessment_type TEXT NOT NULL
        CHECK (assessment_type IN (
            'CC', 'TP', 'EXAM', 'RATTRAPAGE', 'PROJECT', 'OTHER'
        )),
    maximum_grade REAL NOT NULL DEFAULT 20
        CHECK (maximum_grade > 0),
    weight REAL NOT NULL DEFAULT 1 CHECK (weight > 0),
    assessment_date DATE,
    anonymous INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'draft'
        CHECK (status IN ('draft', 'published', 'closed')),
    FOREIGN KEY (subject_id) REFERENCES subjects(id),
    FOREIGN KEY (academic_year_id) REFERENCES academic_years(id),
    FOREIGN KEY (semester_id) REFERENCES semesters(id),
    FOREIGN KEY (class_id) REFERENCES classes(id)
);

CREATE TABLE IF NOT EXISTS assessment_grades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    assessment_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    grade REAL NOT NULL CHECK (grade >= 0),
    entered_by INTEGER,
    entered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    UNIQUE (assessment_id, student_id),
    FOREIGN KEY (assessment_id) REFERENCES assessments(id),
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (entered_by) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS academic_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    academic_year_id INTEGER NOT NULL,
    semester_id INTEGER,
    average REAL,
    rank INTEGER,
    decision TEXT
        CHECK (decision IN (
            'admitted', 'conditional', 'failed', 'pending'
        )),
    remarks TEXT,
    calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (academic_year_id) REFERENCES academic_years(id),
    FOREIGN KEY (semester_id) REFERENCES semesters(id)
);

-- ------------------------------------------------------------
-- 8. PRESENCES ET ABSENCES
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS attendance_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    class_id INTEGER NOT NULL,
    subject_id INTEGER NOT NULL,
    teacher_id INTEGER,
    session_date DATE NOT NULL,
    start_time TEXT,
    end_time TEXT,
    description TEXT,
    FOREIGN KEY (class_id) REFERENCES classes(id),
    FOREIGN KEY (subject_id) REFERENCES subjects(id),
    FOREIGN KEY (teacher_id) REFERENCES teachers(id)
);

CREATE TABLE IF NOT EXISTS attendance_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    status TEXT NOT NULL
        CHECK (status IN ('present', 'absent', 'late', 'justified')),
    justification TEXT,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (session_id, student_id),
    FOREIGN KEY (session_id) REFERENCES attendance_sessions(id),
    FOREIGN KEY (student_id) REFERENCES students(id)
);

-- ------------------------------------------------------------
-- 9. FRAIS DE SCOLARITE ET FACTURATION
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS fee_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_number TEXT NOT NULL UNIQUE,
    student_id INTEGER NOT NULL,
    academic_year_id INTEGER NOT NULL,
    fee_type_id INTEGER NOT NULL,
    amount REAL NOT NULL CHECK (amount >= 0),
    due_date DATE,
    status TEXT NOT NULL DEFAULT 'unpaid'
        CHECK (status IN ('unpaid', 'partial', 'paid', 'cancelled')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (academic_year_id) REFERENCES academic_years(id),
    FOREIGN KEY (fee_type_id) REFERENCES fee_types(id)
);

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER NOT NULL,
    receipt_number TEXT NOT NULL UNIQUE,
    amount REAL NOT NULL CHECK (amount > 0),
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    payment_method TEXT NOT NULL
        CHECK (payment_method IN (
            'cash', 'bank_transfer', 'mobile_money', 'card', 'other'
        )),
    reference TEXT,
    received_by INTEGER,
    FOREIGN KEY (invoice_id) REFERENCES invoices(id),
    FOREIGN KEY (received_by) REFERENCES users(id)
);

-- ------------------------------------------------------------
-- 10. DOCUMENTS ET PIECES JUSTIFICATIVES
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    document_type TEXT NOT NULL,
    title TEXT NOT NULL,
    file_path TEXT NOT NULL,
    uploaded_by INTEGER,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (uploaded_by) REFERENCES users(id)
);

-- ------------------------------------------------------------
-- 11. UTILISATEURS ET AUTORISATIONS
-- La table users existante est conservée.
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS permissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE IF NOT EXISTS role_permissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role TEXT NOT NULL,
    permission_id INTEGER NOT NULL,
    UNIQUE (role, permission_id),
    FOREIGN KEY (permission_id) REFERENCES permissions(id)
);

-- ------------------------------------------------------------
-- 12. NOTIFICATIONS
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    notification_type TEXT DEFAULT 'info',
    is_read INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- ------------------------------------------------------------
-- 13. JOURNAL D'ACTIVITE ET SECURITE
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action TEXT NOT NULL,
    entity_type TEXT,
    entity_id INTEGER,
    details TEXT,
    ip_address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- ------------------------------------------------------------
-- 14. PARAMETRES DE L'APPLICATION
-- ------------------------------------------------------------

CREATE TABLE IF NOT EXISTS app_settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    setting_key TEXT NOT NULL UNIQUE,
    setting_value TEXT,
    description TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS academic_rules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    academic_year_id INTEGER,
    program_id INTEGER,
    passing_threshold REAL NOT NULL DEFAULT 12,
    cc_weight REAL NOT NULL DEFAULT 50,
    exam_weight REAL NOT NULL DEFAULT 50,
    allow_conditional_pass INTEGER NOT NULL DEFAULT 1,
    keep_best_retake_grade INTEGER NOT NULL DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (academic_year_id) REFERENCES academic_years(id),
    FOREIGN KEY (program_id) REFERENCES programs(id),
    CHECK (passing_threshold BETWEEN 0 AND 20),
    CHECK (cc_weight >= 0 AND exam_weight >= 0),
    CHECK (cc_weight + exam_weight = 100)
);

-- ------------------------------------------------------------
-- 15. INDEX POUR AMELIORER LES PERFORMANCES
-- ------------------------------------------------------------

CREATE INDEX IF NOT EXISTS idx_enrollments_student
    ON enrollments(student_id);

CREATE INDEX IF NOT EXISTS idx_enrollments_year
    ON enrollments(academic_year_id);

CREATE INDEX IF NOT EXISTS idx_assessments_subject
    ON assessments(subject_id);

CREATE INDEX IF NOT EXISTS idx_assessment_grades_student
    ON assessment_grades(student_id);

CREATE INDEX IF NOT EXISTS idx_attendance_student
    ON attendance_records(student_id);

CREATE INDEX IF NOT EXISTS idx_invoices_student
    ON invoices(student_id);

CREATE INDEX IF NOT EXISTS idx_payments_invoice
    ON payments(invoice_id);

CREATE INDEX IF NOT EXISTS idx_audit_logs_date
    ON audit_logs(created_at);

CREATE INDEX IF NOT EXISTS idx_notifications_user
    ON notifications(user_id);
