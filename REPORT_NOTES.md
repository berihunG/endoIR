# EndoIR Advanced Update Notes

## Role Updates

The Admin role no longer sees the Content Provider Portal. The Content Provider role owns upload workflows, including TXT, Excel, and general file uploads. End Users focus on searching and retrieving downloadable resources.

## Account Creation Update

The Create Account feature was moved to the Settings page to feel more like modern account-management flows such as Google Account settings.

## File Upload Expansion

Content Providers can now upload:
- TXT files as searchable text
- Excel files as structured searchable records
- Any type of downloadable file such as PDF, Word, audio, video, images, or datasets

## Search Result Update

EndoIR now displays results in four Google-like categories:
- AI: summarized overview and ranked results
- Short: quick ranked results
- Forums: MVP-style discussion results
- More: full ranked results

## Evaluation Update

The evaluation process is now automatic. The user enters a query and selects Top-K. The system retrieves Top-K documents and automatically treats them as relevant candidates for MVP-level evaluation. Precision@K, Recall@K, and F1@K are displayed with a graphical bar chart.

## Database Update

The system uses SQLite database storage through `data/endoir.db`, replacing spreadsheet-style storage. The database includes `users`, `documents`, and `files` tables.


# Latest UI Update

The Settings/Create Account and About pages were moved from the sidebar into a top-right app menu to imitate modern web platforms such as Google account access. The evaluation page was also improved with clearer metric cards, a progress indicator, and a larger graphical comparison of Precision@K, Recall@K, and F1@K.


# Language Filter Update

Admin and Content Provider panels now support filtering documents by language. This allows users to quickly view Amharic, Tigrigna, Afaan Oromo, Guragegna, Wolaytgna, Soomaaligna, or Afar content separately.


# Guragegna Religious Dataset Update

The synthetic Guragegna sample was replaced with 20 real Guragegna religious PDF documents provided by the project owner. These documents strengthen the academic validity of the EndoIR MVP because the Guragegna collection now uses real source material instead of placeholder content. The documents are indexed for search and also available as downloadable resources.

The login page was also updated by removing the black rounded rectangle shape before login, creating a cleaner and less distracting interface.


# Sorted Language List Update

The supported language list was reordered in ascending alphabetical order to improve usability and consistency across search filters, upload forms, admin filters, content provider filters, and sidebar display.


# Testing Dataset and Resource Preview Update

A multilingual testing dataset was added to help evaluate and improve retrieval performance. The dataset includes representative queries across the seven supported languages and links each query to expected relevant document IDs where available. This supports more meaningful Precision@K, Recall@K, and F1@K evaluation.

Uploaded resources now support online preview when the resource type allows it. Images, text, audio, and video can be opened inside the app. PDFs and unsupported formats remain downloadable. This satisfies the requirement that some resources can be opened online while others are downloaded depending on resource availability and browser support.


# Search Results Resource Download/View Update

The separate Resources panel was removed from End User navigation. Instead, downloadable and viewable resources are now connected directly to search results, similar to a Google search experience. After a user enters a query, related resources display their file type and provide online viewing when supported, while all file types remain downloadable.


# Dynamic Count and Bulk Upload Update

The dashboard counters were improved so uploaded/downloadable file totals are read directly from the SQLite `files` table. This prevents the count from remaining fixed at older values such as 15 after additional uploads.

A new Content Provider tab called Bulk Upload was added. It supports ZIP-based folder/subfolder upload of any file type. All files are registered as downloadable resources, while text-like files are also added to the searchable document index.


# Manual Download Only Update

The resource preview and search-result resource actions were changed so files are not downloaded unless the user explicitly clicks a download button. PDF iframe/data URL preview was removed to avoid browser auto-download behavior.


# Duplicate Download Key Correction

A duplicate key error occurred when the same downloadable resource appeared more than once in search results. The correction uses unique hashed Streamlit widget keys for all preview and download buttons.


# Final Prototype UI Correction

The final code was updated to better match the EndoIR MVP prototype. The interface now uses a simple, readable dashboard structure with a clean sidebar, hero search area, quick access cards, language pills, recent searches, top languages, and recently added documents. Only the implemented 7 languages are displayed.
