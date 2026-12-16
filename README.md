# Forever, My Love
1. Edit config.json in a text editor. Set anniversary to YYYY-MM-DD, or leave blank to hide the counter. Customize names, timeline, letter and messages.
2. Add JPG/PNG/WebP photos and optionally one MP3 you have permission to share into assets/. Files are displayed alphabetically.
3. Local test: `python -m pip install -r requirements.txt` then `python -m streamlit run app.py`.
4. Create a GitHub repository and upload the contents of this folder, including .streamlit and assets. At https://share.streamlit.io create an app from that repository, with app.py as the entry point. Deploy and share the app URL.
Privacy: public repositories and public apps can expose photos and messages. Use a private repository and restricted app access if available, and verify access before sharing personal content. The welcome button is not authentication.

## Separate administration portal
Deploy a second Streamlit app from the same private repository and main branch with entry point `admin.py`. Restrict access to the owner and set `ADMIN_PASSCODE` in that app's secrets. The romantic app uses `app.py` and its own `VIEWER_PASSCODE`. The admin portal exports validated config.json; replace the repository file to publish. Media uploads are managed in GitHub assets. Never commit secrets.
