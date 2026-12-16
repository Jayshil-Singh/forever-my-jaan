# Forever, My Love
1. Edit config.json in a text editor. Set anniversary to YYYY-MM-DD, or leave blank to hide the counter. Customize names, timeline, letter and messages.
2. Add JPG/PNG/WebP photos and optionally one MP3 you have permission to share into assets/. Files are displayed alphabetically.
3. Local test: `python -m pip install -r requirements.txt` then `python -m streamlit run app.py`.
4. Create a GitHub repository and upload the contents of this folder, including .streamlit and assets. At https://share.streamlit.io create an app from that repository, with app.py as the entry point. Deploy and share the app URL.
Privacy: public repositories and public apps can expose photos and messages. Use a private repository and restricted app access if available, and verify access before sharing personal content. The welcome button is not authentication.

## Separate administration portal
Deploy a second Streamlit app from the same private repository and main branch with entry point `admin.py`. Restrict access to the owner and set `ADMIN_PASSCODE` in that app's secrets. The romantic app uses `app.py` and its own `VIEWER_PASSCODE`. The admin portal exports validated config.json; replace the repository file to publish. Media uploads are managed in GitHub assets. Never commit secrets.

## V5 CMS
Persistent storage uses the existing private GitHub repository (not Supabase). In the admin app only, set CMS_GITHUB_TOKEN to a fine-grained token restricted to this repository with Contents read/write. Keep ADMIN_PASSCODE and restricted Streamlit access. Viewer needs no GitHub token. Publish validates the draft and uses the original file SHA to reject stale edits. Git history provides manual rollback; download a backup before publishing. Upload new media up to 10 MB, using unique simple filenames. Streamlit refreshes after commits; no immediate synchronization guarantee. Scheduled messages unlock by Fiji date when the viewer opens the page, not by push notification. They are not encrypted from repository administrators. Chapter visibility controls navigation, not every individual module. Run python -m compileall app.py admin.py cms.py test_cms.py and python -m unittest test_cms before production use.

## V5.1 media and section saves
Admin tabs have independent GitHub save buttons. Configure CMS_GITHUB_TOKEN in admin secrets. Media folders: assets/photos, assets/videos, assets/music, assets/voice, assets/backgrounds. Backgrounds are stored for future use; not automatically applied. Existing flat assets remain supported. Upload limit 10 MB per file, unique filenames, no overwrite. Save one tab before editing another because deployment refresh can discard unsaved changes. Backups tab downloads configuration and links history.
