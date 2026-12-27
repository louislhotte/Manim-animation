# What Is a Connector?

How Claude reaches the apps where your work lives. A short narrated Manim film built on
`manimx`, in the house look: a view is its title and its picture, on one flat warm page.
Nothing the narrator says is written on screen: no captions, no source lines, no subtitles.

**Runtime: 2:21** (140.6 s, measured on `media/Connector_1080p60-narrated.mp4`): eight clips stitched, a title card, six scenes, an end card. Voice: 19 lines, 264 words, 165 words a minute.

One stage carries the film, left to right, in the order a request crosses it:

    the Claude window (the conversation)  =cable=  the connector  --wire--  the app (Jira)

and one question goes from end to end: "What's blocking release 2.4?"

## What it teaches

1. **Where is the answer?** On its own, Claude only sees its conversation. The answer sits
   in Jira, which is not in it.
2. **What is a connector?** It links Claude to a server, here one run by Atlassian
   (`mcp.atlassian.com`), the company behind Jira. The two talk in MCP. The plug stops short
   of Claude's socket: nothing flows before you sign in.
3. **Who signs in?** You connect in Claude's settings and sign in on Atlassian's own page.
   Claude never sees the password; Atlassian hands Claude a token, a key that works for your
   account and only for what your account can see (another team's tickets lock). The key
   sits at Claude's end of the cable, and the plug goes in.
4. **What can it do?** With the key in place, Claude asks the server for its tools
   (`tools/list`) and gets its menu: the 41 real tools of Atlassian's connector, by product
   (Jira, Confluence, Compass, and tools shared by all of them).
5. **What happens when you ask?** Claude picks `searchJiraIssuesUsingJql` and fills in its
   two required arguments, you approve, the call and your key go to Atlassian's server,
   which runs the search as you: three tickets come back as plain text, and a blocker in
   the locked project stays out of the results. Claude answers.
6. **What else plugs in?** Most connectors work the same way: Google Drive, Slack and
   Notion plug in; one is unplugged. The window (the same conversation) does not change;
   what it can reach does.

Colour is identity: clay (the page's one accent) is the connector and what belongs to it
(its edge, its cable and plug, the key); blue is the app's side; green is what you allow;
red marks a blocker, always with Jira's blocker sign.

## What is real, and what is made up

Real:

- **The tool menu.** The 41 tool names are those the claude.ai connector "Atlassian Rovo"
  offered on 26 Dec 2026, as a Claude Code session on this machine received them
  (`facts.json`). Only their names and the input schema of `searchJiraIssuesUsingJql` were
  read; no tool was called and no Atlassian data was read. The grouping by product is the
  film's, from the names (`kit.product_of`). The connector reported that it runs on
  Atlassian's `/v1/mcp` endpoint, deprecated in favour of `/v2/mcp` (removal planned for
  1 Mar 2027); the film shows the host only, and the count may differ on the new endpoint.
- **The call's shape.** `searchJiraIssuesUsingJql` requires exactly `cloudId` ("Cloud ID
  (UUID or site URL)") and `jql`; the film fills in those two. The JQL is valid JQL
  (`Blocker` is a standard Jira priority). `tools/list` is the MCP request for a server's
  tools.
- **The facts the narration states** about connectors, from Anthropic's help page
  (quoted in `facts.json`, asserted in `connector.py`): MCP is an open standard for AI
  applications to connect to tools and data; you sign in with OAuth "without Claude ever
  seeing your actual password"; Claude "can only access tools and data that the individual
  user has access to" (unless a connector uses a shared credential such as an API key);
  Claude makes "tool approval requests" (which can be set to "Allow always", hence "It can
  ask you first"); a connector can be disconnected at any time.

Made up for the film:

- the question, the site `acme.atlassian.net`, the address `you@acme.com`, the seven
  tickets (keys, summaries, which are blockers, which project you cannot see) and Claude's
  answer, cut on screen to its number ("3 blockers");
- the look of the windows: the Claude window, the sign-in page, the tool-call block and the
  approval buttons are drawings, not screenshots of claude.ai or of Atlassian;
- the token is drawn as a key, and the connection as a cable and a plug.

Simplified on purpose:

- a remote connector is reached from Anthropic's cloud, not from your device, and the film
  does not draw that hop. The token goes to Claude's app, which sends it with every call: the
  film draws it as a key on the plug, Claude's end of the cable;
- a real session would usually first call `getAccessibleAtlassianResources` to learn the
  site's `cloudId`; the film skips that lookup and fills the site in directly;
- the Google Drive, Slack and Notion connectors are shown by name only (no host, no tool
  count): the film has no data on them, and the Google ones are not run by Google (hence
  "most connectors", and "here one run by Atlassian" rather than "usually");
- the order is the protocol's: the plug stays out until you sign in, and the menu is fetched
  after, because an OAuth-protected server like Atlassian's answers nothing without a token.

An independent review (a fresh agent given the code, the data and one frame per beat) changed
the film before release: the order of sign-in and menu, where the key sits, "never seen your
files" (false once you upload one), "usually" and "other connectors" (said as always), icons
in a result said to be plain text, a wire too short to see, a window outline crossing the
sockets, and a lock that changed nothing (a locked blocker now stays out of the results).

## The script

Every line the narrator says is `VO` in `connector.py` (numbers spelled out), written for
the ear (short sentences, contractions) and checked at import against a list of stock
phrases, dashes and question marks. The storyboard is the module's docstring.

## Scenes

`Intro · Alone · Bridge · Signin · Menu · Call · Many · Outro`, each renderable alone;
`./render.sh full` stitches them into the film.

## Render

```bash
./render.sh bridge --quick --check # layout pass + edge scan + contact sheet
./render.sh full -q h              # final 1080p60 (slow: run in background)
```

Pacing knobs: `CN_READ`, `CN_DELAY`, `CN_QUICK=1` / `--quick`, `CN_VOICE=0` (ignore the
recorded voice).

The voice: Kokoro `af_heart` at speed 0.82, local, through `tools/narration/`
(`cue_times.py`, `speak.py`, `cue_times.py` again, render, `place.py`, `listen.py`).
"Jira" is handed to the voice as "Jeera" (`narration/config.json`). No `.srt` is written.

## Sources

- Anthropic, "Get started with custom connectors using remote MCP", Claude Help Center,
  https://support.claude.com/en/articles/11175166-use-connectors-to-extend-claude-s-capabilities
  (read 26 Dec 2026): MCP, OAuth sign-in, password, per-user access, tool approval,
  disconnecting, Anthropic's cloud.
- The tool list and the input schema of `searchJiraIssuesUsingJql` of the claude.ai
  "Atlassian Rovo" connector, captured 26 Dec 2026 (`facts.json`).
- Jira's priority Blocker and its sign (a red disc crossed by a bar); JQL `fixVersion` and
  `priority` fields.
