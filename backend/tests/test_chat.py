from app.main import app


# ============================================================
# CHATBOT API REGISTRATION
# ============================================================

def test_chat_endpoint():

    paths = app.openapi()["paths"]

    assert "/chat" in paths
    assert "post" in paths["/chat"]


def test_chat_info_endpoint():

    paths = app.openapi()["paths"]

    assert "/chat/info" in paths
    assert "get" in paths["/chat/info"]


def test_chat_sessions_endpoint():

    paths = app.openapi()["paths"]

    assert "/chat/sessions" in paths
    assert "get" in paths["/chat/sessions"]


def test_chat_history_endpoint():

    paths = app.openapi()["paths"]

    assert "/chat/sessions/{session_id}" in paths
    assert "get" in paths["/chat/sessions/{session_id}"]


def test_chat_delete_endpoint():

    paths = app.openapi()["paths"]

    assert "delete" in paths["/chat/sessions/{session_id}"]


# ============================================================
# AUTHENTICATION TESTS
# ============================================================

def test_chat_requires_authentication():

    paths = app.openapi()["paths"]

    assert paths["/chat"]["post"].get("security")


def test_chat_sessions_require_authentication():

    paths = app.openapi()["paths"]

    assert paths["/chat/sessions"]["get"].get("security")


def test_chat_history_requires_authentication():

    paths = app.openapi()["paths"]

    assert paths["/chat/sessions/{session_id}"]["get"].get(
        "security"
    )


def test_chat_delete_requires_authentication():

    paths = app.openapi()["paths"]

    assert paths["/chat/sessions/{session_id}"]["delete"].get(
        "security"
    )


# ============================================================
# EXISTING WORKFLOW REGRESSION TEST
# ============================================================

def test_existing_workflow_preserved():

    paths = app.openapi()["paths"]

    assert "/workflow/multi-agent/chat" in paths

    assert "/workflow/multi-agent/session/{session_id}" in paths