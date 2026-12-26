"""Browser acceptance using mocked GitHub ingestion and real local API."""
import threading
import time
import httpx
import uvicorn
from playwright.sync_api import sync_playwright
from testforge.api import create_app
import testforge.api as api
from testforge.coverage_evidence import ROOT, reproduce
from testforge.inventory import inventory
from testforge.analysis import analyze
from testforge.risk import assess_risk
from testforge.evidence import save

def test_dashboard(tmp_path, monkeypatch):
    def fake(owner,repo,ref):
        analysis = analyze(ROOT)
        return {"repository":owner+"/"+repo,"commit":"a"*40,"manifest":[],
                "inventory":inventory(ROOT),"analysis":analysis,"risk":assess_risk(analysis)}
    monkeypatch.setattr(api,"snapshot",fake)
    import socket
    sock=socket.socket()
    sock.bind(("127.0.0.1",0))
    port=sock.getsockname()[1]
    server=uvicorn.Server(uvicorn.Config(create_app(tmp_path),log_level="error"))
    thread=threading.Thread(target=server.run,kwargs={"sockets":[sock]},daemon=True)
    thread.start()
    url=f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            try:
                if httpx.get(url+"/api/health",timeout=1).status_code==200: break
            except httpx.HTTPError: time.sleep(.1)
        with sync_playwright() as p:
            browser=p.chromium.launch()
            try:
                page=browser.new_page(viewport={"width":390,"height":844})
                errors=[]
                page.on("pageerror",lambda error:errors.append(str(error)))
                page.goto(url)
                page.locator("#health").filter(has_text="external execution disabled").wait_for()
                page.locator("#summary").filter(has_text="No stored evidence").wait_for()
                for name,value in (("owner","demo"),("repo","example"),("commit","main")):
                    page.locator(f'input[name="{name}"]').fill(value)
                page.get_by_role("button",name="Analyze").click()
                page.locator("#assessment-id").filter(has_text="Saved evidence:").wait_for()
                page.locator("#summary").filter(has_text="Integrity checked").wait_for()
                assert page.locator("#report").text_content().find("not_executed")>=0
                page.locator("#graph-scope").filter(has_text="Coverage unknown").wait_for()
                page.locator("#module-picker").select_option("calculator.py")
                page.locator("#incoming").get_by_role("button",name="test_existing.py").click()
                assert page.locator("#module-picker").input_value()=="test_existing.py"
                assert page.locator("#graph-detail").get_by_text("test_add · line",exact=False).count()==1
                page.locator("#outgoing").get_by_role("button",name="calculator.py").click()
                assert page.locator("#graph-detail").get_by_text("Coverage unknown",exact=True).count()==2

                measured = save(reproduce(),tmp_path)
                page.get_by_role("button",name="Refresh").click()
                page.locator("#reports").locator(f'option[value="{measured.stem}"]').wait_for(state="attached")
                page.locator("#reports").select_option(measured.stem)
                page.locator("#summary").filter(has_text="trusted fixture only").wait_for()
                page.get_by_role("button",name="Inspect report in dependency graph").click()
                page.locator("#graph-scope").filter(has_text="Measured coverage of bundled source revision only").wait_for()
                assert page.locator("#module-picker").input_value()=="calculator.py"
                assert page.locator("#graph-coverage").text_content()=="Measured lines: 3 / 6 · branches: 0 / 2"
                gap=page.locator(".function-card").filter(has_text="divide")
                assert "gap score 12" in gap.text_content()
                assert "Missing lines: 6, 7, 8" in gap.text_content()
                assert "Measured branch gap" in gap.text_content()
                assert "independent oracle required" in gap.text_content()

                # Return to the repository assessment: never transfer fixture coverage.
                page.get_by_role("button",name="Analyze").click()
                page.locator("#graph-scope").filter(has_text="Coverage unknown").wait_for()
                assert not page.get_by_text("gap score 12",exact=False).count()
                assert not errors
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                page.set_viewport_size({"width":1280,"height":800})
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            finally: browser.close()
    finally:
        server.should_exit=True
        thread.join(timeout=10)
        sock.close()
