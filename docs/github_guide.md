# GitHub and Portfolio Guide

Licensing details were checked in December 2026. Confirm them before you rely on them, because Microsoft and GitHub change their plans.

## 1. Create the repository

1. Sign in to GitHub > **New repository**.
2. Name: `sales-customer-performance-analytics`. Visibility: **Public**, so recruiters can see it.
3. Do **not** add a README or .gitignore, because the project already has them.

## 2. Upload the project

### With Git (recommended: it shows that you can use Git)

Install Git from https://git-scm.com, open a terminal in the project folder, and run:

```bash
git init
git add .
git status
```

Check the list: `.env` and `.venv` must **not** appear. Then:

```bash
git commit -m "Add sales and customer performance analytics project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/sales-customer-performance-analytics.git
git push -u origin main
```

Git asks for your name and email before the first commit. The commit history is public, so you may prefer GitHub's private `noreply` address (Settings > Emails).

### Without Git

**Add file > Upload files** in the browser. Do not upload `.venv` or `.env`: the browser upload ignores `.gitignore`.

### Repository settings

- **About:** a one-line description and the topics `data-analysis`, `power-bi`, `sql`, `postgresql`, `python`, `pandas`, `dax`.
- **Profile > Customize your pins:** pin the repository.

## 3. Add dashboard screenshots

Screenshots of all six pages are already in `images/` and shown in the README. After changing the report:

1. In Power BI Desktop, set **View > Page view > Fit to page** and capture each page with Win + Shift + S.
2. Save them with the same names, `images/page_1.png` to `images/page_6.png`.
3. Commit and push.

## 4. Share the .pbix file

- The file is `powerbi/NexaTech_Sales_Analytics.pbix` (about 2.5 MB).
- GitHub warns above 50 MiB and blocks files above 100 MiB. The browser upload is limited to 25 MiB. For a larger file, use a GitHub **Release** or Git LFS.
- A `.pbix` in Import mode **contains the data**. That is fine here because the data is synthetic. Never publish one with company or customer data.
- Before sharing, check that the PostgreSQL password is not written in a query. Power BI normally keeps credentials outside the file.

## 5. Free options for showing the dashboard

| Option | Cost | Interactive | Notes |
|---|---|---|---|
| Screenshots in the README | Free | No | Works for everyone. **Do this first.** |
| `.pbix` in the repository | Free | Yes | The viewer needs Power BI Desktop (free, Windows only) |
| PDF export (File > Export) | Free | No | Good as an attachment to an application |
| Short screen recording | Free | Shows interaction | One or two minutes on LinkedIn, YouTube or your website |

**Recommended free setup:** screenshots, the `.pbix` file, and a short video.

## 6. Power BI Service: what it costs and allows

| Topic | What to know |
|---|---|
| Power BI Desktop | Free. Enough to build this project. |
| Account | The Power BI Service needs a **work or school** email. Gmail, Outlook.com and similar addresses are not accepted. |
| Free license | You can publish to *My workspace* for your own use, but you **cannot share** reports. |
| Pro or Premium Per User | Paid per user. Needed to share. Viewers normally need a paid license too, unless the content is in a Premium or Fabric F64+ capacity. |
| Publish to web | Creates a public link that anyone can open without a license. Microsoft's documentation says that creating the link needs **Pro or PPU**, and an administrator must allow it. |

**Publish to web is public.** Anyone with the link can see the report and may be able to read its underlying data. Use it only for synthetic or public data, and **never** for confidential, personal or company data. This project qualifies because all of its data is synthetic.

A university account may already include a Power BI license, but its administrator may have disabled publishing, and you may lose access after graduation. Do not make it your only copy.

Sources: [Features by license type](https://learn.microsoft.com/en-us/power-bi/fundamentals/end-user-features), [Sign-up help](https://learn.microsoft.com/en-gb/power-bi/fundamentals/service-self-service-sign-up-help), [Large files on GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).

## 7. Link it from your portfolio website

Show, in this order: a screenshot of page 1, two or three sentences about the problem and result, the tools, and links to the repository and the video. For example:

> **Sales & Customer Performance Analytics.** Analysed 25,000 synthetic orders for a fictional electronics retailer with Python, PostgreSQL and Power BI. Found that margin fell two points while sales grew, and ranked six actions by estimated profit.

If you have no website, GitHub Pages is free for public repositories, and the README also works as a project page.

## 8. Before you share the link

- [ ] The README opens with the result, and the images load
- [ ] The screenshots show the current version of the report
- [ ] No `.env`, passwords or personal data in the repository
- [ ] The text says that the company is fictional and the data synthetic
- [ ] You can explain every measure and recommendation in your own words
