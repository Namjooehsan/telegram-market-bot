from pathlib import Path


def test_miniapp_has_clean_category_dashboard_and_featured_ticker():
    html = (Path(__file__).resolve().parents[1] / "miniapps" / "index.html").read_text(encoding="utf-8")
    assert 'id="homeView"' in html
    assert 'id="branchGrid"' in html
    assert 'id="catalogView"' in html
    assert 'id="backHome"' in html
    assert 'id="tickerTrack"' in html
    assert "@keyframes nova-marquee" in html
    assert "function showCategory(category)" in html
    assert "function showHome()" in html


def test_miniapp_dashboard_keeps_products_out_of_home_page():
    html = (Path(__file__).resolve().parents[1] / "miniapps" / "index.html").read_text(encoding="utf-8")
    home_start = html.index('<div class="home-view" id="homeView">')
    catalog_start = html.index('<div class="catalog-view" id="catalogView"')
    assert home_start < catalog_start
    assert 'id="paidGrid"' in html[catalog_start:]



def test_announcement_banners_hide_at_the_server_supplied_expiry():
    html = (Path(__file__).resolve().parents[1] / "miniapps" / "index.html").read_text(encoding="utf-8")
    assert "var expiryTimer=null" in html
    assert "Date.parse(expiresAt)-Date.now()" in html
    assert 'showMessage(data.message||"",data.expires_at)' in html


def test_announcement_editor_appends_messages_and_has_an_explicit_clear_action():
    html = (Path(__file__).resolve().parents[1] / "miniapps" / "index.html").read_text(encoding="utf-8")
    assert "هر بار که پیام تازه‌ای ذخیره کنی" in html
    assert "پاک‌کردن همه پیام‌ها" in html
    assert 'var clear=document.createElement("button")' in html
    assert "actions.append(save,clear,close)" in html
    assert 'area.value="";' in html
