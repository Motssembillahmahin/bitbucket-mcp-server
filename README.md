# Bitbucket Cloud MCP Server

A comprehensive Python MCP server for Bitbucket Cloud with full REST API coverage.

---

## 📦 Requirements

- Python 3.11+
- A Bitbucket Cloud account
- A Bitbucket **App Password** (not your login password)

---

## 🔑 Step 1: Generate a Bitbucket App Password

1. Go to → **https://bitbucket.org/account/settings/app-passwords/**
2. Click **"Create app password"**
3. Give it a label (e.g. `claude-mcp`)
4. Enable the following **permissions**:

| Category        | Permissions                        |
|-----------------|------------------------------------|
| Account         | Read                               |
| Workspace       | Read                               |
| Repositories    | Read, Write, Admin                 |
| Pull requests   | Read, Write                        |
| Issues          | Read, Write                        |
| Pipelines       | Read, Write, Edit variables        |
| Snippets        | Read, Write                        |
| Webhooks        | Read, Write                        |

5. Copy the generated password — **you won't see it again!**

---

## ⚙️ Step 2: Install Dependencies

```bash
cd bitbucket-mcp-server
pip install -r requirements.txt
```

---

## 🚀 Step 3: Run the Server

Set environment variables and run:

```bash
export BITBUCKET_USERNAME="your_bitbucket_username"
export BITBUCKET_APP_PASSWORD="your_app_password_here"

python server.py
```

---

## 🔌 Step 4: Connect to Claude.ai

1. Open **Claude.ai** → **Settings** → **Integrations** (or Connectors)
2. Click **"Add custom MCP server"**
3. Fill in:
   - **Name:** `Bitbucket`
   - **Command:** `python`
   - **Args:** `/full/path/to/bitbucket-mcp-server/server.py`
   - **Environment Variables:**
     - `BITBUCKET_USERNAME` = your username
     - `BITBUCKET_APP_PASSWORD` = your app password
4. Save and enable the integration

### Alternative: claude_desktop_config.json

If using Claude Desktop, add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "bitbucket": {
      "command": "python",
      "args": ["/full/path/to/bitbucket-mcp-server/server.py"],
      "env": {
        "BITBUCKET_USERNAME": "your_username",
        "BITBUCKET_APP_PASSWORD": "your_app_password"
      }
    }
  }
}
```

---

## 🛠️ Available Tools (83)

### Repositories
- `list_repositories` — List all repos in a workspace
- `get_repository` — Get repo details
- `create_repository` — Create a new repo
- `update_repository` — Update repo settings
- `delete_repository` — Delete a repo
- `list_repository_watchers` — List watchers
- `list_repository_forks` — List forks
- `fork_repository` — Fork a repo

### Branches
- `list_branches` — List all branches
- `get_branch` — Get branch details
- `create_branch` — Create a new branch
- `delete_branch` — Delete a branch

### Commits
- `list_commits` — List commits (optionally by branch)
- `get_commit` — Get commit details
- `get_commit_diff` — Get commit diff
- `get_commit_statuses` — Get CI build statuses

### Pull Requests
- `list_pull_requests` — List PRs (OPEN/MERGED/DECLINED)
- `get_pull_request` — Get PR details
- `create_pull_request` — Create a PR
- `update_pull_request` — Update PR title/description
- `merge_pull_request` — Merge a PR
- `decline_pull_request` — Decline a PR
- `approve_pull_request` — Approve a PR
- `unapprove_pull_request` — Remove approval
- `list_pull_request_comments` — List PR comments
- `add_pull_request_comment` — Add a comment
- `get_pull_request_diff` — Get PR diff
- `list_pull_request_commits` — List PR commits

#### Smart PR Review Tools
- `get_pr_review_summary` — Consolidated PR review: metadata, reviewers, all comments, commits, and full diff in one call
- `list_pr_inline_comments` — List only inline (file/line-level) review comments with filename and line number
- `add_pr_inline_comment` — Add an inline comment to a specific file and line in a PR
- `update_pr_comment` — Edit the text of any existing PR comment
- `delete_pr_comment` — Delete a PR comment

### Source / Files
- `get_file_content` — Get raw file content
- `list_directory` — List files in a directory
- `get_repository_tree` — Get full file tree

### Issues
- `list_issues` — List issues
- `get_issue` — Get issue details
- `create_issue` — Create an issue
- `update_issue` — Update issue status/priority
- `delete_issue` — Delete an issue
- `list_issue_comments` — List issue comments
- `add_issue_comment` — Add comment to issue

### Tags
- `list_tags` — List all tags
- `create_tag` — Create a new tag
- `delete_tag` — Delete a tag

### Pipelines (CI/CD)
- `list_pipelines` — List pipeline runs
- `get_pipeline` — Get pipeline details
- `trigger_pipeline` — Trigger a new pipeline
- `stop_pipeline` — Stop a running pipeline
- `list_pipeline_steps` — List steps in a pipeline
- `get_pipeline_step_log` — Get step log output

#### Smart Pipeline Tools
- `trigger_custom_pipeline` — Trigger any named custom pipeline from `bitbucket-pipelines.yml` on any branch with optional variables (e.g. `{"TEST_SCOPE": "crud"}`)
- `get_pipeline_config` — Fetch `bitbucket-pipelines.yml` to see all available pipeline definitions and their variables
- `get_failed_pipeline_logs` — Automatically find the latest failed pipeline (or a specific one) and fetch all failed step logs in one call

### Pipeline Variables
- `list_pipeline_variables` — List env variables
- `create_pipeline_variable` — Create an env variable
- `delete_pipeline_variable` — Delete an env variable

### Webhooks
- `list_webhooks` — List webhooks
- `create_webhook` — Create a webhook
- `delete_webhook` — Delete a webhook

### Deploy Keys
- `list_deploy_keys` — List deploy keys
- `add_deploy_key` — Add a deploy key
- `delete_deploy_key` — Delete a deploy key

### Branch Restrictions
- `list_branch_restrictions` — List protection rules
- `create_branch_restriction` — Create a rule
- `delete_branch_restriction` — Delete a rule

### Workspace & User
- `get_current_user` — Get authenticated user info
- `list_workspaces` — List all workspaces
- `get_workspace` — Get workspace details
- `list_workspace_members` — List workspace members
- `list_workspace_projects` — List workspace projects
- `get_user_permissions` — Get user permissions for a repo

### Search
- `search_code` — Search code in a repo
- `search_repositories` — Search repos by name

### Snippets
- `list_snippets` — List all snippets
- `get_snippet` — Get a snippet
- `create_snippet` — Create a snippet
- `delete_snippet` — Delete a snippet

### Downloads
- `list_downloads` — List downloadable artifacts
- `delete_download` — Delete an artifact

### Compare
- `compare_branches` — Compare two branches
- `get_merge_base` — Get merge base between branches

---

## 🔒 Security Notes

- **Never commit your App Password** to version control
- Use environment variables or a `.env` file (add `.env` to `.gitignore`)
- Grant only the permissions your use-case requires
- Rotate App Passwords periodically

---

## 📝 Example Usage with Claude

Once connected, you can ask Claude:

- *"List all repositories in my workspace `my-team`"*
- *"Create a pull request from `feature/login` to `main` in repo `my-app`"*
- *"Show me the last 10 commits on the `develop` branch"*
- *"Trigger a pipeline on the `main` branch of `my-repo`"*
- *"What's the content of `src/main.py` in `my-repo`?"*
- *"List all open issues in `my-repo`"*
