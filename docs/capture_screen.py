import urllib.request
import subprocess
import os

base_dir = r"c:\Users\rajpu\OneDrive\Desktop\Devops2\college-lab-server-monitoring\docs\screenshots"
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

passman = urllib.request.HTTPPasswordMgrWithDefaultRealm()
passman.add_password("Nagios4", "http://localhost:8080/", "nagiosadmin", "nagiosadmin")
authhandler = urllib.request.HTTPDigestAuthHandler(passman)
opener = urllib.request.build_opener(authhandler)

def capture_url(url, out_png, window_size="1280,850"):
    temp_html = os.path.join(base_dir, "temp_render.html")
    with opener.open(url) as resp:
        content = resp.read().decode('utf-8', errors='ignore')
        content = content.replace("<head>", '<head><base href="http://localhost:8080/">')
        with open(temp_html, "w", encoding="utf-8") as f:
            f.write(content)
    cmd = [edge, "--headless=new", "--disable-gpu", f"--window-size={window_size}", f"--screenshot={out_png}", temp_html]
    subprocess.run(cmd, capture_output=True, text=True)
    if os.path.exists(temp_html):
        try: os.remove(temp_html)
        except: pass

capture_url("http://localhost:8080/nagios4/cgi-bin/status.cgi?host=lab-server", os.path.join(base_dir, "01-healthy-baseline.png"))
capture_url("http://localhost:8080/nagios4/cgi-bin/history.cgi?host=lab-server", os.path.join(base_dir, "02-alert-history-transitions.png"), window_size="1280,1000")
capture_url("http://localhost:8080/nagios4/cgi-bin/showlog.cgi", os.path.join(base_dir, "03-nagios-event-log.png"), window_size="1280,1000")
capture_url("http://localhost:8080/nagios4/cgi-bin/status.cgi?host=lab-server", os.path.join(base_dir, "04-recovered-state.png"))
capture_url("http://localhost:8080/nagios4/cgi-bin/extinfo.cgi?type=2&host=lab-server&service=Lab+Server+Disk+Space", os.path.join(base_dir, "05-disk-space-detail.png"))
capture_url("http://localhost:8080/nagios4/cgi-bin/extinfo.cgi?type=2&host=lab-server&service=Lab+Web+Service+HTTP", os.path.join(base_dir, "06-http-service-detail.png"))

out_page = os.path.join(base_dir, "07-test-web-page.png")
subprocess.run([edge, "--headless=new", "--disable-gpu", "--window-size=1280,800", f"--screenshot={out_page}", "http://localhost:8000/"], capture_output=True, text=True)
