# SharePoint setup

How the app uses SharePoint, what it builds by itself, and how to set up a new
SharePoint site (for example prod) so the app works there with no hand copying.

## How the app uses SharePoint

The backend talks to SharePoint through Microsoft Graph with an app registration
(client credentials, no signed-in user). It uses one site, set by
`SHAREPOINT_HOSTNAME` and `SHAREPOINT_SITE_PATH`, and that site's default document
library. Everything the app writes lives under one folder at the root of that
library: `app-files/`.

```
app-files/
  samples/                          Shared sample PDFs (see below)
  _pdf-render/                      Scratch space for HTML to PDF conversion
  <First Last 123456>/              One per faculty member (see below)
    Dossiers/                       The faculty member's current dossier
      <Review Year>/                Dossier stamped when a review starts
    Reviews/
      <Review Year>/                For example "FET Tenure 2026"
        Course observations/
        Letters/
        Comprehensive review/
        Interview synopsis/
```

Folder names come from `backend/app/lib/docs/storage_location.py`.

Each faculty member's folder is their name and a random 6-digit number, chosen the first
time the app needs it and stored in `faculty.storage_folder`. It is never rebuilt from
their name, so two people with the same name never share a folder, and a name change
keeps the folder (and its old name). Folders made before this have no number; they keep
their name unless two people shared one. On startup the app moves files out of a shared
or left-behind folder into each owner's own folder (`storage_relocation.py`).

## What builds itself

None of this has to be made by hand. On a brand new site the app creates it:

| What | When | Code |
|---|---|---|
| `app-files/` and `app-files/samples/` | Every backend start | `backend/app/lib/samples/sample_setup.py` |
| Sample PDFs in `samples/` | Every backend start, only the ones that are missing | `backend/app/lib/samples/sample_setup.py` |
| Person, dossier and review folders | The first time a file is saved there | `backend/app/lib/docs/graph_items.py` (`ensure_folders`) |
| `_pdf-render/` | The first time a PDF is rendered | `backend/app/lib/docs/file_store.py` |
| Admin edit access to `app-files/` | Every 10 minutes | `backend/app/lib/docs/admin_sharepoint_access.py` |
| Review folder access (FET team, President, and so on) | While reviews run | `backend/app/lib/docs/review_sharepoint_grant.py` |

## Shared samples

The sample buttons on dossier categories and FET review forms open PDFs kept in
`app-files/samples/`. The list of samples (id, name, file, category) is in
`SHARED_SAMPLES` in `backend/app/lib/samples/shared_samples.py`.

### Where the files come from

The PDFs are checked into the repo at `backend/app/assets/samples/`. The file names
must match the `path` values in `SHARED_SAMPLES` exactly, including upper and lower
case. Files in that folder that are not in the list are ignored.

On every start the backend:

1. Creates `app-files/samples/` if it is missing.
2. Lists what SharePoint already has there.
3. Uploads every listed sample SharePoint does not have, from
   `backend/app/assets/samples/`.

It never overwrites a file that is already in SharePoint, so an admin can replace a
sample in SharePoint and the app will keep it. To push a new version from the repo,
delete the old file in SharePoint and restart the backend.

If a sample is missing in both places, the backend logs a warning and keeps going.
If SharePoint is not configured (local dev without the Azure values), the step is
skipped. A failure never stops the backend from starting; check the log for
"Could not set up the shared samples in SharePoint".

### Who can see them

Everyone in the organization. When someone clicks a sample, the backend asks Graph
for an organization-wide view link to that file (`item_view_link` in
`backend/app/lib/docs/graph_items.py`) and redirects to it. Graph returns the same
link every time, so links do not pile up. Every view is recorded in the audit log.

If organization-wide links are turned off for the site, the backend falls back to
the file's direct address, which only works for people who already have access
(admins).

### Adding or renaming a sample

1. Add or change the entry in `SHARED_SAMPLES`.
2. Put the PDF in `backend/app/assets/samples/` with the same file name.
3. Restart the backend. The new file is uploaded on start.

## Setting up a new SharePoint site

These steps need a Microsoft 365 / SharePoint admin and an Entra ID admin (IT).
The safest way to fill in each step is to copy what the dev site and dev app
registration already have.

### 1. Create the site

1. In the SharePoint admin center, go to Sites > Active sites > Create.
2. Pick a team site or communication site with no Microsoft 365 group needed.
3. Give it a name and a URL, for example `/sites/advancement-tenure`.
4. Leave the default document library ("Documents") as it is. The app uses it.
5. Do not create any folders. The app builds `app-files/` itself.

### 2. Sharing settings for the site

In the SharePoint admin center, open the site > Settings > External file sharing
(or Sharing):

- Allow at least "Only people in your organization". The samples use
  organization-wide view links, so those links must be allowed.
- The app shares review folders with specific people by email
  (`requireSignIn`, no email invitation sent). Those people must be in the
  organization.

### 3. App registration

The backend signs in as an app, not as a user.

1. In Entra ID, create an app registration (or reuse the dev one if IT prefers one
   app for both).
2. Create a client secret and note when it expires.
3. Give it Microsoft Graph application permissions that let it read and write files
   and manage sharing on this site. Either:
   - `Sites.Selected`, then grant the app a role on just this site
     (IT does this with Graph `POST /sites/{site-id}/permissions`). The app
     changes sharing on folders, so `fullcontrol` is the safe role; check what the
     dev app was granted and match it.
   - or `Sites.ReadWrite.All` for the whole tenant (simpler, much broader).
4. An admin grants consent for the permissions.

What the app calls in Graph, for reference: look up the site and its drive, read,
upload, move and delete files, create folders, convert files to PDF, list and add
and remove item permissions (`/invite`, `/permissions`), and create sharing links
(`/createLink`).

### 4. Configuration

Set these for the environment (local `.env` for dev, the deploy secrets for prod):

| Variable | Example |
|---|---|
| `AZURE_TENANT_ID` | The tenant id from Entra ID |
| `AZURE_CLIENT_ID` | The app registration's client id |
| `AZURE_CLIENT_SECRET` | The client secret from step 3 |
| `SHAREPOINT_HOSTNAME` | `snow0.sharepoint.com` |
| `SHAREPOINT_SITE_PATH` | `/sites/advancement-tenure` |


### 5. First start

1. Deploy or restart the backend.
2. In the backend log, look for one "Uploaded sample ... to SharePoint" line per
   sample. Any "is not in SharePoint or in" warning means a PDF is missing from
   `backend/app/assets/samples/`.
3. In SharePoint, check that `app-files/samples/` exists and has every PDF.
4. Within 10 minutes, admins should have edit access to `app-files/`.
5. Sign in as a non-admin faculty member and open a sample. It should open in
   SharePoint.
