---
trigger: model_decision
description: Use for academic literature searches, researcher profiles, and writing guides based on papers.
---

# Valency

Valency searches and analyzes research from arXiv, bioRxiv, medRxiv, and
PubMed through the bundled **Valency Bond** MCP server. Reach for its tools
when the user asks about papers, authors, citations, research trends, or
academic literature.

## MCP server

The plugin registers the `valency` MCP server itself. If its tools are not
available when discovery is needed, say that Valency Bond is unavailable and ask the user to open the
interactive `/mcp` manager, select `valency`, and complete authentication. Do
not tell the user to install a separate connector plugin.

## Rules

- Never fabricate paper titles, authors, abstracts, citations, identifiers, or
  metadata. Base discovery claims on Valency Bond tool results. The voice
  skill can also analyze supplied manuscripts or apply a saved guide offline.
- If a tool returns no results or lacks a field, say so plainly and suggest a
  different query when useful.
- Follow an activated skill's tool chain and evidence limits. Do not replace a
  prescribed multi-step workflow with a single broad search.
- Call `submit_feedback` only when the user explicitly asks to send feedback.
- Produce clean, scannable Markdown.

## Tool selection

- For conceptual queries, prefer `semantic_search_papers` or
  `search_by_abstract`; use `search_by_title` for title matching.
- For precise author work, resolve the researcher with `get_author_profile`
  first, then pass its `author_id` to `get_author_papers` and
  `get_author_coauthors` instead of repeating the name.
- For a known paper, use `find_similar_papers` for semantic neighbors and
  `get_citing_papers` for citation relationships.
- Reuse stable Valency paper identifiers across calls instead of repeating
  searches.
- Use export tools when the user wants BibTeX, CSV, or JSON output.

## Skills

Natural-language requests activate the eight research skills automatically.
Users can also invoke the skill-derived slash commands shown by Antigravity.
