# Contribution Streak Card

A GitHub Action that draws your contribution streak as an SVG card and saves it in your repo,
so your profile README never shows a broken image when a public stats server is down or rate-limited.

![Current streak, compact layout](examples/compact-tokyonight.svg)

![Total, current and longest streak, dark theme](examples/full-dark.svg)

These cards are the author's own, regenerated daily by this repo's workflow using the Action itself.

- **No external service:** the card is built inside your own workflow run, from the GitHub API.
- **No setup:** the workflow's built-in `GITHUB_TOKEN` is enough. No personal token, no secrets.
- **No dependencies:** one Python file using only the standard library.
- **Doesn't reset every morning:** a day with no contributions *yet* doesn't break the streak until it's over.

## Quick start

Add `.github/workflows/streak.yml` to your profile repository (the repo named after your username):

```yaml
name: Streak card

on:
  schedule:
    - cron: "0 */6 * * *" # every 6 hours
  workflow_dispatch:

permissions:
  contents: write

jobs:
  streak:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: anishkaagarwal/streak-card@v1
        with:
          output: streak.svg
      - run: |
          git config user.name github-actions
          git config user.email github-actions@github.com
          git add streak.svg
          git commit -m "Update streak card" && git push || echo "No change"
```

Run it once from the **Actions** tab (**Streak card** → **Run workflow**), then add the card to your `README.md`:

```markdown
![My contribution streak](streak.svg)
```

## Options

| Input | Default | Description |
| --- | --- | --- |
| `username` | the repository owner | GitHub login whose streak to render |
| `token` | `${{ github.token }}` | Token for the GitHub GraphQL API |
| `output` | `streak.svg` | Path of the SVG file to write |
| `theme` | `tokyonight` | `tokyonight`, `dark` or `light` |
| `layout` | `compact` | `compact` (current streak, 300×200) or `full` (total, current and longest, 600×200) |

![Full layout, light theme](examples/full-light.svg)

## How it counts

- The card reads your contribution calendar for the past year, the same counts as the graph on your profile.
- **Current streak:** consecutive days with at least one contribution, ending today. If you haven't contributed yet today, it ends yesterday instead.
- **Longest streak** and **total contributions** cover that same past year.
- Days are the calendar days GitHub's API reports. Near midnight in your own time zone, a contribution can land on a different day than you expect.

## Run it locally

```bash
STREAK_USERNAME=your-login STREAK_TOKEN=$(gh auth token) STREAK_LAYOUT=full python3 streak.py
python3 -m unittest -v test_streak
```

## License

[MIT](LICENSE)
