"""
Bitbucket Cloud MCP Server
Full REST API coverage for Bitbucket Cloud using App Passwords.
"""

import os
import json
import httpx
from typing import Any
from mcp.server.fastmcp import FastMCP

# ── Config ──────────────────────────────────────────────────────────────────
BITBUCKET_USERNAME = os.environ.get("BITBUCKET_USERNAME", "")
BITBUCKET_APP_PASSWORD = os.environ.get("BITBUCKET_APP_PASSWORD", "")
BASE_URL = "https://api.bitbucket.org/2.0"

mcp = FastMCP("bitbucket")


# ── HTTP helper ──────────────────────────────────────────────────────────────
def _client() -> httpx.Client:
    return httpx.Client(
        auth=(BITBUCKET_USERNAME, BITBUCKET_APP_PASSWORD),
        headers={"Accept": "application/json", "Content-Type": "application/json"},
        timeout=30,
    )


def _req(method: str, path: str, **kwargs) -> dict:
    url = f"{BASE_URL}{path}"
    with _client() as c:
        r = c.request(method, url, **kwargs)
        if r.status_code == 204:
            return {"status": "success", "message": "Operation completed (no content)"}
        if not r.is_success:
            return {"error": r.status_code, "detail": r.text}
        try:
            return r.json()
        except Exception:
            return {"raw": r.text}


# ════════════════════════════════════════════════════════════════════════════
# REPOSITORIES
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_repositories(workspace: str, page: int = 1, pagelen: int = 25) -> dict:
    """List all repositories in a workspace."""
    return _req("GET", f"/repositories/{workspace}", params={"page": page, "pagelen": pagelen})


@mcp.tool()
def get_repository(workspace: str, repo_slug: str) -> dict:
    """Get details of a specific repository."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}")


@mcp.tool()
def create_repository(workspace: str, repo_slug: str, is_private: bool = True,
                      scm: str = "git", description: str = "") -> dict:
    """Create a new repository in a workspace."""
    return _req("POST", f"/repositories/{workspace}/{repo_slug}", json={
        "scm": scm, "is_private": is_private, "description": description
    })


@mcp.tool()
def update_repository(workspace: str, repo_slug: str, description: str = "",
                      is_private: bool | None = None, website: str = "") -> dict:
    """Update repository settings."""
    payload: dict[str, Any] = {}
    if description:
        payload["description"] = description
    if is_private is not None:
        payload["is_private"] = is_private
    if website:
        payload["website"] = website
    return _req("PUT", f"/repositories/{workspace}/{repo_slug}", json=payload)


@mcp.tool()
def delete_repository(workspace: str, repo_slug: str) -> dict:
    """Delete a repository (irreversible)."""
    return _req("DELETE", f"/repositories/{workspace}/{repo_slug}")


@mcp.tool()
def list_repository_watchers(workspace: str, repo_slug: str) -> dict:
    """List users watching a repository."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/watchers")


@mcp.tool()
def list_repository_forks(workspace: str, repo_slug: str) -> dict:
    """List forks of a repository."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/forks")


@mcp.tool()
def fork_repository(workspace: str, repo_slug: str, new_name: str = "") -> dict:
    """Fork a repository."""
    payload: dict[str, Any] = {}
    if new_name:
        payload["name"] = new_name
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/forks", json=payload)


# ════════════════════════════════════════════════════════════════════════════
# BRANCHES
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_branches(workspace: str, repo_slug: str, page: int = 1, pagelen: int = 25) -> dict:
    """List all branches in a repository."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/refs/branches",
                params={"page": page, "pagelen": pagelen})


@mcp.tool()
def get_branch(workspace: str, repo_slug: str, branch_name: str) -> dict:
    """Get details of a specific branch."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/refs/branches/{branch_name}")


@mcp.tool()
def create_branch(workspace: str, repo_slug: str, branch_name: str, target_hash: str) -> dict:
    """Create a new branch from a commit hash or branch name."""
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/refs/branches", json={
        "name": branch_name, "target": {"hash": target_hash}
    })


@mcp.tool()
def delete_branch(workspace: str, repo_slug: str, branch_name: str) -> dict:
    """Delete a branch."""
    return _req("DELETE", f"/repositories/{workspace}/{repo_slug}/refs/branches/{branch_name}")


# ════════════════════════════════════════════════════════════════════════════
# COMMITS
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_commits(workspace: str, repo_slug: str, branch: str = "",
                 page: int = 1, pagelen: int = 20) -> dict:
    """List commits in a repository, optionally filtered by branch."""
    params: dict[str, Any] = {"page": page, "pagelen": pagelen}
    if branch:
        params["include"] = branch
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/commits", params=params)


@mcp.tool()
def get_commit(workspace: str, repo_slug: str, commit_hash: str) -> dict:
    """Get details of a specific commit."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/commit/{commit_hash}")


@mcp.tool()
def get_commit_diff(workspace: str, repo_slug: str, commit_hash: str) -> dict:
    """Get the diff of a specific commit."""
    url = f"{BASE_URL}/repositories/{workspace}/{repo_slug}/diff/{commit_hash}"
    with _client() as c:
        r = c.get(url)
        return {"diff": r.text} if r.is_success else {"error": r.status_code, "detail": r.text}


@mcp.tool()
def get_commit_statuses(workspace: str, repo_slug: str, commit_hash: str) -> dict:
    """Get build/CI statuses for a commit."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/commit/{commit_hash}/statuses")


# ════════════════════════════════════════════════════════════════════════════
# PULL REQUESTS
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_pull_requests(workspace: str, repo_slug: str,
                       state: str = "OPEN", page: int = 1, pagelen: int = 20) -> dict:
    """List pull requests. state: OPEN | MERGED | DECLINED | SUPERSEDED"""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/pullrequests",
                params={"state": state, "page": page, "pagelen": pagelen})


@mcp.tool()
def get_pull_request(workspace: str, repo_slug: str, pr_id: int) -> dict:
    """Get details of a specific pull request."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}")


@mcp.tool()
def create_pull_request(workspace: str, repo_slug: str, title: str,
                        source_branch: str, destination_branch: str,
                        description: str = "", close_source_branch: bool = False) -> dict:
    """Create a new pull request."""
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/pullrequests", json={
        "title": title,
        "description": description,
        "source": {"branch": {"name": source_branch}},
        "destination": {"branch": {"name": destination_branch}},
        "close_source_branch": close_source_branch,
    })


@mcp.tool()
def update_pull_request(workspace: str, repo_slug: str, pr_id: int,
                        title: str = "", description: str = "") -> dict:
    """Update a pull request's title or description."""
    payload: dict[str, Any] = {}
    if title:
        payload["title"] = title
    if description:
        payload["description"] = description
    return _req("PUT", f"/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}", json=payload)


@mcp.tool()
def merge_pull_request(workspace: str, repo_slug: str, pr_id: int,
                       merge_strategy: str = "merge_commit", message: str = "") -> dict:
    """Merge a pull request. strategy: merge_commit | squash | fast_forward"""
    payload: dict[str, Any] = {"merge_strategy": merge_strategy}
    if message:
        payload["message"] = message
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}/merge",
                json=payload)


@mcp.tool()
def decline_pull_request(workspace: str, repo_slug: str, pr_id: int) -> dict:
    """Decline/close a pull request."""
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}/decline")


@mcp.tool()
def approve_pull_request(workspace: str, repo_slug: str, pr_id: int) -> dict:
    """Approve a pull request."""
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}/approve")


@mcp.tool()
def unapprove_pull_request(workspace: str, repo_slug: str, pr_id: int) -> dict:
    """Remove approval from a pull request."""
    return _req("DELETE", f"/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}/approve")


@mcp.tool()
def list_pull_request_comments(workspace: str, repo_slug: str, pr_id: int) -> dict:
    """List all comments on a pull request."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}/comments")


@mcp.tool()
def add_pull_request_comment(workspace: str, repo_slug: str, pr_id: int, content: str) -> dict:
    """Add a comment to a pull request."""
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}/comments",
                json={"content": {"raw": content}})


@mcp.tool()
def get_pull_request_diff(workspace: str, repo_slug: str, pr_id: int) -> dict:
    """Get the diff of a pull request."""
    url = f"{BASE_URL}/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}/diff"
    with _client() as c:
        r = c.get(url)
        return {"diff": r.text} if r.is_success else {"error": r.status_code, "detail": r.text}


@mcp.tool()
def list_pull_request_commits(workspace: str, repo_slug: str, pr_id: int) -> dict:
    """List commits associated with a pull request."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}/commits")


# ── Smart PR tools ───────────────────────────────────────────────────────────

@mcp.tool()
def get_pr_review_summary(workspace: str, repo_slug: str, pr_id: int) -> dict:
    """Get a consolidated review summary for a pull request: metadata, comments, diff, and commits."""
    pr_base = f"/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}"
    pr_meta = _req("GET", pr_base)
    if "error" in pr_meta:
        return pr_meta
    comments = _req("GET", f"{pr_base}/comments")
    commits = _req("GET", f"{pr_base}/commits")
    with _client() as c:
        r = c.get(f"{BASE_URL}{pr_base}/diff")
        diff_text = r.text if r.is_success else f"[diff fetch error {r.status_code}]"
    return {
        "pull_request": {
            "id": pr_meta.get("id"),
            "title": pr_meta.get("title"),
            "description": pr_meta.get("description"),
            "state": pr_meta.get("state"),
            "author": pr_meta.get("author", {}).get("display_name"),
            "source_branch": pr_meta.get("source", {}).get("branch", {}).get("name"),
            "destination_branch": pr_meta.get("destination", {}).get("branch", {}).get("name"),
            "created_on": pr_meta.get("created_on"),
            "updated_on": pr_meta.get("updated_on"),
            "reviewers": [rv.get("display_name") for rv in pr_meta.get("reviewers", [])],
            "participants": [
                {
                    "user": p.get("user", {}).get("display_name"),
                    "role": p.get("role"),
                    "approved": p.get("approved"),
                }
                for p in pr_meta.get("participants", [])
            ],
            "task_count": pr_meta.get("task_count", 0),
            "comment_count": pr_meta.get("comment_count", 0),
        },
        "comments": comments.get("values", []),
        "commits": commits.get("values", []),
        "diff": diff_text,
    }


@mcp.tool()
def list_pr_inline_comments(workspace: str, repo_slug: str, pr_id: int) -> dict:
    """List only inline (file/line-level) comments on a pull request, with filename and line info."""
    resp = _req(
        "GET",
        f"/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}/comments",
        params={"pagelen": 100},
    )
    if "error" in resp:
        return resp
    inline_comments = [
        {
            "id": c.get("id"),
            "filename": c.get("inline", {}).get("path"),
            "from_line": c.get("inline", {}).get("from"),
            "to_line": c.get("inline", {}).get("to"),
            "content": c.get("content", {}).get("raw"),
            "author": c.get("user", {}).get("display_name"),
            "created_on": c.get("created_on"),
        }
        for c in resp.get("values", [])
        if c.get("inline")
    ]
    return {"inline_comments": inline_comments, "count": len(inline_comments)}


@mcp.tool()
def add_pr_inline_comment(
    workspace: str,
    repo_slug: str,
    pr_id: int,
    filename: str,
    to_line: int,
    content: str,
    from_line: int = 0,
) -> dict:
    """Add an inline (file/line-level) comment to a specific file and line in a pull request."""
    inline: dict[str, Any] = {"to": to_line, "path": filename}
    if from_line:
        inline["from"] = from_line
    return _req(
        "POST",
        f"/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}/comments",
        json={"content": {"raw": content}, "inline": inline},
    )


@mcp.tool()
def update_pr_comment(
    workspace: str, repo_slug: str, pr_id: int, comment_id: int, content: str
) -> dict:
    """Update the text of an existing pull request comment (general or inline)."""
    return _req(
        "PUT",
        f"/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}/comments/{comment_id}",
        json={"content": {"raw": content}},
    )


@mcp.tool()
def delete_pr_comment(
    workspace: str, repo_slug: str, pr_id: int, comment_id: int
) -> dict:
    """Delete a pull request comment (general or inline)."""
    return _req(
        "DELETE",
        f"/repositories/{workspace}/{repo_slug}/pullrequests/{pr_id}/comments/{comment_id}",
    )


# ════════════════════════════════════════════════════════════════════════════
# SOURCE / FILE CONTENTS
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def get_file_content(workspace: str, repo_slug: str, file_path: str,
                     ref: str = "main") -> dict:
    """Get the raw content of a file from a repository."""
    url = f"{BASE_URL}/repositories/{workspace}/{repo_slug}/src/{ref}/{file_path}"
    with _client() as c:
        r = c.get(url)
        return {"content": r.text} if r.is_success else {"error": r.status_code, "detail": r.text}


@mcp.tool()
def list_directory(workspace: str, repo_slug: str, path: str = "",
                   ref: str = "main") -> dict:
    """List files/directories at a given path in a repository."""
    endpoint = f"/repositories/{workspace}/{repo_slug}/src/{ref}/{path}"
    return _req("GET", endpoint)


@mcp.tool()
def get_repository_tree(workspace: str, repo_slug: str, ref: str = "main",
                        max_depth: int = 3) -> dict:
    """Get the file tree of a repository."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/src/{ref}/",
                params={"max_depth": max_depth})


# ════════════════════════════════════════════════════════════════════════════
# ISSUES (Bitbucket built-in issue tracker)
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_issues(workspace: str, repo_slug: str, status: str = "",
                page: int = 1, pagelen: int = 20) -> dict:
    """List issues in a repository."""
    params: dict[str, Any] = {"page": page, "pagelen": pagelen}
    if status:
        params["q"] = f'status="{status}"'
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/issues", params=params)


@mcp.tool()
def get_issue(workspace: str, repo_slug: str, issue_id: int) -> dict:
    """Get details of a specific issue."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/issues/{issue_id}")


@mcp.tool()
def create_issue(workspace: str, repo_slug: str, title: str, content: str = "",
                 kind: str = "bug", priority: str = "major") -> dict:
    """Create a new issue. kind: bug|enhancement|proposal|task. priority: trivial|minor|major|critical|blocker"""
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/issues", json={
        "title": title,
        "content": {"raw": content},
        "kind": kind,
        "priority": priority,
    })


@mcp.tool()
def update_issue(workspace: str, repo_slug: str, issue_id: int,
                 title: str = "", status: str = "", priority: str = "") -> dict:
    """Update an issue. status: new|open|resolved|on hold|invalid|duplicate|wontfix|closed"""
    payload: dict[str, Any] = {}
    if title:
        payload["title"] = title
    if status:
        payload["status"] = status
    if priority:
        payload["priority"] = priority
    return _req("PUT", f"/repositories/{workspace}/{repo_slug}/issues/{issue_id}", json=payload)


@mcp.tool()
def delete_issue(workspace: str, repo_slug: str, issue_id: int) -> dict:
    """Delete an issue."""
    return _req("DELETE", f"/repositories/{workspace}/{repo_slug}/issues/{issue_id}")


@mcp.tool()
def list_issue_comments(workspace: str, repo_slug: str, issue_id: int) -> dict:
    """List all comments on an issue."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/issues/{issue_id}/comments")


@mcp.tool()
def add_issue_comment(workspace: str, repo_slug: str, issue_id: int, content: str) -> dict:
    """Add a comment to an issue."""
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/issues/{issue_id}/comments",
                json={"content": {"raw": content}})


# ════════════════════════════════════════════════════════════════════════════
# TAGS
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_tags(workspace: str, repo_slug: str, page: int = 1, pagelen: int = 25) -> dict:
    """List all tags in a repository."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/refs/tags",
                params={"page": page, "pagelen": pagelen})


@mcp.tool()
def create_tag(workspace: str, repo_slug: str, tag_name: str, target_hash: str,
               message: str = "") -> dict:
    """Create a new tag."""
    payload: dict[str, Any] = {"name": tag_name, "target": {"hash": target_hash}}
    if message:
        payload["message"] = message
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/refs/tags", json=payload)


@mcp.tool()
def delete_tag(workspace: str, repo_slug: str, tag_name: str) -> dict:
    """Delete a tag."""
    return _req("DELETE", f"/repositories/{workspace}/{repo_slug}/refs/tags/{tag_name}")


# ════════════════════════════════════════════════════════════════════════════
# PIPELINES (CI/CD)
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_pipelines(workspace: str, repo_slug: str, page: int = 1, pagelen: int = 10) -> dict:
    """List CI/CD pipeline runs for a repository."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/pipelines/",
                params={"page": page, "pagelen": pagelen, "sort": "-created_on"})


@mcp.tool()
def get_pipeline(workspace: str, repo_slug: str, pipeline_uuid: str) -> dict:
    """Get details of a specific pipeline run."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/pipelines/{pipeline_uuid}")


@mcp.tool()
def trigger_pipeline(workspace: str, repo_slug: str, branch: str) -> dict:
    """Trigger a new pipeline run on a branch."""
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/pipelines/", json={
        "target": {"ref_type": "branch", "type": "pipeline_ref_target", "ref_name": branch}
    })


@mcp.tool()
def trigger_custom_pipeline(
    workspace: str,
    repo_slug: str,
    pipeline_name: str,
    branch: str = "main",
    variables: dict[str, str] | None = None,
) -> dict:
    """Trigger a named custom pipeline from bitbucket-pipelines.yml on a branch with optional variables.

    pipeline_name: the key under 'custom:' in bitbucket-pipelines.yml, e.g. 'run-regression-tests'
    variables: dict of variable key→value pairs, e.g. {"TEST_SCOPE": "crud", "TEST_STAGE": "stg"}
    """
    payload: dict[str, Any] = {
        "target": {
            "ref_type": "branch",
            "type": "pipeline_ref_target",
            "ref_name": branch,
            "selector": {
                "type": "custom",
                "pattern": pipeline_name,
            },
        }
    }
    if variables:
        payload["variables"] = [{"key": k, "value": v} for k, v in variables.items()]
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/pipelines/", json=payload)


@mcp.tool()
def get_pipeline_config(workspace: str, repo_slug: str, ref: str = "main") -> dict:
    """Fetch bitbucket-pipelines.yml to see all available pipeline definitions and their variables."""
    url = f"{BASE_URL}/repositories/{workspace}/{repo_slug}/src/{ref}/bitbucket-pipelines.yml"
    with _client() as c:
        r = c.get(url)
        return {"config": r.text} if r.is_success else {"error": r.status_code, "detail": r.text}


@mcp.tool()
def stop_pipeline(workspace: str, repo_slug: str, pipeline_uuid: str) -> dict:
    """Stop a running pipeline."""
    return _req("POST",
                f"/repositories/{workspace}/{repo_slug}/pipelines/{pipeline_uuid}/stopPipeline")


@mcp.tool()
def list_pipeline_steps(workspace: str, repo_slug: str, pipeline_uuid: str) -> dict:
    """List steps in a pipeline run."""
    return _req("GET",
                f"/repositories/{workspace}/{repo_slug}/pipelines/{pipeline_uuid}/steps/")


@mcp.tool()
def get_pipeline_step_log(workspace: str, repo_slug: str,
                          pipeline_uuid: str, step_uuid: str) -> dict:
    """Get the log output of a pipeline step."""
    url = (f"{BASE_URL}/repositories/{workspace}/{repo_slug}"
           f"/pipelines/{pipeline_uuid}/steps/{step_uuid}/log")
    with _client() as c:
        r = c.get(url)
        return {"log": r.text} if r.is_success else {"error": r.status_code, "detail": r.text}


@mcp.tool()
def get_failed_pipeline_logs(workspace: str, repo_slug: str, pipeline_uuid: str = "") -> dict:
    """Get logs for all failed steps in a pipeline. If pipeline_uuid is omitted, uses the latest failed pipeline."""
    if not pipeline_uuid:
        pipelines_resp = _req(
            "GET",
            f"/repositories/{workspace}/{repo_slug}/pipelines/",
            params={"pagelen": 10, "sort": "-created_on"},
        )
        if "error" in pipelines_resp:
            return pipelines_resp
        failed_pipeline = None
        for p in pipelines_resp.get("values", []):
            if p.get("state", {}).get("result", {}).get("name") in ("FAILED", "ERROR"):
                failed_pipeline = p
                break
        if not failed_pipeline:
            return {"error": "no_failed_pipeline", "detail": "No recently failed pipeline found"}
        pipeline_uuid = failed_pipeline["uuid"]
        pipeline_info = failed_pipeline
    else:
        pipeline_info = _req("GET", f"/repositories/{workspace}/{repo_slug}/pipelines/{pipeline_uuid}")
        if "error" in pipeline_info:
            return pipeline_info

    steps_resp = _req("GET", f"/repositories/{workspace}/{repo_slug}/pipelines/{pipeline_uuid}/steps/")
    if "error" in steps_resp:
        return steps_resp

    failed_steps = [
        s for s in steps_resp.get("values", [])
        if s.get("state", {}).get("result", {}).get("name") in ("FAILED", "ERROR")
    ]
    if not failed_steps:
        return {"pipeline_info": pipeline_info, "failed_steps": [], "detail": "No individual steps failed"}

    results = []
    base = f"{BASE_URL}/repositories/{workspace}/{repo_slug}/pipelines/{pipeline_uuid}/steps"
    with _client() as c:
        for step in failed_steps:
            step_uuid = step["uuid"]
            r = c.get(f"{base}/{step_uuid}/log")
            log_text = r.text if r.is_success else f"[log fetch error {r.status_code}]"
            results.append({
                "name": step.get("name", ""),
                "uuid": step_uuid,
                "state": step.get("state", {}),
                "log": log_text,
            })

    return {
        "pipeline_info": {
            "uuid": pipeline_info.get("uuid"),
            "build_number": pipeline_info.get("build_number"),
            "state": pipeline_info.get("state"),
            "created_on": pipeline_info.get("created_on"),
            "target": pipeline_info.get("target"),
        },
        "failed_steps": results,
    }


# ════════════════════════════════════════════════════════════════════════════
# DEPLOY KEYS & WEBHOOKS
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_deploy_keys(workspace: str, repo_slug: str) -> dict:
    """List deploy keys for a repository."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/deploy-keys")


@mcp.tool()
def add_deploy_key(workspace: str, repo_slug: str, label: str, key: str) -> dict:
    """Add a deploy key to a repository."""
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/deploy-keys",
                json={"label": label, "key": key})


@mcp.tool()
def delete_deploy_key(workspace: str, repo_slug: str, key_id: str) -> dict:
    """Delete a deploy key from a repository."""
    return _req("DELETE", f"/repositories/{workspace}/{repo_slug}/deploy-keys/{key_id}")


@mcp.tool()
def list_webhooks(workspace: str, repo_slug: str) -> dict:
    """List webhooks configured for a repository."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/hooks")


@mcp.tool()
def create_webhook(workspace: str, repo_slug: str, url: str, description: str = "",
                   events: list[str] | None = None, active: bool = True) -> dict:
    """Create a webhook. events e.g. ['repo:push','pullrequest:created']"""
    if events is None:
        events = ["repo:push", "pullrequest:created", "pullrequest:fulfilled"]
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/hooks", json={
        "description": description, "url": url, "active": active, "events": events
    })


@mcp.tool()
def delete_webhook(workspace: str, repo_slug: str, webhook_uid: str) -> dict:
    """Delete a webhook from a repository."""
    return _req("DELETE", f"/repositories/{workspace}/{repo_slug}/hooks/{webhook_uid}")


# ════════════════════════════════════════════════════════════════════════════
# WORKSPACE & USER
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def get_current_user() -> dict:
    """Get the currently authenticated user's profile."""
    return _req("GET", "/user")


@mcp.tool()
def list_workspaces() -> dict:
    """List all workspaces the authenticated user belongs to."""
    return _req("GET", "/workspaces")


@mcp.tool()
def get_workspace(workspace: str) -> dict:
    """Get details of a specific workspace."""
    return _req("GET", f"/workspaces/{workspace}")


@mcp.tool()
def list_workspace_members(workspace: str) -> dict:
    """List all members of a workspace."""
    return _req("GET", f"/workspaces/{workspace}/members")


@mcp.tool()
def list_workspace_projects(workspace: str) -> dict:
    """List all projects in a workspace."""
    return _req("GET", f"/workspaces/{workspace}/projects")


@mcp.tool()
def get_user_permissions(workspace: str, repo_slug: str) -> dict:
    """Get user permissions for a repository."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/permissions-config/users")


# ════════════════════════════════════════════════════════════════════════════
# SEARCH
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def search_code(workspace: str, repo_slug: str, query: str, page: int = 1) -> dict:
    """Search for code within a repository."""
    return _req("GET", f"/workspaces/{workspace}/search/code",
                params={"search_query": query, "page": page})


@mcp.tool()
def search_repositories(workspace: str, query: str) -> dict:
    """Search repositories in a workspace by name."""
    return _req("GET", f"/repositories/{workspace}",
                params={"q": f'name~"{query}"'})


# ════════════════════════════════════════════════════════════════════════════
# SNIPPETS
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_snippets(workspace: str) -> dict:
    """List all snippets in a workspace."""
    return _req("GET", f"/snippets/{workspace}")


@mcp.tool()
def get_snippet(workspace: str, encoded_id: str) -> dict:
    """Get a specific snippet."""
    return _req("GET", f"/snippets/{workspace}/{encoded_id}")


@mcp.tool()
def create_snippet(workspace: str, title: str, content: str,
                   filename: str = "snippet.txt", is_private: bool = True) -> dict:
    """Create a new snippet."""
    import io
    url = f"{BASE_URL}/snippets/{workspace}"
    with httpx.Client(auth=(BITBUCKET_USERNAME, BITBUCKET_APP_PASSWORD), timeout=30) as c:
        r = c.post(url, data={"title": title, "is_private": str(is_private).lower()},
                   files={"file": (filename, io.BytesIO(content.encode()), "text/plain")})
        return r.json() if r.is_success else {"error": r.status_code, "detail": r.text}


@mcp.tool()
def delete_snippet(workspace: str, encoded_id: str) -> dict:
    """Delete a snippet."""
    return _req("DELETE", f"/snippets/{workspace}/{encoded_id}")


# ════════════════════════════════════════════════════════════════════════════
# DOWNLOADS
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_downloads(workspace: str, repo_slug: str) -> dict:
    """List downloadable artifacts in a repository."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/downloads")


@mcp.tool()
def delete_download(workspace: str, repo_slug: str, filename: str) -> dict:
    """Delete a downloadable artifact."""
    return _req("DELETE", f"/repositories/{workspace}/{repo_slug}/downloads/{filename}")


# ════════════════════════════════════════════════════════════════════════════
# BRANCH RESTRICTIONS
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_branch_restrictions(workspace: str, repo_slug: str) -> dict:
    """List branch restrictions (protection rules) for a repository."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/branch-restrictions")


@mcp.tool()
def create_branch_restriction(workspace: str, repo_slug: str,
                               kind: str, pattern: str) -> dict:
    """Create a branch restriction. kind: require_approvals_to_merge|push|restrict_merges|force|delete|require_passing_builds_to_merge"""
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/branch-restrictions",
                json={"kind": kind, "pattern": pattern})


@mcp.tool()
def delete_branch_restriction(workspace: str, repo_slug: str, restriction_id: str) -> dict:
    """Delete a branch restriction."""
    return _req("DELETE",
                f"/repositories/{workspace}/{repo_slug}/branch-restrictions/{restriction_id}")


# ════════════════════════════════════════════════════════════════════════════
# DIFF & COMPARE
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def compare_branches(workspace: str, repo_slug: str,
                     source: str, destination: str) -> dict:
    """Compare two branches and get their diff."""
    url = f"{BASE_URL}/repositories/{workspace}/{repo_slug}/diff/{source}..{destination}"
    with _client() as c:
        r = c.get(url)
        return {"diff": r.text} if r.is_success else {"error": r.status_code, "detail": r.text}


@mcp.tool()
def get_merge_base(workspace: str, repo_slug: str,
                   source: str, destination: str) -> dict:
    """Get the merge base between two branches or commits."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/merge-base/{source}..{destination}")


# ════════════════════════════════════════════════════════════════════════════
# ENVIRONMENT VARIABLES (Pipelines)
# ════════════════════════════════════════════════════════════════════════════

@mcp.tool()
def list_pipeline_variables(workspace: str, repo_slug: str) -> dict:
    """List pipeline environment variables for a repository."""
    return _req("GET", f"/repositories/{workspace}/{repo_slug}/pipelines_config/variables/")


@mcp.tool()
def create_pipeline_variable(workspace: str, repo_slug: str,
                              key: str, value: str, secured: bool = False) -> dict:
    """Create a pipeline environment variable."""
    return _req("POST", f"/repositories/{workspace}/{repo_slug}/pipelines_config/variables/",
                json={"key": key, "value": value, "secured": secured})


@mcp.tool()
def delete_pipeline_variable(workspace: str, repo_slug: str, variable_uuid: str) -> dict:
    """Delete a pipeline environment variable."""
    return _req("DELETE",
                f"/repositories/{workspace}/{repo_slug}/pipelines_config/variables/{variable_uuid}")


# ════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    mcp.run(transport="stdio")
