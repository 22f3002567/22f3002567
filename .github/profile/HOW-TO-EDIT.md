# How to change this page

Almost everything is in **`settings.json`**. On GitHub, open it, click the pencil, change it, click **Commit changes**. The page refreshes in a minute or two.

## Add, remove or reorder links

Find `"links"`. One line is one link. Any website works: LinkedIn, resume, LeetCode, portfolio, blog, YouTube, email.

```json
"links": [
  { "name": "LinkedIn", "url": "https://www.linkedin.com/in/your-name" },
  { "name": "Resume", "url": "https://drive.google.com/your-file" },
  { "name": "LeetCode", "url": "https://leetcode.com/u/your-name" },
  { "name": "Email", "url": "you@example.com" }
]
```

- Every line ends with a comma, except the last one.
- Leave `"url": ""` empty to hide a link without deleting it.

## The line about what you are looking for

Change `"status"`. Use `""` to hide it.

## Words for a project

Under `"projects"`, use the exact repository name. Every part is optional.

```json
"my-new-repo": {
  "title": "Name people see",
  "kind": "What it is, in 3 to 5 words",
  "text": "One sentence about it.",
  "strong": "Your best result.",
  "result": "One sentence that explains it.",
  "link": "https://live-site.example.com",
  "picture": "hospital"
}
```

Without this, the page uses the repository's own About text.

## Pictures

The picture is chosen from what the project is about: its title, description, topics, README and table names. To choose yourself, write one of these in `"picture"`:

`hospital` `security` `assistant` `study` `parking` `music` `theatre` `jobs` `campus` `shop` `home` `money` `algorithms` `charts` `quiz` `people` `chat` `camera` `food` `game` `map` `tasks` `code`

For your own drawing, save it as `assets/REPOSITORY-NAME.svg`.

## Proof that is not on GitHub

Add it to `"extra_proof"` with `skill`, `title` and `url`.

## Selected work and "See more projects"

Pinned repositories are in front. Every other public repository goes into "See more projects" by itself. They follow the order you wrote them in `"projects"`; repositories not written there come first, newest first.

## Keep a repository off the page

Add its name to `"hide"`. A pinned repository is always shown.

## Written by hand in README.md

The top lines about degrees, and "Results and roles". Do not delete the lines that say START and END.

## If something goes wrong

Open **Actions**. A red cross means nothing was changed. Click it and read the last line.
