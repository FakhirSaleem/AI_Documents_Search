from flask import Flask,request,jsonify,render_template
from werkzeug.utils import secure_filename
import os
from pathlib import Path
from backend.database import init_db

from main import initialize_rag, CANDIDATE_K, FINAL_K, THRESHOLD
from src.rag import Question_Answer
from src.embedding import model

import sqlite3
from flask import redirect, url_for
from werkzeug.security import generate_password_hash
from backend.database import get_db_connection

from flask import session
from werkzeug.security import check_password_hash

from functools import wraps


from dotenv import load_dotenv

load_dotenv()

app=Flask(__name__,template_folder="../templates")

# Secret key for managing user sessions
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]


# Login required decorator
def login_required(api=False):

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            # Check whether a user is logged in
            if "user_id" not in session:

                # Return JSON error for API requests
                if api:

                    return jsonify({
                        "error": "Please log in to access this resource."
                    }), 401

                # Redirect normal page requests to login
                return redirect(url_for("login"))

            # User is logged in, so execute the original route
            return function(*args, **kwargs)

        return wrapper

    return decorator




# Upload size limit: 10 MB
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


base_folder=Path(__file__).resolve().parent.parent

# Main folder for all users' documents
USER_DOCUMENTS_ROOT = base_folder / "data" / "users"

USER_DOCUMENTS_ROOT.mkdir(parents=True, exist_ok=True)


# Get the document folder of the currently logged-in user
def get_user_documents_folder():

    user_id = session["user_id"]

    user_folder = (
        USER_DOCUMENTS_ROOT
        / str(user_id)
        / "documents"
    )

    user_folder.mkdir(parents=True, exist_ok=True)

    return user_folder




init_db()
# embeddings,chunk_texts,chunk_info,chunk_ids=initialize_rag()




@app.route("/")
@login_required()
def home():
    return render_template("index.html")






@app.route("/ask", methods=["POST"])
@login_required(api=True)
def ask():

    data = request.get_json(silent=True) or {}

    query = data.get("query", "")

    if not isinstance(query, str) or not query.strip():

        return jsonify({
            "error": "Please enter a question."
        }), 400

    query = query.strip()

    # Get the currently logged-in user's ID
    user_id = session["user_id"]

    try:

        # Load this user's documents and vector store
        (
            embeddings,
            chunk_texts,
            chunk_info,
            chunk_ids
        ) = initialize_rag(user_id)

        # Check whether the user has any document chunks
        if len(chunk_texts) == 0:

            return jsonify({
                "answer": "No relevant information found. Please upload documents first.",
                "sources": []
            })

        # For now, conversation history is temporary
        history = []

        # Generate answer using this user's vector store
        answer, sources = Question_Answer(
            model,
            embeddings,
            chunk_texts,
            chunk_info,
            chunk_ids,
            query,
            top_k=CANDIDATE_K,
            final_k=FINAL_K,
            threshold=THRESHOLD,
            history=history
        )

        # Prepare sources for JSON response
        formatted_sources = []

        for source in sources:

            formatted_sources.append([
                int(source[0]),
                str(source[1]),
                str(source[2]),
                float(source[3]),
                float(source[4]),
                str(source[5])
            ])

        return jsonify({
            "answer": answer,
            "sources": formatted_sources
        })

    except Exception:

        app.logger.exception("Question answering failed")

        return jsonify({
            "error": "Something went wrong while searching documents."
        }), 500



@app.route("/documents", methods=["GET"])
@login_required(api=True)
def documents():

    user_id = session["user_id"]

    connection = get_db_connection()

    try:

        files = connection.execute(
            """
            SELECT filename
            FROM documents
            WHERE user_id = ?
            ORDER BY created_at DESC
            """,
            (user_id,)
        ).fetchall()

        filenames = [
            row["filename"] for row in files
        ]

        return jsonify({
            "documents": filenames
        })

    finally:

        connection.close()






@app.route("/upload", methods=["POST"])
@login_required(api=True)
def upload():
    files = request.files.getlist("documents")

    if not files or all(file.filename == "" for file in files):
        return jsonify({"error": "Please select at least one file."}), 400

    user_id = session["user_id"]
    user_folder = get_user_documents_folder()

    connection = get_db_connection()
    saved_files = []

    try:
        uploaded_files = []
        selected_filenames = set()

        for file in files:
            if file.filename == "":
                continue

            filename = secure_filename(file.filename)

            if not filename:
                return jsonify({"error": "Invalid filename."}), 400

            if not filename.lower().endswith(".txt"):
                return jsonify({
                    "error": "Only TXT files are allowed."
                }), 400

            if filename in selected_filenames:
                return jsonify({
                    "error": f"{filename} is selected more than once."
                }), 400

            selected_filenames.add(filename)

            existing_document = connection.execute(
                """
                SELECT id FROM documents
                WHERE user_id = ? AND filename = ?
                """,
                (user_id, filename)
            ).fetchone()

            if existing_document:
                return jsonify({
                    "error": f"{filename} already exists."
                }), 400

            filepath = user_folder / filename

            if filepath.exists():
                return jsonify({
                    "error": f"{filename} already exists."
                }), 400

            uploaded_files.append((file, filename, filepath))

        for file, filename, filepath in uploaded_files:
            file.save(filepath)
            saved_files.append(filepath)

            connection.execute(
                """
                INSERT INTO documents (user_id, filename, filepath)
                VALUES (?, ?, ?)
                """,
                (user_id, filename, str(filepath))
            )

        connection.commit()

        return jsonify({
            "message": "Documents uploaded successfully.",
            "files": [filename for _, filename, _ in uploaded_files]
        })

    except Exception:
        connection.rollback()

        for filepath in saved_files:
            if filepath.exists():
                filepath.unlink()

        app.logger.exception("Document upload failed")

        return jsonify({
            "error": "Something went wrong while uploading documents."
        }), 500

    finally:
        connection.close()








@app.route("/documents", methods=["DELETE"])
@login_required(api=True)
def delete_document():

    data = request.get_json(silent=True) or {}

    filename = data.get("filename")

    if not isinstance(filename, str) or not filename.strip():
        return jsonify({
            "error": "Filename is required."
        }), 400

    filename = filename.strip()

    # Validate filename
    if secure_filename(filename) != filename:
        return jsonify({
            "error": "Invalid filename."
        }), 400

    user_id = session["user_id"]

    user_folder = get_user_documents_folder().resolve()

    connection = get_db_connection()

    try:

        # Find the document belonging to this user
        document = connection.execute(
            """
            SELECT filepath
            FROM documents
            WHERE user_id = ? AND filename = ?
            """,
            (user_id, filename)
        ).fetchone()

        if document is None:
            return jsonify({
                "error": "Document not found."
            }), 404

        filepath = Path(document["filepath"]).resolve()

        # Ensure the file belongs to this user's folder
        if filepath.parent != user_folder:
            return jsonify({
                "error": "Invalid document path."
            }), 400

        # Delete the actual file
        if filepath.is_file():
            filepath.unlink()

        # Remove its database record
        connection.execute(
            """
            DELETE FROM documents
            WHERE user_id = ? AND filename = ?
            """,
            (user_id, filename)
        )

        connection.commit()

    except Exception as error:

        connection.rollback()

        return jsonify({
            "error": f"Could not delete document: {str(error)}"
        }), 500

    finally:

        connection.close()

    return jsonify({
        "message": f"{filename} deleted successfully."
    })





@app.route("/register", methods=["GET", "POST"])
def register():

    # Display registration page
    if request.method == "GET":
        return render_template("register.html")


    # Get form data
    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")


    # Check empty fields
    if not username or not email or not password or not confirm_password:

        return render_template(
            "register.html",
            error="All fields are required."
        )


    # Check password length
    if len(password) < 8:

        return render_template(
            "register.html",
            error="Password must contain at least 8 characters."
        )


    # Check password confirmation
    if password != confirm_password:

        return render_template(
            "register.html",
            error="Passwords do not match."
        )


    # Hash password before saving
    password_hash = generate_password_hash(password)


    connection = get_db_connection()

    try:

        # Insert new user into database
        connection.execute(

            """
            INSERT INTO users (username, email, password_hash)
            VALUES (?, ?, ?)
            """,

            (username, email, password_hash)

        )

        connection.commit()

        return redirect(url_for("login", success=1))


    except sqlite3.IntegrityError:

        return render_template(
            "register.html",
            error="Username or email already exists."
        )


    finally:

        connection.close()






@app.route("/login", methods=["GET", "POST"])
def login():

    # Display login page
    if request.method == "GET":
        return render_template("login.html")


    # Get form data
    username_or_email = request.form.get(
        "username_or_email", ""
    ).strip()

    password = request.form.get("password", "")


    # Check empty fields
    if not username_or_email or not password:

        return render_template(
            "login.html",
            error="All fields are required."
        )


    connection = get_db_connection()

    try:

        # Find user by username or email
        user = connection.execute(

            """
            SELECT id, username, email, password_hash
            FROM users
            WHERE username = ? OR email = ?
            """,

            (username_or_email, username_or_email.lower())

        ).fetchone()


        # Check whether user exists and password is correct
        if user is None or not check_password_hash(
            user["password_hash"], password
        ):

            return render_template(
                "login.html",
                error="Invalid username/email or password."
            )


        # Store user information in session
        session.clear()

        session["user_id"] = user["id"]
        session["username"] = user["username"]


        # Redirect to homepage
        return redirect(url_for("home"))


    finally:

        connection.close()




@app.route("/logout", methods=["POST"])
def logout():

    # Clear the current user's session
    session.clear()

    # Return to login page
    return redirect(url_for("login"))




if __name__=="__main__":
    app.run(debug=False, use_reloader=False, host="0.0.0.0", port=5000)

    # with app.test_client() as client:
    #     response= client.post(
    #         "/ask",
    #         json={"query":"What is Python"}

    #     )
    # print(response.json)    