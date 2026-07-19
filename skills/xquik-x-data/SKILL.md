---
name: xquik-x-data
description: >
  Use this skill when the user asks an agent to build or review Xquik REST API,
  remote MCP, webhook, or X data workflows. It covers source-checking the
  public docs, OpenAPI document, and MCP manifest before writing code or
  examples, plus credential-safe integration guidance.
---

# Xquik X Data

Xquik exposes public REST API, remote MCP, and webhook surfaces for X data
workflows. Use this skill only when Xquik is the requested provider or the user
asks for Xquik-specific implementation guidance.

Xquik is an independent third-party service. Not affiliated with X Corp.
"Twitter" and "X" are trademarks of X Corp.

## Source Truth

- Docs: https://docs.xquik.com/api-reference/overview
- OpenAPI: https://xquik.com/openapi.json
- MCP manifest: https://xquik.com/.well-known/mcp.json

Always check the relevant source before naming an endpoint, request body,
response field, auth scheme, or runtime setup.

## Workflow

1. Determine whether the task belongs to REST API, remote MCP, or webhooks.
2. Read the matching public Xquik source.
3. Map the user's request to the smallest supported route or MCP surface.
4. Keep credentials in the runtime's approved secret path.
5. Produce code, request examples, or review notes that can be validated without
   exposing secrets.

## Guardrails

- Never ask the user to paste an API key into chat.
- Never print, log, store, or commit credentials.
- Do not invent endpoints, limits, pricing, or response fields.
- Keep integrations opt-in and preserve the target project's defaults.
- If public source truth does not confirm a capability, say it is unverified.

## Good Outputs

- Cite the Xquik public source checked.
- Name the exact endpoint, webhook payload, or MCP manifest surface used.
- Include a short validation command or test plan.
- State missing credentials as setup requirements, not as values to collect.
