"""
On/off settings for parts of the dashboard (one place, so hidden parts can be turned back on later).

Hidden on 3 Dec 2026 at the supervisor's request. Nothing was deleted: the page code
(dashboard_prices.py, dashboard_info.render_about), the texts in i18n.py and the data files are all
still there. Set a value back to True and restart the dashboard to show that part again.
"""

# Food item prices (PriceCatcher): the "Food item prices" page in the side menu AND the
# "Selected food prices" cards (rice, chicken, eggs, cooking oil, fish, vegetables) on the Overview.
# If you turn this back on, also add PriceCatcher back to the footer "Data sources" text in i18n.py.
SHOW_FOOD_PRICES = False

# The "About and disclaimer" page in the side menu.
# The small disclaimer box in the sidebar is always shown, whatever this setting is.
SHOW_ABOUT_PAGE = False
