# 🪙 Zakhira

Zakat, savings and halal growth companion. Calculate with clarity. Give with confidence. Grow with barakah.
Zakhira calculates, tracks and guides. It never holds or moves user money.

## Files in this repository
- `app.py`, `requirements.txt`, `config.toml`: Streamlit website
- `zakhira_app_main.dart`, `pubspec.yaml`: Flutter app (theme, widgets, style gallery)
- `zakhira_prototype_main.dart`: small working Flutter prototype
- `STYLE_GUIDE.md`: design system and asset list

## Website
```
pip install -r requirements.txt
streamlit run app.py
```
Optional theme: create a folder named `.streamlit` and put `config.toml` inside it.
Deploy on share.streamlit.io with main file `app.py`.

## Optional artwork (makes the website look like the mockup)
Put these image files next to `app.py` (or in an `assets` folder). PNG, JPG or WEBP all work. If a file is missing, a built-in drawing is used.
- `hero_bg`: wide green banner background (mosque skyline)
- `login_art`: square illustration for the login page
- `tile_e` (net worth), `tile_g` (zakat due), `tile_s` (gold + silver), `tile_b` (saved), `tile_r` (given): small transparent PNG icons

## Ask Zakhira chatbot
The sidebar page "Ask Zakhira" answers questions about zakat, Islamic finance, inheritance and every page of the app. It runs inside the app and needs no paid service.
- `faq.json` holds all questions and answers (187 entries). Each entry has an id, category, question, keywords (English and Roman Urdu), answer, optional `answer_ur` (Roman Urdu answer), an optional `flag` (`scholar` or `invest` adds a disclaimer), optional `links` (list of `["label", "url"]`) and an optional `page` (number of the page to open: 0 Dashboard, 1 Assets, 2 Zakat and so on).
- The search understands spelling mistakes, plural forms, common Roman Urdu words and word order, and ignores off-topic questions. The "Browse and search all questions" box on the page lets users read or search every answer by category.
- To add or fix an answer, edit `faq.json` on GitHub and commit. The app redeploys automatically. When you add an entry, include several different ways people might ask it in `keywords`.
- Questions the bot could not answer are saved (without numbers or emails) in `unanswered.json`, and thumbs up/down votes in `feedback.json`. To read them, add `ADMIN_EMAIL = "your@email.com"` in the app's Secrets (Streamlit Cloud > Manage app > Settings > Secrets), log in with that email and open the Admin box at the bottom of the chat page. Optional: `SUPPORT_EMAIL` shows a contact address in the support answer. On Streamlit Cloud these log files can reset when the app restarts, so copy the list from time to time.
- Optional AI fallback (off by default): add `ANTHROPIC_API_KEY = "..."` in Secrets. When no verified answer matches, the app then asks Claude, giving it only the question and the closest FAQ entries (never your data), and labels the reply as AI-generated. It is limited to 15 AI answers per visit and costs a small amount per answer. This path has not been tested with a real key, so try it yourself before sharing the app. Never put the key in GitHub.
- All answers are general information. Please have a qualified scholar review `faq.json` before launch.

## Flutter app
```
flutter create zakhira && cd zakhira
flutter pub add google_fonts flutter_svg lottie fl_chart hijri flutter_riverpod go_router local_auth flutter_secure_storage pdf printing
```
Copy `zakhira_app_main.dart` over `lib/main.dart`, then `flutter run`. (Flutter 3.27+.)
For the small prototype instead: `flutter pub add shared_preferences crypto` and copy `zakhira_prototype_main.dart` over `lib/main.dart`.

## Disclaimer
A calculation guide, not a fatwa. Confirm the final ruling with a qualified scholar. Investing and funding tools are educational, not financial advice.
