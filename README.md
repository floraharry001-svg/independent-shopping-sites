# Independent guides and spreadsheets

Each platform has two self-contained static sites. The guide contains an interactive checklist, a sample comparison and three articles. The 2027 spreadsheet site has an editable table, local CSV export and three different tutorials. Each article has a permanent directory and its own HTML document. Site navigation and assets stay within that site's root.

## Preview

Use Python 3.10 or newer with no additional packages.

```sh
python3 build.py --out preview
```

Open `preview/index.html` for the local directory of previews. Each `preview/archives/*.zip` contains one entire website. Local builds use reserved localhost names and block search indexing. The catalog and build inputs belong outside individual published roots.

## Build for a domain you control

```sh
python3 build.py --suffix example.com --out release
python3 build.py --suffix example.com --only kakobuy-guide --out single
```

Replace the example with the actual parent domain. The two names generated for KakoBuy would be `kakobuy-guide.example.com` and `kakobuy-spreadsheet-2027.example.com`. For exact assigned hostnames, pass `--hosts hosts.json` with a JSON object mapping site names to bare hostnames. You can also use the GitHub Actions workflow **Build independent sites**. It generates a downloadable archive and validates internal navigation, metadata, external link attributes and article lengths.

## Publish separately

Use only the contents of the matching ZIP as the document root of each assigned hostname. A build never creates a domain, reserves a project, changes DNS or submits URLs. For GitHub Pages custom domains, each published site needs its own Pages project. Use the optional `--github` switch only for confirmed custom domains and configure each project in Pages settings. Confirm that HTTPS, the homepage and all three article URLs work under that exact hostname before submitting the site's sitemap.

For content changes, edit `guides.json`. Each entry holds six articles. The first three are for the guide and the next three for the spreadsheet. Keep five columns per worksheet and three practice rows. Run the generator with a fresh output directory to repeat the checks.
