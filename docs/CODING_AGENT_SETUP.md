# NEXUS GitHub Coding Agent (Preview)

This feature is additive and is developed on the branch
`feature/nexus-github-coding-agent`. It does not replace the existing chat endpoint.

## What it can do

- Create a separate GitHub repository under the configured owner when explicitly requested.
- Automatically create the new repository's isolated `agent/bootstrap` working branch.
- Select a target repository and working branch for file operations.
- List files, read text files, create files, update files, and commit changes.
- Scaffold up to 12 website files in one operation with `write_files`, creating or updating files on the selected working branch.
- Automatically create the `agent/bootstrap` branch before installing the GitHub Actions workflow (required for the workflow file commit).
- Automatically add a GitHub Actions workflow to newly created project repositories. Pushes to `agent/**` trigger isolated Node.js build and PHP/Composer validation checks when matching project files exist.
- Analyze failed GitHub Actions logs with Groq and propose up to three safe source-code patches through the Auto Fix endpoint.
- Keep NEXUS itself isolated: project creation targets a new repository rather than changing the NEXUS repository.

NEXUS's Vercel function itself cannot run Composer, Artisan, npm, shell commands, database migrations, or tests. A newly created project repository receives a GitHub Actions workflow that can run Node builds and PHP/Composer validation on subsequent pushes to its `agent/**` branch. Database-backed migrations, browser tests, and deployment are not yet wired into NEXUS. Auto Fix can propose limited source-code replacements from failed workflow logs, but it does not run or verify a retry itself. `write_files` only commits source files to GitHub; it does not execute or publish the website.
Those require a separate isolated execution runner and are intentionally not enabled here.

## Vercel environment variables

Set these for the **Preview** environment while testing this feature:

- `GROQ_API_KEY`: Groq API key. Keep it server-side.
- `GROQ_MODEL`: for example `openai/gpt-oss-20b`, if that model is enabled for the account.
- `GITHUB_TOKEN`: token must have repository Contents read/write, Metadata read, and Actions read access for the configured NEXUS and generated project repositories. To create new repositories, the token also needs permission to create repositories for the authenticated account (a classic token with the appropriate `repo` scope is commonly used; follow GitHub's current token policy). Do not paste the token into chat or frontend code.
- `GITHUB_OWNER`: repository owner, e.g. `suseeno`.
- `GITHUB_REPO`: repository name, e.g. `nexus-ai-cloud-1`.
- `GITHUB_BASE_BRANCH`: base branch, normally `main`.
- `GITHUB_WORK_BRANCH`: dedicated non-default branch, e.g. `feature/nexus-github-coding-agent`.
- `NEXUS_CODING_AGENT_PASSWORD`: a long, unique access password used by the coding-agent UI.

Never put `GITHUB_TOKEN`, `GROQ_API_KEY`, or the coding-agent password in frontend source code or commit them to Git.

## Endpoint

- Health/configuration check: `GET /api/coding_agent`
- Coding request: `POST /api/coding_agent`

The POST request requires the `X-Nexus-Agent-Password` header and JSON body:

```json
{
  "prompt": "Inspect the API folder and explain its structure.",
  "messages": []
}
```

The UI sends this header from the password field shown when the GitHub Coding Agent is selected.

## Safety limits

- The NEXUS owner and default repository are fixed by server-side environment variables; target repositories must remain under that owner.
- New repositories are created only when explicitly requested and get an `agent/bootstrap` working branch.
- Writes to `main` or `master` are blocked for file operations.
- File paths are validated; environment files and hidden secret files are blocked.
- File size is limited.
- There is no delete-file tool.
- No shell or arbitrary command execution is exposed.
- Repository file contents are treated as untrusted data.

## Auto Fix endpoint

- Endpoint: `POST /api/auto_fix`
- Requires the same `X-Nexus-Agent-Password` header as the coding agent.
- Accepts only repositories owned by `GITHUB_OWNER`, branches beginning with `agent/`, and completed failed workflow runs from that exact branch.
- Reads failed job logs, asks Groq for up to three complete-file replacements, and writes only allowlisted source/documentation file types.
- Dependency manifests, lockfiles, deployment configuration, hidden files, and `.github/` workflow files are blocked from Auto Fix edits.
- A successful patch commit should trigger a new workflow run if the repository workflow is installed and active. Verify the new run in GitHub Actions; do not assume the repair passed.

## Test procedure

1. Deploy this feature branch as a Vercel Preview deployment.
2. Set the environment variables above for Preview.
3. Redeploy the Preview deployment after changing environment variables.
4. Open the Preview URL and choose **GitHub Coding Agent**.
5. Enter the coding-agent password.
6. First test a read-only request: `List the files under api/ and summarize them.`
7. Then test a safe write request: `Create docs/nexus-agent-smoke-test.md with the sentence "NEXUS GitHub coding agent preview test".`
8. Confirm the commit appears on the configured working branch, not on `main`.
9. Remove the smoke-test file manually or leave it as a test record.

A successful GitHub commit does not mean the code has been executed or tested locally.


## Current execution boundary

Repository creation and GitHub file commits are implemented, but this is not yet a full local development runner. The Vercel function still cannot run Composer, Laravel Artisan, npm/Vite, MySQL migrations, browser tests, or shell commands. Do not mark a Laravel project as runnable until a separate isolated runner or GitHub Actions workflow has executed those steps and reported successful logs.
