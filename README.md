# EndoIR SQLite Advanced Project

This version includes the requested updates.

## Updates Implemented

1. Admin role no longer sees Content Provider Portal.
2. Create Account moved to the Settings page, similar to Google account management.
3. Content Provider can upload Excel data.
4. Content Provider can upload any file type, including documents, audio, and video.
5. Search results are organized into Google-like tabs:
   - AI
   - Short
   - Forums
   - More
6. Evaluation is automatic:
   - User enters only a query.
   - User chooses Top-K.
   - System automatically uses Top-K retrieved documents as relevant candidates.
   - System displays Precision@K, Recall@K, and F1@K with a bar chart.
7. SQLite database is used instead of Excel/CSV-style storage:
   - `data/endoir.db`
   - tables: `users`, `documents`, `files`

## Demo Accounts

| Role | Username | Password |
|---|---|---|
| Admin | admin | admin123 |
| Content Provider | provider | provider123 |
| End User | enduser | end123 |

## Run

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## Notes

Excel upload expects columns such as `title`, `language`, `category`, and `content`. If some columns are missing, the system attempts to infer the searchable content from available cells.


## Latest UI Update

- Settings and About are removed from the left sidebar.
- A top-right six-dot style menu now provides:
  - Create Account
  - About
- Evaluation metrics are more visible using:
  - large metric cards,
  - progress indicator,
  - larger bar chart.


## Language Filter Update

- Admin Panel now includes document language filtering.
- Content Provider Portal now includes document language filtering.


## Guragegna Real Religious Dataset Update

- Removed the previous synthetic Guragegna demo content.
- Added 20 real uploaded Guragegna religious PDF documents.
- Each PDF is indexed as a searchable Guragegna Religious document.
- Each PDF is also stored as a downloadable file in the uploads folder.
- Removed the black rounded login box for a cleaner login page.


## Sorted Language List Update

All language dropdowns, filters, and sidebar language lists are now sorted in ascending alphabetical order:

1. Afar
2. Afaan Oromo
3. Amharic
4. Guragegna
5. Soomaaligna
6. Tigrigna
7. Wolaytgna


## Testing Dataset and Resource Preview Update

1. Added a built-in testing dataset for retrieval evaluation:
   - `data/testing_dataset.csv`
   - SQLite table: `test_queries`
   - Covers all supported languages: Afar, Afaan Oromo, Amharic, Guragegna, Soomaaligna, Tigrigna, and Wolaytgna.

2. Improved Evaluation page:
   - Single Query evaluation
   - Testing Dataset by Language
   - Full Testing Dataset evaluation
   - Average Precision@K, Recall@K, and F1@K with graphical display.

3. Improved uploaded resource handling:
   - Supported files can be opened online when preview is available.
   - All files remain downloadable.
   - Images, audio, video, and text can be previewed in the app.
   - PDFs and unsupported files remain downloadable.
   - Added Resources page for End Users, Admins, and Content Providers.


## Search Results Resource Download/View Update

- Removed the standalone Resources panel from End User navigation.
- Resources now appear after the user searches a query.
- Search results can show related file types such as PDF, TXT, image, audio, and video.
- Supported resources can be opened/read online.
- Any resource type can be downloaded from the search result area.


## Dynamic Downloadable File Count and Bulk Upload Update

This version fixes the downloadable file/document count so it is calculated dynamically from the SQLite `files` table instead of showing a fixed or stale number.

### Content Provider Portal Tabs

The Content Provider Portal now contains:

1. Submit Single Document
2. Upload TXT File
3. Upload Excel Data
4. Upload Any File
5. Bulk Upload
6. Submitted Documents
7. Downloadable Files

### Bulk Upload

Because browser apps cannot directly read a local folder path for security reasons, the recommended bulk upload method is to upload a ZIP file that contains folders and subfolders. EndoIR extracts the ZIP recursively and registers every contained file as downloadable. TXT, CSV, and MD files are also indexed as searchable documents.

There is also an optional local-folder TXT import tool for local PC runs only.


## Manual Download Only Update

Files no longer trigger automatic browser download behavior. PDF inline/base64 preview was disabled because some browsers may treat embedded PDF data URLs as downloadable content. Users now download files only by clicking the explicit manual download button.


## Streamlit Duplicate Key Fix

Search-result download buttons now use globally unique hashed widget keys based on result rank, document ID, title, file ID, filename, and file path. This prevents `StreamlitDuplicateElementKey` errors when the same downloadable file appears under multiple search result tabs or repeated result sections.


## Final Prototype UI Update

The Streamlit interface was updated to follow the approved EndoIR prototype style:
- Clean left navigation sidebar
- EndoIR logo and tagline
- Main hero search panel
- 7 supported languages only
- Quick Access cards
- Recent Searches panel
- Top Languages panel
- Recently Added Documents panel
- Role-based sidebar profile card
- Search page redesigned to match the prototype search experience
