# Quy Chuẩn Bố Trí Hệ Thống Django Full-Stack

> Tài liệu này tổng hợp các pattern và quy chuẩn bố trí từ project GOEDU (DMOJ Online Judge) để tái sử dụng cho các dự án tương lai.

---

## Mục Lục

1. [Tổng Quan Kiến Trúc](#1-tổng-quan-kiến-trúc)
2. [Cấu Trúc Thư Mục](#2-cấu-trúc-thư-mục)
3. [Models Layer](#3-models-layer)
4. [Views Layer](#4-views-layer)
5. [URLs Routing](#5-urls-routing)
6. [Celery - Task Queue](#6-celery---task-queue)
7. [WebSocket & Real-time](#7-websocket--real-time)
8. [Caching với Redis](#8-caching-với-redis)
9. [Bridge Server (Judge System)](#9-bridge-server-judge-system)
10. [Frontend Assets (CSS/JS)](#10-frontend-assets-cssjs)
11. [Templates & Jinja2](#11-templates--jinja2)
12. [Middleware Stack](#12-middleware-stack)
13. [Signals & Cache Invalidation](#13-signals--cache-invalidation)
14. [Settings Organization](#14-settings-organization)
15. [Entry Points](#15-entry-points)

---

## 1. Tổng Quan Kiến Trúc

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              CLIENT                                      │
│                    (Browser + WebSocket Client)                         │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           NGINX                                          │
│         (Reverse Proxy + Static Files + WebSocket Proxy)                │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        ▼                       ▼                       ▼
┌───────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   DJANGO      │     │   WEBSOCKET     │     │   BRIDGE        │
│   (WSGI/ASGI) │     │   DAEMON        │     │   SERVER        │
│   :8000       │     │   (Node.js)     │     │   (Python)      │
│               │     │   :9996/:9997   │     │   :9998/:9999   │
└───────┬───────┘     └────────┬────────┘     └────────┬────────┘
        │                      │                       │
        │         ┌────────────┴────────────┐          │
        │         ▼                         ▼          │
        │   ┌──────────┐           ┌──────────────┐    │
        │   │  REDIS   │◄──────────│   AMQP/WS    │    │
        │   │  CACHE   │           │   MESSAGE    │    │
        │   └──────────┘           └──────────────┘    │
        │                                              │
        └──────────────────┬───────────────────────────┘
                           ▼
                ┌─────────────────────┐
                │      DATABASE       │
                │   (MySQL/Postgres)  │
                └─────────────────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │      CELERY         │
                │   (Task Workers)    │
                └─────────────────────┘
```

### Các Thành Phần Chính

| Component | Công nghệ | Chức năng |
|-----------|-----------|-----------|
| **Web Server** | Django + Gunicorn/uWSGI | HTTP requests, business logic |
| **Task Queue** | Celery + Redis/RabbitMQ | Background jobs, async processing |
| **WebSocket** | Node.js daemon | Real-time notifications, live updates |
| **Cache** | Redis | Session, query cache, template fragments |
| **Bridge** | Python async server | External service communication |
| **Database** | MySQL/PostgreSQL | Persistent data storage |

---

## 2. Cấu Trúc Thư Mục

```
project_root/
├── manage.py                    # Django CLI
├── requirements.txt             # Dependencies
├── dmoj_celery.py              # Celery entry point
├── dmoj_bridge_async.py        # Bridge server entry point
│
├── dmoj/                        # Project config (settings)
│   ├── __init__.py
│   ├── settings.py             # Base settings
│   ├── local_settings.py       # Environment-specific (gitignored)
│   ├── urls.py                 # Root URL config
│   ├── celery.py               # Celery app config
│   ├── wsgi.py                 # WSGI entry
│   └── wsgi_async.py           # ASGI entry (optional)
│
├── judge/                       # Main application
│   ├── __init__.py
│   ├── apps.py                 # App config
│   ├── forms.py                # Django forms
│   ├── signals.py              # Signal handlers
│   ├── middleware.py           # Custom middleware
│   ├── caching.py              # Cache utilities
│   ├── event_poster.py         # Event posting interface
│   ├── event_poster_ws.py      # WebSocket event poster
│   ├── event_poster_amqp.py    # AMQP event poster
│   │
│   ├── models/                 # Data models (split by domain)
│   │   ├── __init__.py         # Re-export all models
│   │   ├── problem.py
│   │   ├── contest.py
│   │   ├── submission.py
│   │   ├── profile.py
│   │   ├── comment.py
│   │   └── choices.py          # Constants/Enums
│   │
│   ├── views/                  # View handlers (split by domain)
│   │   ├── __init__.py         # Base views, TitledTemplateView
│   │   ├── problem.py
│   │   ├── contest.py
│   │   ├── submission.py
│   │   ├── user.py
│   │   └── api/                # API views
│   │       └── api_v2.py
│   │
│   ├── tasks/                  # Celery tasks
│   │   ├── __init__.py
│   │   ├── submission.py
│   │   ├── contest.py
│   │   └── user.py
│   │
│   ├── bridge/                 # External service bridge
│   │   ├── __init__.py
│   │   ├── daemon.py           # Main bridge process
│   │   ├── server.py           # Socket server
│   │   ├── base_handler.py     # Base protocol handler
│   │   ├── judge_handler.py    # Judge-specific handler
│   │   └── django_handler.py   # Django-side handler
│   │
│   ├── utils/                  # Shared utilities
│   │   ├── views.py            # View mixins (TitleMixin, etc.)
│   │   ├── problems.py
│   │   └── celery.py           # Celery helpers
│   │
│   ├── admin/                  # Admin customizations
│   ├── migrations/             # Database migrations
│   ├── fixtures/               # Initial data
│   └── templatetags/           # Custom template tags
│
├── templates/                   # Jinja2/Django templates
│   ├── base.html
│   ├── common-content.html
│   ├── problem/
│   ├── contest/
│   ├── submission/
│   └── widgets/
│
├── resources/                   # Frontend assets
│   ├── style.scss              # Main SCSS entry
│   ├── common.js               # Shared JS
│   ├── event.js                # WebSocket client
│   ├── vars-common.scss        # CSS variables
│   ├── vars-default.scss       # Light theme
│   ├── vars-dark.scss          # Dark theme
│   └── libs/                   # Vendor libraries
│
├── websocket/                   # WebSocket daemon (Node.js)
│   ├── daemon.js
│   └── config.js
│
└── locale/                      # Translations (i18n)
    ├── en/
    └── vi/
```

---

## 3. Models Layer

### Pattern: Chia File Theo Domain

```python
# models/__init__.py - Re-export tất cả models
from judge.models.problem import Problem, ProblemType, License, Solution
from judge.models.contest import Contest, ContestParticipation, Rating
from judge.models.submission import Submission, SubmissionSource
from judge.models.profile import Profile, Organization, WebAuthnCredential
from judge.models.comment import Comment, CommentVote, CommentLock

# Đăng ký versioning (django-reversion)
from reversion import revisions
revisions.register(Problem, follow=["language_limits"])
revisions.register(Contest, follow=["contest_problems"])
revisions.register(Profile, exclude=["points", "last_access", "ip", "rating"])
```

### Pattern: Model với Caching

```python
# models/problem.py
class Problem(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    
    # Cached property với invalidation qua signals
    @cached_property
    def types_list(self):
        return list(self.types.values_list("full_name", flat=True))
    
    # Access control method
    def is_accessible_by(self, user):
        if self.is_public:
            return True
        if not user.is_authenticated:
            return False
        # ... complex permission logic
```

### Pattern: QuerySet Manager

```python
# models/problem.py
class TranslatedProblemQuerySet(SearchQuerySet):
    def add_i18n_name(self, language):
        return self.annotate(
            i18n_name=Coalesce(
                F(f"translations__{language}__name"),
                F("name"),
                output_field=CharField()
            )
        )
```

---

## 4. Views Layer

### Pattern: Mixin Architecture

```python
# utils/views.py - Base Mixins

class TitleMixin(object):
    """Thêm title vào template context"""
    title = "(untitled)"
    content_title = None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.get_title()
        if self.get_content_title():
            context["content_title"] = self.get_content_title()
        return context

    def get_title(self):
        return self.title


class DiggPaginatorMixin(object):
    """Custom paginator với better UX"""
    def get_paginator(self, queryset, per_page, **kwargs):
        return DiggPaginator(queryset, per_page, body=6, padding=2, **kwargs)


class QueryStringSortMixin(object):
    """Sorting qua query string ?order=field"""
    all_sorts = None
    default_sort = None
    default_desc = ()
```

### Pattern: Domain-Specific Mixins

```python
# views/problem.py

class ProblemMixin(object):
    """Dùng chung cho tất cả problem-related views"""
    model = Problem
    slug_url_kwarg = "problem"
    slug_field = "code"

    def get_object(self, queryset=None):
        problem = super().get_object(queryset)
        if not problem.is_accessible_by(self.request.user):
            raise Http404()
        return problem

    def no_such_problem(self):
        code = self.kwargs.get(self.slug_url_kwarg)
        return generic_message(
            self.request,
            _("No such problem"),
            _('Could not find problem "%s".') % code,
            status=404,
        )


class SolvedProblemMixin(object):
    """Track solved/attempted problems cho current user"""
    
    @cached_property
    def in_contest(self):
        return self.profile and self.profile.current_contest

    def get_completed_problems(self):
        if self.in_contest:
            return contest_completed_ids(self.profile.current_contest)
        return user_completed_ids(self.profile) if self.profile else ()
```

### Pattern: CommentedDetailView

```python
# comments.py

class CommentedDetailView(TemplateResponseMixin, SingleObjectMixin, View):
    """DetailView + Comment form + Post handling"""
    
    def get_comment_page(self):
        """Override to return page identifier like 'p:problem_code'"""
        raise NotImplementedError()

    def is_comment_locked(self):
        return CommentLock.objects.filter(
            page=self.get_comment_page()
        ).exists()

    @method_decorator(login_required)
    def post(self, request, *args, **kwargs):
        """Handle comment submission"""
        self.object = self.get_object()
        # ... comment processing
```

### Pattern: Composed View Class

```python
# views/problem.py

# Kết hợp nhiều mixins theo thứ tự MRO
class ProblemDetail(ProblemMixin, SolvedProblemMixin, CommentedDetailView):
    context_object_name = "problem"
    template_name = "problem/problem.html"

    def get_comment_page(self):
        return "p:%s" % self.object.code


class ProblemList(QueryStringSortMixin, TitleMixin, SolvedProblemMixin, ListView):
    model = Problem
    context_object_name = "problems"
    template_name = "problem/list.html"
    paginate_by = 50
    title = gettext_lazy("Problems")
```

---

## 5. URLs Routing

### Pattern: Nested Include với Path Prefix

```python
# urls.py

def paged_list_view(view, name):
    """Helper cho paginated views"""
    return include([
        path('', view.as_view(), name=name),
        path('<int:page>', view.as_view(), name=name),
    ])


urlpatterns = [
    # Simple routes
    path('problems/', problem.ProblemList.as_view(), name='problem_list'),
    
    # Nested routes cho resource
    path('problem/<str:problem>', include([
        path('', problem.ProblemDetail.as_view(), name='problem_detail'),
        path('/edit', problem.ProblemEdit.as_view(), name='problem_edit'),
        path('/submit', problem.ProblemSubmit.as_view(), name='problem_submit'),
        path('/rank/', paged_list_view(RankedSubmissions, 'ranked_submissions')),
        
        # Sub-nested routes
        path('/manage/submission', include([
            path('', ManageProblemSubmissionView.as_view(), name='problem_manage_submissions'),
            path('/rejudge', RejudgeSubmissionsView.as_view(), name='problem_submissions_rejudge'),
        ])),
    ])),
    
    # API versioned routes
    path('api/v2/', include([
        path('problems', api.APIProblemList.as_view()),
        path('problem/<str:problem>', api.APIProblemDetail.as_view()),
    ])),
]
```

### Pattern: Grouped URL Patterns

```python
# Tách patterns thành modules
register_patterns = [
    path('login/', user.CustomLoginView.as_view(), name='auth_login'),
    path('logout/', user.UserLogoutView.as_view(), name='auth_logout'),
    path('2fa/', two_factor.TwoFactorLoginView.as_view(), name='login_2fa'),
    # ...
]

urlpatterns = [
    path('accounts/', include(register_patterns)),
    # ...
]
```

---

## 6. Celery - Task Queue

### Celery App Configuration

```python
# dmoj/celery.py

import logging
from celery import Celery
from celery.signals import task_failure

app = Celery("dmoj")

from django.conf import settings
app.config_from_object(settings, namespace="CELERY")

# Support secret broker URL
if hasattr(settings, "CELERY_BROKER_URL_SECRET"):
    app.conf.broker_url = settings.CELERY_BROKER_URL_SECRET

# Auto-discover tasks from all apps
app.autodiscover_tasks()

# Log failures
logger = logging.getLogger("judge.celery")

@task_failure.connect()
def celery_failure_log(sender, task_id, exception, traceback, *args, **kwargs):
    logger.error(
        "Celery Task %s: %s",
        sender.name,
        task_id,
        exc_info=(type(exception), exception, traceback),
    )
```

### Celery Entry Point

```python
# dmoj_celery.py

import os

try:
    import MySQLdb
except ImportError:
    import dmoj_install_pymysql  # Fallback to PyMySQL

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dmoj.settings")

from dmoj.celery import app  # Import for side effect
```

### Task Definition Pattern

```python
# tasks/submission.py

from celery import shared_task
from judge.utils.celery import Progress

@shared_task(bind=True)
def rejudge_problem_filter(
    self, 
    problem_id, 
    id_range=None, 
    languages=None, 
    results=None, 
    user_id=None
):
    """
    Rejudge submissions với progress tracking.
    bind=True cho phép access self (task instance).
    """
    queryset = Submission.objects.filter(problem_id=problem_id)
    queryset = apply_submission_filter(queryset, id_range, languages, results)
    
    rejudged = 0
    with Progress(self, queryset.count()) as p:
        for submission in queryset.iterator():
            submission.judge(rejudge=True)
            rejudged += 1
            if rejudged % 10 == 0:
                p.done = rejudged
    
    return rejudged


@shared_task(bind=True)
def rescore_problem(self, problem_id, publicy_changed):
    """Rescore all submissions for a problem."""
    problem = Problem.objects.get(id=problem_id)
    submissions = Submission.objects.filter(problem_id=problem_id)
    
    with Progress(self, submissions.count(), stage=_("Modifying submissions")) as p:
        # ... processing with progress updates
```

### Settings cho Celery

```python
# settings.py

# Celery Configuration
CELERY_BROKER_URL = "redis://localhost:6379/0"
CELERY_RESULT_BACKEND = "redis://localhost:6379/0"
CELERY_WORKER_HIJACK_ROOT_LOGGER = False

# Task routes (optional)
CELERY_TASK_ROUTES = {
    'judge.tasks.submission.*': {'queue': 'submissions'},
    'judge.tasks.contest.*': {'queue': 'contests'},
}
```

### Chạy Celery Worker

```bash
# Development
celery -A dmoj_celery worker -l INFO

# Production (multiple queues)
celery -A dmoj_celery worker -l INFO -Q submissions,contests,default -c 4
```

---

## 7. WebSocket & Real-time

### Architecture

```
┌──────────────┐     POST message    ┌──────────────────┐
│   Django     │ ──────────────────► │   WebSocket      │
│   Server     │                     │   Daemon         │
└──────────────┘                     │   (Node.js)      │
                                     │   :9996/:9997    │
                                     └────────┬─────────┘
                                              │
                                              │ broadcast
                                              ▼
                                     ┌──────────────────┐
                                     │   Browser        │
                                     │   Clients        │
                                     └──────────────────┘
```

### WebSocket Daemon (Node.js)

```javascript
// websocket/daemon.js

var WebSocketServer = require('ws').Server;
var wss_receiver = new WebSocketServer({host: config.get_host, port: config.get_port});
var wss_sender = new WebSocketServer({host: config.post_host, port: config.post_port});
var messages = new queue();
var followers = new set();

// Message queue với catch-up
messages.post = function (channel, message) {
    message = {
        id: ++message_id,
        channel: channel,
        message: message
    };
    this.push(message);
    if (this.length > max_queue) this.shift();
    
    // Broadcast to all followers
    followers.each(function (client) {
        client.got_message(message);
    });
    return message.id;
};

// Client connection handling
wss_receiver.on('connection', function (socket) {
    socket.filter = {};
    
    var commands = {
        set_filter: function (request) {
            // Set channel filter
            socket.filter = request.filter;
            followers.add(socket);
            messages.catch_up(socket);
        },
    };
    
    socket.got_message = function (message) {
        if (message.channel in socket.filter)
            socket.send(JSON.stringify(message));
    };
});
```

### Event Poster Interface (Python)

```python
# event_poster.py - Interface switching

from django.conf import settings

__all__ = ["last", "post"]

if not settings.EVENT_DAEMON_USE:
    # No event daemon - stub functions
    def post(channel, message):
        return 0
    def last():
        return 0

elif hasattr(settings, "EVENT_DAEMON_AMQP"):
    # Use AMQP (RabbitMQ)
    from .event_poster_amqp import last, post

else:
    # Use WebSocket
    from .event_poster_ws import last, post
```

### WebSocket Event Poster

```python
# event_poster_ws.py

import json
import threading
from websocket import create_connection

__all__ = ["EventPoster", "post", "last"]
_local = threading.local()


class EventPoster(object):
    def __init__(self):
        self._connect()

    def _connect(self):
        self._conn = create_connection(settings.EVENT_DAEMON_POST)
        if settings.EVENT_DAEMON_KEY:
            self._conn.send(json.dumps({
                "command": "auth", 
                "key": settings.EVENT_DAEMON_KEY
            }))

    def post(self, channel, message, tries=0):
        try:
            self._conn.send(json.dumps({
                "command": "post",
                "channel": channel,
                "message": message
            }))
            resp = json.loads(self._conn.recv())
            return resp["id"]
        except WebSocketException:
            if tries > 10:
                raise
            self._connect()
            return self.post(channel, message, tries + 1)


# Thread-local poster
def _get_poster():
    if "poster" not in _local.__dict__:
        _local.poster = EventPoster()
    return _local.poster


def post(channel, message):
    try:
        return _get_poster().post(channel, message)
    except (WebSocketException, socket.error):
        del _local.poster
    return 0
```

### Frontend WebSocket Client

```javascript
// resources/event.js

function WSEventDispatcher(websocket_path, polling_base, last_msg) {
    this.websocket_path = websocket_path;
    this.last_msg = last_msg;
    this.events = {};
    this.channels = [];

    var receiver = this;

    function init_websocket() {
        receiver.websocket = new WebSocket(websocket_path);
        
        receiver.websocket.onopen = function () {
            receiver.websocket.send(JSON.stringify({
                command: 'start-msg',
                start: receiver.last_msg,
            }));
        };
        
        receiver.websocket.onmessage = function (event) {
            var data = JSON.parse(event.data);
            receiver.dispatch(data.channel, data.message);
            receiver.last_msg = data.id;
        };
        
        receiver.websocket.onclose = function (event) {
            // Auto reconnect
            setTimeout(init_websocket, 1000);
        };
    }

    // Public API
    this.on = function (channel, callback) {
        if (!(channel in this.events))
            this.events[channel] = new Event();
        this.events[channel].registerCallback(callback);
        this.channels.push(channel);
    };

    this.dispatch = function (channel, message) {
        if (channel in this.events)
            this.events[channel].fire(message);
    };
}
```

### Template Integration

```jinja2
{# base.html #}

{% if EVENT_LAST_MSG %}
<script>
    window.event_dispatcher = new WSEventDispatcher(
        '{{ EVENT_DAEMON_LOCATION }}',
        '{{ EVENT_DAEMON_POLL_LOCATION }}',
        '{{ EVENT_LAST_MSG }}'
    );
</script>
{% endif %}
```

### Settings cho WebSocket

```python
# settings.py

# Event Server Configuration
EVENT_DAEMON_USE = True
EVENT_DAEMON_POST = "ws://localhost:9997/"   # Django -> Daemon
EVENT_DAEMON_GET = "ws://localhost:9996/"    # Browser -> Daemon
EVENT_DAEMON_POLL = "/channels/"             # Long-polling fallback
EVENT_DAEMON_KEY = "your-secret-key"         # Authentication

# Alternative: AMQP (RabbitMQ)
# EVENT_DAEMON_AMQP = "amqp://guest:guest@localhost:5672/"
# EVENT_DAEMON_AMQP_EXCHANGE = "events"
```

---

## 8. Caching với Redis

### Settings Configuration

```python
# settings.py

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://localhost:6379/1",
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        }
    }
}

# Session backend
SESSION_ENGINE = "django.contrib.sessions.backends.cached_db"
```

### Cache Key Patterns

```python
# Naming convention: domain:identifier:variant

# User-specific caches
"user_complete:{user_id}"          # Completed problems
"user_attempted:{user_id}"         # Attempted problems

# Contest-specific caches
"contest_complete:{participation_id}"
"contest_attempted:{participation_id}"

# Problem-specific caches
"problem_tls:{problem_id}"         # Time limit
"problem_mls:{problem_id}"         # Memory limit
"problem_html:{problem_id}:{engine}:{lang}"

# Generated content
"generated-meta-problem:{lang}:{problem_id}"
```

### Cache Utilities

```python
# caching.py

from django.core.cache import cache

def finished_submission(sub):
    """Invalidate caches when submission finishes."""
    keys = [
        f"user_complete:{sub.user_id}",
        f"user_attempted:{sub.user_id}",
    ]
    if hasattr(sub, "contest"):
        participation = sub.contest.participation
        keys.extend([
            f"contest_complete:{participation.id}",
            f"contest_attempted:{participation.id}",
        ])
    cache.delete_many(keys)
```

### Template Fragment Caching

```jinja2
{# Với django-compressor và cache #}
{% cache 3600 problem_html problem.id math_engine LANGUAGE_CODE %}
    {{ problem.description | markdown("problem") }}
{% endcache %}
```

### Signal-Based Cache Invalidation

```python
# signals.py

from django.core.cache import cache
from django.core.cache.utils import make_template_fragment_key
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=Problem)
def problem_update(sender, instance, **kwargs):
    # Skip if only updating stats
    if hasattr(instance, "_updating_stats_only"):
        return

    # Delete all related cache keys
    cache.delete_many([
        make_template_fragment_key("submission_problem", (instance.id,)),
        make_template_fragment_key("problem_feed", (instance.id,)),
        f"problem_tls:{instance.id}",
        f"problem_mls:{instance.id}",
    ])
    
    # Delete language-specific caches
    cache.delete_many([
        make_template_fragment_key("problem_html", (instance.id, engine, lang))
        for lang, _ in settings.LANGUAGES
        for engine in EFFECTIVE_MATH_ENGINES
    ])
```

---

## 9. Bridge Server (Judge System)

### Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                        BRIDGE SERVER                              │
│                                                                   │
│   ┌─────────────────┐           ┌─────────────────────────┐      │
│   │   Django        │           │   Judge Servers         │      │
│   │   Handler       │           │   Handler               │      │
│   │   :9998         │           │   :9999                 │      │
│   └────────┬────────┘           └───────────┬─────────────┘      │
│            │                                │                     │
│            └────────────┬───────────────────┘                     │
│                         ▼                                         │
│                 ┌───────────────┐                                 │
│                 │  Judge List   │                                 │
│                 │  (In-Memory)  │                                 │
│                 └───────────────┘                                 │
└──────────────────────────────────────────────────────────────────┘
```

### Entry Point

```python
# dmoj_bridge_async.py

import os
import gevent.monkey

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dmoj.settings")
gevent.monkey.patch_all()  # Patch before Django import

import django
django.setup()

from judge.bridge.daemon import judge_daemon

if __name__ == "__main__":
    judge_daemon()
```

### Bridge Daemon

```python
# bridge/daemon.py

import signal
import threading
from functools import partial

from judge.bridge.django_handler import DjangoHandler
from judge.bridge.judge_handler import JudgeHandler
from judge.bridge.judge_list import JudgeList
from judge.bridge.server import Server
from judge.models import Judge, Submission


def reset_judges():
    """Reset all judges to offline on startup."""
    Judge.objects.update(online=False, ping=None, load=None)


def judge_daemon():
    reset_judges()
    
    # Reset in-progress submissions
    Submission.objects.filter(
        status__in=Submission.IN_PROGRESS_GRADING_STATUS
    ).update(status="IE", result="IE", error=None)
    
    # Shared judge list
    judges = JudgeList()

    # Start servers
    judge_server = Server(
        settings.BRIDGED_JUDGE_ADDRESS,
        partial(JudgeHandler, judges=judges)
    )
    django_server = Server(
        settings.BRIDGED_DJANGO_ADDRESS,
        partial(DjangoHandler, judges=judges)
    )

    threading.Thread(target=django_server.serve_forever).start()
    threading.Thread(target=judge_server.serve_forever).start()

    # Signal handling
    stop = threading.Event()

    def signal_handler(signum, _):
        stop.set()

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        stop.wait()
    finally:
        django_server.shutdown()
        judge_server.shutdown()
```

### Handler Pattern

```python
# bridge/judge_handler.py

class JudgeHandler(ZlibPacketHandler):
    def __init__(self, request, client_address, server, judges):
        super().__init__(request, client_address, server)
        self.judges = judges
        
        # Command handlers
        self.handlers = {
            "grading-begin": self.on_grading_begin,
            "grading-end": self.on_grading_end,
            "compile-error": self.on_compile_error,
            "test-case-status": self.on_test_case,
            "handshake": self.on_handshake,
            # ... more handlers
        }

    def on_grading_begin(self, packet):
        """Called when judge starts grading."""
        submission = Submission.objects.get(id=packet["submission-id"])
        submission.status = "G"  # Grading
        submission.save()
        
        # Notify via WebSocket
        event.post("submission_%s" % submission.id, {
            "type": "grading-begin",
        })

    def on_test_case(self, packet):
        """Called for each test case result."""
        # Save test case result
        SubmissionTestCase.objects.create(
            submission_id=packet["submission-id"],
            case=packet["position"],
            status=packet["status"],
            time=packet["time"],
            memory=packet["memory"],
        )
```

### Settings

```python
# settings.py

# Bridge Server Configuration
BRIDGED_JUDGE_ADDRESS = [("localhost", 9999)]  # Judge -> Bridge
BRIDGED_JUDGE_PROXIES = None
BRIDGED_DJANGO_ADDRESS = [("localhost", 9998)] # Django -> Bridge
BRIDGED_DJANGO_CONNECT = None
```

---

## 10. Frontend Assets (CSS/JS)

### SCSS Structure

```scss
// style.scss - Main entry point
@import "vars-common";     // Shared variables
@import "vars-default";    // Light theme
// @import "vars-dark";    // Dark theme (conditional)

@import "base";            // Reset, typography
@import "navbar";
@import "table";
@import "problem";
@import "contest";
@import "submission";
@import "comments";
@import "widgets";
```

### Theme Variables Pattern

```scss
// vars-common.scss
$content-max-width: 1200px;
$sidebar-width: 300px;
$border-radius: 4px;

// vars-default.scss (Light theme)
:root {
    --color-primary: #2196F3;
    --color-background: #ffffff;
    --color-text: #333333;
    --color-border: #dddddd;
}

// vars-dark.scss (Dark theme)
:root {
    --color-primary: #64B5F6;
    --color-background: #1e1e1e;
    --color-text: #e0e0e0;
    --color-border: #444444;
}
```

### JavaScript Organization

```javascript
// common.js - Shared utilities

// Polyfills
if (!String.prototype.startsWith) {
    String.prototype.startsWith = function(str, pos) {
        return this.substr(pos || 0, str.length) === str;
    };
}

// DOM utilities
function register_toggle(link) {
    link.click(function() {
        var toggled = link.next('.toggled');
        toggled.toggle(400);
        link.toggleClass('open closed');
    });
}

// Initialize on document ready
$(function() {
    $('.toggle').each(function() {
        register_toggle($(this));
    });
});
```

### Template Integration với django-compressor

```jinja2
{# base.html #}

{% compress css %}
    {# Theme stylesheets #}
    {% if perms.judge.test_site %}
        {% if PREFERRED_STYLE_CSS %}
            <link rel="stylesheet" href="{{ static(PREFERRED_STYLE_CSS) }}">
        {% else %}
            <link rel="stylesheet" href="{{ static(LIGHT_STYLE_CSS) }}" 
                  media="(prefers-color-scheme: light)">
            <link rel="stylesheet" href="{{ static(DARK_STYLE_CSS) }}" 
                  media="(prefers-color-scheme: dark)">
        {% endif %}
    {% else %}
        <link rel="stylesheet" href="{{ static(LIGHT_STYLE_CSS) }}">
    {% endif %}
    
    {# Vendor CSS #}
    <link rel="stylesheet" href="{{ static('libs/select2/select2.css') }}">
{% endcompress %}

{% compress js %}
    {# i18n #}
    <script>{{ inlinei18n(LANGUAGE_CODE)|safe }}</script>
    
    {# Core libraries #}
    <script src="{{ static('libs/jquery-3.4.1.min.js') }}"></script>
    <script src="{{ static('libs/moment.js') }}"></script>
    <script src="{{ static('libs/select2/select2.js') }}"></script>
    
    {# Application JS #}
    <script src="{{ static('common.js') }}"></script>
    <script src="{{ static('event.js') }}"></script>
{% endcompress %}

{# Page-specific assets #}
{% block js_media %}{% endblock %}
```

### Per-Page Assets Pattern

```jinja2
{# problem/problem.html #}

{% block content_media %}
    {% include "comments/media-css.html" %}
    <style>
        .problem-specific-style { /* ... */ }
    </style>
{% endblock %}

{% block content_js_media %}
    {% include "comments/media-js.html" %}
    <script>
        $(function() {
            // Page-specific initialization
        });
    </script>
{% endblock %}
```

---

## 11. Templates & Jinja2

### Template Hierarchy

```
templates/
├── base.html                    # Root layout
│   └── {% block body %}
│       └── common-content.html  # Content wrapper
│           └── {% block content %}
│               └── problem/problem.html
│
├── common-content.html          # Sidebar + main content layout
│
├── problem/
│   ├── problem.html            # Detail view
│   ├── list.html               # List view
│   └── submit.html             # Submit form
│
├── comments/
│   ├── media-css.html          # Comment CSS includes
│   └── media-js.html           # Comment JS includes
│
└── widgets/
    └── select2.html            # Reusable widget
```

### Block Structure

```jinja2
{# base.html #}
<!DOCTYPE html>
<html lang="{{ LANGUAGE_CODE }}">
<head>
    {% block title %}{{ title }} - {{ SITE_NAME }}{% endblock %}
    {% block meta %}{% endblock %}
    {% block media %}{% endblock %}
    {% block js_media %}{% endblock %}
</head>
<body>
    {% block body %}{% endblock %}
</body>
</html>
```

```jinja2
{# common-content.html #}
{% extends "base.html" %}

{% block body %}
<div id="content">
    <div id="content-main">
        {% block title_row %}
            <h2>{{ content_title or title }}</h2>
        {% endblock %}
        {% block content %}{% endblock %}
    </div>
    <div id="content-right">
        {% block info_float %}{% endblock %}
    </div>
</div>
{% endblock %}
```

### Jinja2 Settings

```python
# settings.py

TEMPLATES = [
    {
        "BACKEND": "django_jinja.backend.Jinja2",
        "DIRS": [os.path.join(BASE_DIR, "templates")],
        "APP_DIRS": False,
        "OPTIONS": {
            "match_extension": (".html", ".txt"),
            "match_regex": "^(?!admin/)",  # Exclude admin/
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.messages.context_processors.messages",
                "judge.template_context.comet_location",
                "judge.template_context.site_name",
                "judge.template_context.misc_config",
            ],
            "autoescape": select_autoescape(["html", "xml"]),
            "extensions": DEFAULT_EXTENSIONS + [
                "compressor.contrib.jinja2ext.CompressorExtension",
                "judge.jinja2.DMOJExtension",
            ],
        },
    },
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
        "DIRS": [os.path.join(BASE_DIR, "templates")],
        # For admin templates
    },
]
```

---

## 12. Middleware Stack

### Middleware Order (Critical!)

```python
# settings.py

MIDDLEWARE = (
    # 1. Short-circuit middleware (bypass for certain views)
    "judge.middleware.ShortCircuitMiddleware",
    
    # 2. Django core
    "django.middleware.common.CommonMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    
    # 3. API handling (before auth)
    "judge.middleware.APIMiddleware",
    
    # 4. Security
    "django.middleware.csrf.CsrfViewMiddleware",
    
    # 5. Authentication
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "judge.middleware.DMOJLoginMiddleware",  # Custom auth logic
    
    # 6. Messages
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    
    # 7. Custom middleware (depends on auth)
    "judge.user_log.LogUserAccessMiddleware",
    "judge.timezone.TimezoneMiddleware",
    "impersonate.middleware.ImpersonateMiddleware",
    "judge.middleware.DMOJImpersonationMiddleware",
    "judge.middleware.ContestMiddleware",  # Contest context
    
    # 8. Fallback handlers
    "django.contrib.flatpages.middleware.FlatpageFallbackMiddleware",
    "judge.social_auth.SocialAuthExceptionMiddleware",
    "django.contrib.redirects.middleware.RedirectFallbackMiddleware",
)
```

### Custom Middleware Patterns

```python
# middleware.py

class DMOJLoginMiddleware:
    """Extend request with profile and 2FA handling."""
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            request.profile = request.user.profile
            
            # 2FA check
            if self._needs_2fa(request):
                return HttpResponseRedirect(reverse("login_2fa"))
        else:
            request.profile = None
        
        return self.get_response(request)


class ContestMiddleware:
    """Add contest context to request."""
    
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.profile:
            request.profile.update_contest()
            request.participation = request.profile.current_contest
            request.in_contest = request.participation is not None
        else:
            request.in_contest = False
            request.participation = None
        
        return self.get_response(request)
```

---

## 13. Signals & Cache Invalidation

### Signal Pattern

```python
# signals.py

from django.core.cache import cache
from django.core.cache.utils import make_template_fragment_key
from django.db.models.signals import post_save, post_delete, m2m_changed
from django.dispatch import receiver


@receiver(post_save, sender=Problem)
def problem_update(sender, instance, **kwargs):
    """Invalidate caches when problem is updated."""
    
    # Skip stat-only updates
    if hasattr(instance, "_updating_stats_only"):
        return

    # Delete related cache keys
    cache.delete_many([
        make_template_fragment_key("submission_problem", (instance.id,)),
        make_template_fragment_key("problem_feed", (instance.id,)),
        f"problem_tls:{instance.id}",
        f"problem_mls:{instance.id}",
    ])
    
    # Delete language-variant caches
    cache.delete_many([
        make_template_fragment_key("problem_html", (instance.id, engine, lang))
        for lang, _ in settings.LANGUAGES
        for engine in EFFECTIVE_MATH_ENGINES
    ])
    
    # Delete generated files
    for lang, _ in settings.LANGUAGES:
        unlink_if_exists(f"{settings.PDF_CACHE}/{instance.code}.{lang}.pdf")


@receiver(post_save, sender=Profile)
def profile_update(sender, instance, **kwargs):
    """Invalidate profile-related caches."""
    if hasattr(instance, "_updating_stats_only"):
        return

    cache.delete_many([
        make_template_fragment_key("user_about", (instance.id, engine))
        for engine in EFFECTIVE_MATH_ENGINES
    ])


@receiver(post_delete, sender=WebAuthnCredential)
def webauthn_delete(sender, instance, **kwargs):
    """Cleanup when WebAuthn credential is deleted."""
    profile = instance.user
    if profile.webauthn_credentials.count() == 0:
        profile.is_webauthn_enabled = False
        profile.save(update_fields=["is_webauthn_enabled"])
```

---

## 14. Settings Organization

### Settings Pattern

```python
# settings.py - Base settings

# Build paths
import os
BASE_DIR = os.path.dirname(os.path.dirname(__file__))

# Security
SECRET_KEY = "change-in-local-settings"
DEBUG = True
ALLOWED_HOSTS = []

# Site configuration
SITE_ID = 1
SITE_NAME = "MySite"

# Application-specific settings
MY_APP_SETTING = "default_value"

# ... more settings ...

# Load local settings (environment-specific)
try:
    with open(os.path.join(os.path.dirname(__file__), "local_settings.py")) as f:
        exec(f.read(), globals())
except IOError:
    pass

# Computed values (after local_settings loaded)
COMPUTED_VALUE = f"{SITE_NAME} - {SOME_OTHER_SETTING}"
```

```python
# local_settings.py - Environment-specific (gitignored)

DEBUG = False
SECRET_KEY = "your-production-secret-key"
ALLOWED_HOSTS = ["example.com"]

# Database
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "myapp",
        "USER": "myuser",
        "PASSWORD": "mypassword",
        "HOST": "localhost",
    }
}

# Cache
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://localhost:6379/1",
    }
}

# Celery
CELERY_BROKER_URL = "redis://localhost:6379/0"
```

---

## 15. Entry Points

### WSGI (Production)

```python
# dmoj/wsgi.py

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dmoj.settings")
application = get_wsgi_application()
```

### Celery Worker

```python
# dmoj_celery.py

import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dmoj.settings")

from dmoj.celery import app
```

### Bridge Server

```python
# dmoj_bridge_async.py

import os
import gevent.monkey

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dmoj.settings")
gevent.monkey.patch_all()

import django
django.setup()

from judge.bridge.daemon import judge_daemon

if __name__ == "__main__":
    judge_daemon()
```

### Management Command

```bash
# Development
python manage.py runserver

# Production
gunicorn dmoj.wsgi:application -w 4 -b 0.0.0.0:8000

# Celery
celery -A dmoj_celery worker -l INFO

# Bridge
python dmoj_bridge_async.py

# WebSocket (Node.js)
node websocket/daemon.js
```

---

## Checklist Khi Tạo Project Mới

### 1. Project Structure
- [ ] Tạo cấu trúc thư mục theo pattern
- [ ] Setup `models/`, `views/`, `tasks/` directories
- [ ] Tạo `__init__.py` với proper exports

### 2. Models
- [ ] Chia models theo domain
- [ ] Implement `is_accessible_by()` methods
- [ ] Setup django-reversion nếu cần versioning
- [ ] Define cache key patterns

### 3. Views
- [ ] Tạo base mixins (TitleMixin, etc.)
- [ ] Tạo domain mixins (ProblemMixin, etc.)
- [ ] Compose views từ mixins

### 4. URLs
- [ ] Dùng nested `include()` cho resources
- [ ] Tạo helper `paged_list_view()`
- [ ] Group related patterns

### 5. Celery
- [ ] Setup celery.py với autodiscover
- [ ] Tạo entry point dmoj_celery.py
- [ ] Implement tasks với Progress tracking

### 6. WebSocket
- [ ] Setup Node.js daemon
- [ ] Implement EventPoster interface
- [ ] Create frontend WSEventDispatcher

### 7. Caching
- [ ] Configure Redis
- [ ] Define cache key conventions
- [ ] Implement signal-based invalidation

### 8. Frontend
- [ ] Setup SCSS với variables
- [ ] Configure django-compressor
- [ ] Template block structure

### 9. Settings
- [ ] Base settings với defaults
- [ ] local_settings.py pattern
- [ ] Environment-specific configs

### 10. Entry Points
- [ ] wsgi.py
- [ ] celery entry point
- [ ] Bridge entry point (if needed)

---

## Tài Liệu Tham Khảo

- [Django Documentation](https://docs.djangoproject.com/)
- [Celery Documentation](https://docs.celeryq.dev/)
- [Django Redis](https://github.com/jazzband/django-redis)
- [Django Jinja2](https://github.com/niwinz/django-jinja)
- [Django Compressor](https://django-compressor.readthedocs.io/)
