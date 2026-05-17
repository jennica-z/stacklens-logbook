#!/usr/bin/env python

import os
import sys
import logging

from flask import Flask
from flask_mail import Mail
from flask_wtf.csrf import CSRFProtect

from stacklens import __version__, fatal_error
from stacklens.models import db

app = Flask(__name__)

app.config.update(
    DEBUG=False,
    TESTING=False,
    LOG_LEVEL="INFO",
    REPOSITORY="/path/to/the/repository/root",
    SECRET_KEY="dev_secret_key_change_me_please_12345",
    SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    SITE_NAME="Stacklens",
    ROBOTS_TXT="disallow",
    READ_ACCESS="ANONYMOUS",
    WRITE_ACCESS="REGISTERED",
    ATTACHMENT_ACCESS="REGISTERED",
    AUTO_APPROVAL=True,
    EMAIL_NEEDS_CONFIRMATION=True,
    RETAIN_PAGE_NAME_CASE=False,
    TREAT_UNDERSCORE_AS_SPACE_FOR_TITLES=False,
    GIT_WEB_SERVER=False,
    GIT_REMOTE_PUSH_ENABLED=False,
    GIT_REMOTE_PULL_ENABLED=False,
    HOME_PAGE="home",
    REGISTRATION_OPEN=True,
    NOTIFY_ADMINS_ON_REGISTER=False,
    SITE_LOGO="",
    AUTH_METHOD="SIMPLE",
    SIDEBAR_SHORTCUTS="",
    SIDEBAR_MENUTREE_FOCUS=False,
    SIDEBAR_MENUTREE_IGNORE_CASE=True,
    SIDEBAR_MENUTREE_MAXDEPTH=0,
    SIDEBAR_MENUTREE_MODE="folders_only",
    SITE_DESCRIPTION="",
    SITE_ICON="",
    SITE_LANG="en",
    HIDE_LOGO=False,
    HTML_EXTRA_BODY="",
    HTML_EXTRA_HEAD="",
    DEFAULT_COMMIT_MESSAGE="",
    COMMIT_MESSAGE="",
    DISABLE_REGISTRATION=False,
    NOTIFY_USER_ON_APPROVAL=False,
    WIKILINK_STYLE="",
    GIT_REMOTE_PULL_URL="",
    GIT_REMOTE_PULL_PRIVATE_KEY="",
    GIT_REMOTE_PUSH_URL="",
    GIT_REMOTE_PUSH_PRIVATE_KEY="",
)

app.config.from_envvar("STACKLENS_SETTINGS", silent=True)

# allow direct env var overrides for Docker deployments
for _key in ("REPOSITORY", "SECRET_KEY", "SQLALCHEMY_DATABASE_URI"):
    if os.environ.get(_key):
        app.config[_key] = os.environ[_key]

mail = Mail()
csrf = CSRFProtect()

db.init_app(app)
mail.init_app(app)
csrf.init_app(app)

@app.template_filter('debug_unixtime')
def debug_unixtime_filter(url):
    return url

from stacklens.util import slugify

app.jinja_env.filters["slugify"] = slugify

def _load_custom_html(filename):
    try:
        from stacklens.helper import load_custom_html
        return load_custom_html(filename)
    except Exception:
        return ""

app.jinja_env.globals['load_custom_html'] = _load_custom_html
app.jinja_env.globals['plugin_sidebar_left_inject'] = lambda *args, **kwargs: ""
app.jinja_env.globals['plugin_sidebar_right_inject'] = lambda *args, **kwargs: ""
app.jinja_env.globals['plugin_html_head_inject'] = lambda *args, **kwargs: ""
app.jinja_env.globals['plugin_html_body_inject'] = lambda *args, **kwargs: ""
app.jinja_env.globals['os_getenv'] = os.environ.get

app.logger.setLevel(app.config["LOG_LEVEL"])
logging.getLogger("werkzeug").setLevel("INFO")

if len(app.config["SECRET_KEY"]) < 16:
    fatal_error("SECRET_KEY must be at least 16 chars")

if not app.config["REPOSITORY"]:
    fatal_error("REPOSITORY not configured")

storage = None
app_renderer = None
githttpserver = None


def init_storage():
    global storage
    import stacklens.gitstorage
    storage = stacklens.gitstorage.GitStorage(app.config["REPOSITORY"])


def init_renderer():
    global app_renderer
    from stacklens.renderer import StacklensRenderer
    app_renderer = StacklensRenderer(config=app.config)


def update_app_config():
    from stacklens.models import Preferences

    global mail

    with app.app_context():
        for item in Preferences.query:
            if item.name.upper().startswith("MAIL_PORT"):
                try:
                    item.value = int(item.value)
                except:
                    pass
            app.config[item.name] = item.value

        mail.init_app(app)


def init_runtime():
    with app.app_context():
        db.create_all()

    update_app_config()


def load_app_modules():
    import stacklens.views
    import stacklens.cli
    import stacklens.repomgmt
    import stacklens.remote

    init_storage()
    init_renderer()

    from stacklens.remote import GitHttpServer
    global githttpserver
    githttpserver = GitHttpServer(app.config["REPOSITORY"])

    stacklens.repomgmt.initialize_repo_management(storage)


def create_app():
    load_app_modules()
    init_runtime()
    return app


if __name__ == "__main__":
    create_app()
    app.run(host="0.0.0.0", port=8080)