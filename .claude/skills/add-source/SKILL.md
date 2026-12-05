---
name: add-source
description: Register an external data series, data set, pretrained model, library or piece of borrowed code before the project uses it. Use before adding a dependency, downloading data, or copying code or figures from elsewhere.
---

# Add a source

The course requires a citation and a licence for everything not created in this project. Nothing external is used until it has a row in `knowledge/sources.md`.

1. Find the provider's own page for the item. Do not rely on memory for identifiers, licences or date ranges: open the page and read them.
2. Add a row to the right table in `knowledge/sources.md`.
   - **Data:** name, provider, identifier (for example the series code), frequency, first date available, how long after the period it is published, licence or terms of use, URL, date checked.
   - **Models, libraries and code:** name, author or organisation, version, licence, URL, what it is used for.
3. If the first date available is later than the project's starting date (2008), say so in the row. The series joins the analysis late.
4. If the terms of use forbid redistribution, the raw data must not be committed to the repository. Note that in the row and make sure the data path is in `.gitignore`.
5. If you could not confirm a field, write "not confirmed" in it. Do not guess.
