import json
import os
from datetime import datetime

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from issues.models import Reporter, Issue, CriticalIssue, LowPriorityIssue

REPORTERS_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'reporters.json')
ISSUES_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'issues.json')


def _load(path):
    """Read a JSON file and return its contents as a list. If the file
    doesn't exist yet, return an empty list instead of raising."""
    if not os.path.exists(path):
        return []
    with open(path, 'r') as f:
        content = f.read().strip()
        if not content:
            return []
        return json.loads(content)


def _save(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)


# ---------------------------------------------------------------------
# Reporter endpoints
# ---------------------------------------------------------------------

@csrf_exempt
@require_http_methods(["GET", "POST"])
def reporters_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON body'}, status=400)

        reporter = Reporter(
            id=data.get('id'),
            name=data.get('name'),
            email=data.get('email'),
            team=data.get('team'),
        )
        try:
            reporter.validate()
        except ValueError as e:
            return JsonResponse({'error': str(e)}, status=400)

        reporters = _load(REPORTERS_FILE)
        reporters.append(reporter.to_dict())
        _save(REPORTERS_FILE, reporters)

        return JsonResponse(reporter.to_dict(), status=201)

    # GET
    reporters = _load(REPORTERS_FILE)
    reporter_id = request.GET.get('id')

    if reporter_id is not None:
        try:
            reporter_id = int(reporter_id)
        except ValueError:
            return JsonResponse({'error': 'id must be an integer'}, status=400)
        for reporter in reporters:
            if reporter['id'] == reporter_id:
                return JsonResponse(reporter, status=200)
        return JsonResponse({'error': 'Reporter not found'}, status=404)

    return JsonResponse(reporters, safe=False, status=200)


# ---------------------------------------------------------------------
# Issue endpoints
# ---------------------------------------------------------------------

def _build_issue(data):
    """Instantiate the correct Issue subclass based on priority."""
    priority = data.get('priority')
    kwargs = dict(
        id=data.get('id'),
        title=data.get('title'),
        description=data.get('description'),
        status=data.get('status'),
        priority=priority,
        reporter_id=data.get('reporter_id'),
        created_at=str(datetime.now()),
    )
    if priority == 'critical':
        return CriticalIssue(**kwargs)
    elif priority == 'low':
        return LowPriorityIssue(**kwargs)
    else:
        return Issue(**kwargs)


@csrf_exempt
@require_http_methods(["GET", "POST"])
def issues_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON body'}, status=400)

        issue = _build_issue(data)
        try:
            issue.validate()
        except ValueError as e:
            return JsonResponse({'error': str(e)}, status=400)

        issues = _load(ISSUES_FILE)
        record = issue.to_dict()
        issues.append(record)
        _save(ISSUES_FILE, issues)

        response_data = issue.to_dict()
        response_data['message'] = issue.describe()
        return JsonResponse(response_data, status=201)

    # GET
    issues = _load(ISSUES_FILE)
    issue_id = request.GET.get('id')
    status_filter = request.GET.get('status')

    if issue_id is not None:
        try:
            issue_id = int(issue_id)
        except ValueError:
            return JsonResponse({'error': 'id must be an integer'}, status=400)
        for issue in issues:
            if issue['id'] == issue_id:
                return JsonResponse(issue, status=200)
        return JsonResponse({'error': 'Issue not found'}, status=404)

    if status_filter is not None:
        filtered = [issue for issue in issues if issue.get('status') == status_filter]
        return JsonResponse(filtered, safe=False, status=200)

    return JsonResponse(issues, safe=False, status=200)
