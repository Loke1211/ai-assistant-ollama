from flask import (
    Flask,
    jsonify,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    Response,
    stream_with_context
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from chatbot.nlp_engine import ChatbotEngine

from database.database import (
    init_db,
    create_user,
    get_user_by_username,
    get_user_by_email,
    create_conversation,
    save_message,
    get_conversations,
    get_messages
)

import json


app = Flask(__name__)

app.config["SECRET_KEY"] = "change-this-secret-key-in-production"
app.config["DATABASE"] = "chatbot.db"

init_db(app.config["DATABASE"])

bot = ChatbotEngine()


@app.route("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("chat"))

    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        if not username or not email or not password:
            flash(
                "All fields are required.",
                "error"
            )

            return render_template(
                "register.html"
            )

        if len(password) < 6:
            flash(
                "Password must be at least 6 characters.",
                "error"
            )

            return render_template(
                "register.html"
            )

        if get_user_by_username(
            username,
            app.config["DATABASE"]
        ):
            flash(
                "Username already exists.",
                "error"
            )

            return render_template(
                "register.html"
            )

        if get_user_by_email(
            email,
            app.config["DATABASE"]
        ):
            flash(
                "Email already exists.",
                "error"
            )

            return render_template(
                "register.html"
            )

        user_id = create_user(
            username,
            email,
            generate_password_hash(password),
            app.config["DATABASE"]
        )

        session.update(
            user_id=user_id,
            username=username
        )

        return redirect(
            url_for("chat")
        )

    return render_template(
        "register.html"
    )


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        user = get_user_by_username(
            username,
            app.config["DATABASE"]
        )

        if not user or not check_password_hash(
            user["password_hash"],
            password
        ):
            flash(
                "Invalid username or password.",
                "error"
            )

            return render_template(
                "login.html"
            )

        session.update(
            user_id=user["id"],
            username=user["username"]
        )

        return redirect(
            url_for("chat")
        )

    return render_template(
        "login.html"
    )


@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("index")
    )


@app.route("/chat")
def chat():

    if not session.get("user_id"):
        return redirect(
            url_for("login")
        )

    conversations = get_conversations(
        session["user_id"],
        app.config["DATABASE"]
    )

    conversation_id = request.args.get(
        "conversation_id",
        type=int
    )

    messages = (
        get_messages(
            conversation_id,
            app.config["DATABASE"]
        )
        if conversation_id
        else []
    )

    return render_template(
        "chat.html",
        conversations=conversations,
        messages=messages,
        active_conversation=conversation_id,
        username=session.get("username")
    )


@app.post("/api/chat")
def api_chat():

    if not session.get("user_id"):
        return jsonify(
            error="Authentication required."
        ), 401

    data = request.get_json(
        silent=True
    ) or {}

    message = (
        data.get("message") or ""
    ).strip()

    conversation_id = data.get(
        "conversation_id"
    )

    if not message:
        return jsonify(
            error="Message is required."
        ), 400

    if not conversation_id:

        conversation_id = create_conversation(
            session["user_id"],
            message[:60],
            app.config["DATABASE"]
        )

    history = get_messages(
        conversation_id,
        app.config["DATABASE"]
    )

    # Save user message immediately.
    save_message(
        conversation_id,
        "user",
        message,
        app.config["DATABASE"]
    )

    @stream_with_context
    def generate():

        full_response = ""

        try:

            # Send conversation ID first.
            yield json.dumps({
                "type": "conversation",
                "conversation_id": conversation_id
            }) + "\n"

            for item in bot.stream_respond(
                message,
                history=history
            ):

                if item["type"] == "chunk":

                    content = item["content"]

                    full_response += content

                    yield json.dumps({
                        "type": "chunk",
                        "content": content
                    }) + "\n"

            # Save complete AI response.
            save_message(
                conversation_id,
                "assistant",
                full_response,
                app.config["DATABASE"]
            )

            yield json.dumps({
                "type": "done"
            }) + "\n"

        except Exception as exc:

            print(
                f"Streaming error: "
                f"{type(exc).__name__}: {exc}"
            )

            yield json.dumps({
                "type": "error",
                "error": "Unable to generate a response."
            }) + "\n"

    return Response(
        generate(),
        mimetype="application/x-ndjson"
    )


@app.get("/api/conversations")
def api_conversations():

    if not session.get("user_id"):
        return jsonify(
            error="Authentication required."
        ), 401

    return jsonify(
        get_conversations(
            session["user_id"],
            app.config["DATABASE"]
        )
    )


@app.get("/api/conversations/int:<conversation_id>")
def api_conversation_messages(
    conversation_id
):

    if not session.get("user_id"):
        return jsonify(
            error="Authentication required."
        ), 401

    return jsonify(
        get_messages(
            conversation_id,
            app.config["DATABASE"]
        )
    )


@app.get("/api/health")
def health():

    return jsonify(
        status="healthy",
        service="chatbot-assistant"
    )


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
