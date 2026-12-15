
# DocuMind AI — Product Requirements

## Goal
Let anyone turn their documents into a searchable, citeable knowledge assistant —
with no signup, no setup friction, and no invented answers.

## Users
- Recruiters and visitors evaluating the project via the shared demo workspace
- Anyone needing fast, grounded answers from their own PDF/DOCX/TXT files

## Core Requirements
1. **Upload** PDF, DOCX, or TXT (max 20 MB) — parsed, chunked, and embedded
2. **Ask** natural-language questions with optional document scoping
3. **Answer** strictly from retrieved context; return "Not found in the provided
   documents." when the answer isn't present
4. **Cite** every factual claim with filename and page (or section for DOCX)
5. **Persist** conversations and messages per anonymous session
6. **Isolate** visitor uploads — each session sees only its own files
7. **Protect** demo documents from deletion
8. **Protect** the API — signed session cookie, CSRF token, rate limits

## Non-Goals
No login, no passwords, no user accounts, no billing.

## Success
A visitor opens the workspace, asks a question about a demo document, and gets
a correct, cited answer within seconds.