<p align="center">
  <a href="https://valency.io">
    <img
      src="./docs/assets/horizontal_solid_cyan_valency.svg"
      alt="Valency"
      width="420"
    >
  </a>
</p>

# Valency Bond Connectors

Valency Bond connects AI assistants to [Valency](https://valency.io) for
research discovery and analysis. Each provider package connects to the hosted
Valency Bond MCP server and includes eight guided workflows for researcher
profiles, field landscapes, similar papers, publication trends, collaboration
networks, reading lists, fresh collaborators, and academic writing.

To build a writing guide, try “Learn my academic voice from my first- and
second-author papers.” The `voice` skill (`valency-voice` in VS Code) uses
Valency Bond exclusively for author discovery. It follows identified paper
links for full text. A denied search stops discovery. You can also specify
a fixed set of files or an export for offline analysis.
It saves a reusable `VOICE.md` when the host can write files. With Python 3.9+
it also measures how sentence lengths follow one another and records up to
100 idioms and 100 uncommon words after review. Try “Use my VOICE.md to
revise this discussion without changing the claims.”

Authentication is handled through your agent's browser-based sign-in flow. The
packages do not require a client secret, bearer token, or manually configured
authorization header.

## Install

### VS Code

Install **[Valency](https://marketplace.visualstudio.com/items?itemName=valencyio.valency)**
from the Extensions view (search "Valency") or from the command line:

```bash
code --install-extension valencyio.valency
```

The extension registers the Valency Bond MCP server and all eight skills.
There is nothing to configure. After installing, choose **Sign in** in the
notification (or run **Valency: Sign in** from the Command Palette) and
complete the browser sign-in when it opens. Requires VS Code 1.109 or later.

### Claude Code

```bash
claude plugin marketplace add valency-oss/valency-connectors --scope user &&
  claude plugin install valency@valency-claude-plugin --scope user &&
  claude mcp login plugin:valency:valency
```

Restart Claude Code or run `/reload-plugins` after installation.

### Codex

```bash
codex plugin marketplace add valency-oss/valency-connectors &&
  codex plugin add valency@valency &&
  codex mcp login valency
```

The plugin includes all eight skills and the Valency Bond MCP connection.
`codex mcp login valency` authorizes that connection. Users do not need to
add a separate MCP server or install a separate Valency app.

Start a new Codex session after installation so its skills and MCP tools load.

### ChatGPT

In ChatGPT desktop, add `valency-oss/valency-connectors` as a plugin marketplace,
install **Valency**, and complete the browser-based authorization flow when
prompted.

ChatGPT web cannot install directly from a repository marketplace. It requires
Valency to be distributed through the ChatGPT plugin directory or a ChatGPT
workspace.

### GitHub Copilot CLI

```bash
copilot plugin marketplace add valency-oss/valency-connectors &&
  copilot plugin install valency@valency-copilot-plugin
```

Start Copilot CLI and run `/mcp auth valency`. Valency Bond is supported in
Copilot CLI; Copilot coding agent and Copilot code review do not currently
support its remote OAuth MCP server.

### Antigravity CLI

```bash
agy plugin install https://github.com/valency-oss/valency-connectors
```

Open Antigravity's `/mcp` manager, select `valency`, and complete the browser
authorization flow.

### Grok Build

```bash
grok plugin marketplace add valency-oss/valency-connectors &&
  grok plugin install valency --trust
```

Start a new Grok session, open `/mcps`, select `valency`, and press `i` to
authenticate. `--trust` allows Grok to activate the package's remote MCP
server. The optional writing analysis runs locally with Python 3.9+ and
requires no extra packages or credentials.

### Kiro

1. Open the **Powers** panel and choose **Add Custom Power**.
2. Select **Import power from GitHub**.
3. Enter `https://github.com/valency-oss/valency-connectors` and install the Power.
4. Activate Valency and complete Kiro's browser-based authorization flow.

### Gemini CLI

For the writing workflow alone, run the following from a local checkout.

```bash
gemini skills install ./skills/voice
```

This installs the skill with its local analyzer. For discovery by researcher,
configure Valency Bond in the host. Existing guides and local papers work offline.

### Standalone writing skill

For the same `valency-voice` name across Codex, Claude Code, Gemini CLI and
Antigravity, generate the prefixed copy from this checkout with
`node scripts/sync-skills.mjs --vscode`. The resulting
`vscode/skills/valency-voice/` is a portable skill directory. Copy the whole
directory, including `scripts/`, into `~/.agents/skills/` for Codex, Gemini CLI
and Antigravity. Claude Code reads `~/.claude/skills/` and can use a symlink
to that same directory. Start a fresh session after installation.

Run the final measurement from your writing project without specifying an
output path. The analyzer creates `voices/<lastname>_<firstinitial>_<last4ofORCID>/`
and stores the full identity in `author.json`. Authors without an ORCID use
their Valency author ID or the offline suffix `noorcid`. Ask “Use my
valency-voice guide to revise this abstract. Preserve the numerical limits
and citations.” The bundled plugin version uses the short name `voice`.

### Skills-only installation

To install the eight guided workflows without the Valency Bond MCP server:

```bash
npx skills@latest add valency-oss/valency-connectors
```

Toggle **Valency Skills** to select or clear all eight workflows, or choose
individual skills. This does not configure or authenticate the MCP server.

## More information

- [Uninstall Valency Bond](./docs/uninstall.md)
- [Development and validation](./docs/development.md)
- [Repository layout](./docs/repository-layout.md)
- [MIT license](./LICENSE)

Organization-wide contribution, trademark, and security policies are
maintained in [`valency-oss/.github`](https://github.com/valency-oss/.github).
