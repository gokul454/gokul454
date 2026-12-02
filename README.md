<div align="center">
  <img src="profile/cards/01-header.svg" width="100%" alt="Gokul Gangadharan profile header" />
  <br/>
  <img src="https://komarev.com/ghpvc/?username=gokul454&color=FF8A3D&style=flat-square&label=PROFILE+VIEWS" alt="Profile views" />
  <br/><br/>
  <img src="profile/cards/02-about.svg" width="100%" alt="About me chat" />
  <br/><br/>
  <img src="profile/cards/03-tech-stack.svg" width="100%" alt="Technology stack" />
  <br/><br/>
  <table><tr>
    <td width="49%"><img src="profile/cards/04-github-stats.svg" width="100%" alt="GitHub statistics" /></td>
    <td width="49%"><img src="profile/cards/05-languages.svg" width="100%" alt="Most used languages" /></td>
  </tr></table>
  <br/>
  <img src="profile/cards/06-streak.svg" width="100%" alt="Contribution streak" />
  <br/><br/>
  <img src="profile/cards/07-contribution-tetris.svg" width="100%" alt="Contribution calendar" />
  <br/><br/>
  <img src="profile/cards/08-activity.svg" width="100%" alt="Contribution activity" />
  <br/><br/>
  <img src="profile/cards/09-trophies.svg" width="100%" alt="Trophy cabinet" />
  <br/><br/>
  <img src="profile/cards/10-achievements.svg" width="100%" alt="GitHub achievements" />
  <br/><br/>
  <img src="profile/cards/11-competitive-programming.svg" width="100%" alt="Competitive programming profiles" />
  <br/><br/>
  <img src="profile/cards/12-projects.svg" width="100%" alt="Featured projects" />
  <br/><br/>
  <img src="profile/cards/13-links.svg" width="100%" alt="Contact links" />
  <br/><br/>
  <img src="profile/cards/14-footer.svg" width="100%" alt="Profile footer" />
</div>

---

### Personalise the profile

Edit `profile/config.json` before publishing:

- Replace the college study-period placeholder with your actual enrollment years.
- Add your email address and public LeetCode, CodeChef, GeeksforGeeks and HackerRank profile URLs (GitHub and LinkedIn are already populated).
- Replace the four project descriptions with verified summaries and update each repository's language/technology tags.
- Add your verified competitive-programming counts or ratings.

The initial local render is intentionally marked as **sample preview** because a GitHub Actions token is not available in this workspace. The workflow queries GitHub GraphQL for live account statistics, contribution history, repository languages and avatar data. Achievement badges are read from the public achievements page when GitHub makes them available. If a source cannot be read, the renderer uses labelled sample/fallback content instead of inventing account metrics.

### How the automation works

1. `profile/render.py` generates every SVG in `profile/cards/`.
2. The workflow runs daily, on manual dispatch, and when files under `profile/**` change.
3. The workflow passes the built-in `GITHUB_TOKEN` to the renderer and commits only changed files under `profile/cards/`.
4. Run `STATIC=1 python profile/render.py` locally for a motion-reduced static render. Omit `STATIC=1` for animated SVGs.

### Run locally

```bash
python -m pip install fonttools pillow brotli
# Optional: set GITHUB_TOKEN to a token with public profile read access.
python profile/render.py
```

The renderer fetches the Bricolage Grotesque and Fragment Mono WOFF2 files from their `@fontsource` package distributions, subsets them per card, and embeds the subsets as data URIs. It also caches Simple Icons SVG path data in `profile/icons.json` when the upstream icon files are reachable. A network-restricted local render can still be previewed, but uses system-font and icon fallbacks until the assets can be fetched.
