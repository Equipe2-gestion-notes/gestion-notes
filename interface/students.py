
import streamlit as st

from database import get_connection


def show_students():
    st.title("👨‍🎓 Gestion des étudiants")
    st.caption("Enregistrement, consultation et gestion des dossiers étudiants.")

    tab_list, tab_add, tab_edit, tab_delete = st.tabs([
        "Liste des étudiants",
        "Ajouter",
        "Modifier",
        "Supprimer"
    ])

    # Liste et recherche
    with tab_list:
        search = st.text_input("Rechercher par nom ou matricule")

        with get_connection() as conn:
            students = conn.execute("""
                SELECT * FROM students
                WHERE matricule LIKE ?
                   OR last_name LIKE ?
                   OR first_name LIKE ?
                ORDER BY last_name, first_name
            """, (f"%{search}%", f"%{search}%", f"%{search}%")).fetchall()

        st.metric("Nombre d'étudiants affichés", len(students))

        if students:
            st.dataframe(
                [dict(student) for student in students],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Aucun étudiant trouvé.")

    # Ajout
    with tab_add:
        with st.form("add_student", clear_on_submit=True):
            matricule = st.text_input("Matricule *")
            last_name = st.text_input("Nom *")
            first_name = st.text_input("Prénom *")
            email = st.text_input("Adresse e-mail")
            phone = st.text_input("Téléphone")
            class_name = st.text_input("Classe / Niveau")

            submitted = st.form_submit_button(
                "Enregistrer l'étudiant",
                type="primary"
            )

            if submitted:
                if not matricule.strip() or not last_name.strip() or not first_name.strip():
                    st.error("Le matricule, le nom et le prénom sont obligatoires.")
                else:
                    try:
                        with get_connection() as conn:
                            conn.execute("""
                                INSERT INTO students
                                (matricule, last_name, first_name, email, phone, class_name)
                                VALUES (?, ?, ?, ?, ?, ?)
                            """, (
                                matricule.strip(),
                                last_name.strip(),
                                first_name.strip(),
                                email.strip(),
                                phone.strip(),
                                class_name.strip()
                            ))
                        st.success("Étudiant enregistré avec succès.")
                        st.rerun()
                    except Exception as error:
                        st.error(f"Impossible d'enregistrer : {error}")

    # Modification
    with tab_edit:
        with get_connection() as conn:
            students = conn.execute("""
                SELECT id, matricule, last_name, first_name
                FROM students ORDER BY last_name
            """).fetchall()

        if students:
            choices = {
                f"{s['matricule']} - {s['last_name']} {s['first_name']}": s["id"]
                for s in students
            }
            selected = st.selectbox("Choisir un étudiant", list(choices.keys()))
            student_id = choices[selected]

            with get_connection() as conn:
                student = conn.execute(
                    "SELECT * FROM students WHERE id = ?",
                    (student_id,)
                ).fetchone()

            with st.form("edit_student"):
                matricule = st.text_input("Matricule", value=student["matricule"])
                last_name = st.text_input("Nom", value=student["last_name"])
                first_name = st.text_input("Prénom", value=student["first_name"])
                email = st.text_input("E-mail", value=student["email"] or "")
                phone = st.text_input("Téléphone", value=student["phone"] or "")
                class_name = st.text_input("Classe / Niveau", value=student["class_name"] or "")

                submitted = st.form_submit_button("Enregistrer les modifications")

                if submitted:
                    if not matricule.strip() or not last_name.strip() or not first_name.strip():
                        st.error("Les champs obligatoires doivent être remplis.")
                    else:
                        try:
                            with get_connection() as conn:
                                conn.execute("""
                                    UPDATE students
                                    SET matricule=?, last_name=?, first_name=?,
                                        email=?, phone=?, class_name=?
                                    WHERE id=?
                                """, (
                                    matricule.strip(), last_name.strip(),
                                    first_name.strip(), email.strip(),
                                    phone.strip(), class_name.strip(), student_id
                                ))
                            st.success("Dossier étudiant mis à jour.")
                            st.rerun()
                        except Exception as error:
                            st.error(f"Modification impossible : {error}")
        else:
            st.info("Aucun étudiant à modifier.")

    # Suppression
    with tab_delete:
        with get_connection() as conn:
            students = conn.execute("""
                SELECT id, matricule, last_name, first_name
                FROM students ORDER BY last_name
            """).fetchall()

        if students:
            choices = {
                f"{s['matricule']} - {s['last_name']} {s['first_name']}": s["id"]
                for s in students
            }
            selected = st.selectbox(
                "Étudiant à supprimer",
                list(choices.keys()),
                key="delete_student"
            )

            st.warning("La suppression est définitive. Les notes associées seront également supprimées.")
            confirm = st.checkbox("Je confirme vouloir supprimer ce dossier.")

            if st.button("Supprimer définitivement", type="primary", disabled=not confirm):
                with get_connection() as conn:
                    conn.execute(
                        "DELETE FROM students WHERE id = ?",
                        (choices[selected],)
                    )
                st.success("Dossier étudiant supprimé.")
                st.rerun()
        else:
            st.info("Aucun étudiant à supprimer.")
