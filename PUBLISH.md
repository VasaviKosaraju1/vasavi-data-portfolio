# Publish under VasaviKosaraju1

1. Unzip the download and open a terminal in the `vasavi-data-portfolio` folder.
2. Create an empty repository named `vasavi-data-portfolio` under [VasaviKosaraju1](https://github.com/VasaviKosaraju1). Choose the visibility you want. Leave the README, license, and gitignore initialization options off because the download contains those files.
3. Run the following commands using your authenticated GitHub account.

```bash
git init -b main
git add .
git status --short
git commit -m "Add four reproducible data portfolio projects"
git remote add origin https://github.com/VasaviKosaraju1/vasavi-data-portfolio.git
git push -u origin main
```

4. Open the repository's **Actions** tab to see the three workflow jobs. Link the relevant project folder from each resume once the repository is accessible to its intended readers.

To host the HTML dashboard with GitHub Pages, publish the repository first. Then create a `gh-pages` branch with the bundled `financial-kpi/demo/dashboard.html` copied to the branch root as `index.html`. In **Settings → Pages**, select **Deploy from a branch**, `gh-pages`, and `/(root)`. This step is optional. The HTML works as a local file.
