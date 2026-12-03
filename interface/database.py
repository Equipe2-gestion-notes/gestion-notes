
import sqlite3
from pathlib import Path

# Emplacement de la base de données à la racine du projet
DB_PATH = Path(__file__).resolve().parent.parent / "gestion_notes.db"


def get_connection():
    """Ouvre une connexion à la base de données."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    """Crée les tables nécessaires à l'application."""
    with get_connection() as conn:

        # Comptes utilisateurs et rôles
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK (
                    role IN ('admin', 'scolarite', 'enseignant')
                ),
                active INTEGER NOT NULL DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Étudiants
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                matricule TEXT NOT NULL UNIQUE,
                last_name TEXT NOT NULL,
                first_name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                class_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Matières
        conn.execute("""
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                coefficient REAL NOT NULL DEFAULT 1
                    CHECK (coefficient > 0)
            )
        """)

        # Notes
        conn.execute("""
            CREATE TABLE IF NOT EXISTS grades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                subject_id INTEGER NOT NULL,
                grade REAL NOT NULL CHECK (grade BETWEEN 0 AND 20),
                assessment_type TEXT NOT NULL,
                academic_year TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id)
                    REFERENCES students(id) ON DELETE CASCADE,
                FOREIGN KEY (subject_id)
                    REFERENCES subjects(id) ON DELETE CASCADE
            )
        """)


def get_dashboard_stats():
    """Récupère les indicateurs réels du tableau de bord."""
    with get_connection() as conn:
        total_students = conn.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()[0]

        total_grades = conn.execute(
            "SELECT COUNT(*) FROM grades"
        ).fetchone()[0]

        average_grade = conn.execute(
            "SELECT AVG(grade) FROM grades"
        ).fetchone()[0]

        best_average = conn.execute("""
            SELECT AVG(grade) AS average
            FROM grades
            GROUP BY student_id
            ORDER BY average DESC
            LIMIT 1
        """).fetchone()

    return {
        "total_students": total_students,
        "total_grades": total_grades,
        "average_grade": round(average_grade, 2) if average_grade is not None else 0,
        "best_average": round(best_average[0], 2) if best_average else 0,
    }


# ============================================================
# MIGRATIONS DE LA BASE DE DONNEES
# ============================================================

def migrate_schema():
    """Applique le schéma complémentaire sans supprimer les données."""

    schema_path = Path(__file__).resolve().parent / "schema.sql"

    if not schema_path.exists():
        raise FileNotFoundError(
            f"Fichier SQL introuvable : {schema_path}"
        )

    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version INTEGER PRIMARY KEY,
                description TEXT NOT NULL,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        migration = conn.execute(
            "SELECT version FROM schema_migrations WHERE version = 1"
        ).fetchone()

        if migration is None:
            sql = schema_path.read_text(encoding="utf-8")
            conn.executescript(sql)

            conn.execute("""
                INSERT INTO schema_migrations (version, description)
                VALUES (1, 'Création des modules de gestion académique')
            """)
            
            
def get_academic_overview():
    """Récupère les principaux indicateurs de gestion académique."""

    with get_connection() as conn:
        stats = {
            "total_students": conn.execute(
                "SELECT COUNT(*) FROM students"
            ).fetchone()[0],

            "total_teachers": conn.execute(
                "SELECT COUNT(*) FROM teachers"
            ).fetchone()[0],

            "total_classes": conn.execute(
                "SELECT COUNT(*) FROM classes"
            ).fetchone()[0],

            "total_programs": conn.execute(
                "SELECT COUNT(*) FROM programs"
            ).fetchone()[0],

            "total_enrollments": conn.execute(
                "SELECT COUNT(*) FROM enrollments"
            ).fetchone()[0],

            "total_assessments": conn.execute(
                "SELECT COUNT(*) FROM assessments"
            ).fetchone()[0],

            "total_payments": conn.execute(
                "SELECT COUNT(*) FROM payments"
            ).fetchone()[0],

            "total_absences": conn.execute(
                "SELECT COUNT(*) FROM attendance_records WHERE status = 'absent'"
            ).fetchone()[0],
        }

    return stats

