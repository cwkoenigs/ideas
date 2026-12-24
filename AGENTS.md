# Working on this wiki

You write the pages, one at a time, when Clark asks. The tool only shows and checks them. Clark's own words matter more than smooth writing.

## Rules

1. **Quote blocks (`>`) are Clark's exact words, typos included.** Copy them from the conversation. Never reword, shorten, join or invent one.
2. **Never make up a reason.** If nobody recorded why, write a "Question for Clark" on the page and add it to the list in `wiki/README.md`.
3. **One home for each fact.** Link to the other page instead of repeating it.
4. Change only the pages the request touches. Don't redraft the wiki from its sources.
5. Say what happened to a source, including when it was not used.

## Pages

| Folder | Header fields | Sections |
|---|---|---|
| `wiki/ideas/` | `kind: philosophy` or `practice`, `status: draft` or `reviewed`, `sources`, `used-in` | What I believe, Where it came from, Where I used it, What changed my mind |
| `wiki/sources/` | `kind: source`, `url` or `urls`, `raised`, `led-to`, `used-in` | Why it came up, what we did with it |
| `wiki/projects/` | `kind: project`, `folder`, `repo`, `readme`, `ideas`, and `command` if it has one | One line on what it is, Overview, which ideas it uses |

`sources`, `led-to`, `ideas` and `used-in` hold page names without `.md`. A project named in `used-in` needs a page in `wiki/projects/`, however short, and its name links there. Copy the shape of a page already in the folder. Set `status: reviewed` only when Clark says the page is right.

`ideas adopt FOLDER` writes `folder`, `repo`, `readme` and the Overview section of a project page. Don't edit those by hand, and never copy a README into the wiki: the page shows it live. The list on `wiki/projects/README.md` is drawn from the pages.

The Ask Claude panel can run `ideas` and every `command` named on a project page. Add a `command` only when Clark asks.

## Each change

1. Edit the page, and its row in `wiki/README.md` if the idea, source or project is new.
2. Run `ideas check`. Compare every new quote it lists with the original message.
3. If it says a quote changed and Clark did not ask for that, put the quote back.
4. Commit that one change with a plain message.

If you change `tool/` or `install`, run `python3 tests/from_scratch.py`.
