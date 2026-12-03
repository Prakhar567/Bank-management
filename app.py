import json
import random
import string
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

DB_PATH = Path(__file__).parent / "data.json"
MAX_DEPOSIT = 10000

st.set_page_config(page_title="PyBank", page_icon="🏦", layout="centered")

# ---------- Styling ----------
st.markdown(
    """
    <style>
    .hero {
        background: linear-gradient(135deg, #0f766e 0%, #1d4ed8 100%);
        padding: 1.6rem 1.8rem; border-radius: 16px; color: white; margin-bottom: 1.2rem;
    }
    .hero h1 { margin: 0; font-size: 2rem; color: white; }
    .hero p { margin: .3rem 0 0; opacity: .9; }
    .card {
        background: linear-gradient(135deg, #111827 0%, #374151 100%);
        color: white; padding: 1.4rem 1.6rem; border-radius: 16px; margin: .6rem 0 1rem;
        box-shadow: 0 6px 18px rgba(0,0,0,.25);
    }
    .card .label { font-size: .75rem; letter-spacing: .12em; opacity: .7; text-transform: uppercase; }
    .card .acc { font-size: 1.5rem; letter-spacing: .15em; font-family: monospace; margin: .2rem 0 .8rem; }
    .card .bal { font-size: 1.9rem; font-weight: 700; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- Data layer ----------
def _normalize(rec: dict) -> dict:
    """Make old records (accountNo, Phone, ...) compatible with the new keys."""
    if "accountNo" in rec:
        rec["accountno"] = rec.pop("accountNo")
    if "accountNo." in rec:
        rec["accountno"] = rec.pop("accountNo.")
    if "Phone" in rec:
        rec["phoneno"] = rec.pop("Phone")
    return rec


def load_data() -> list:
    if not DB_PATH.exists():
        DB_PATH.write_text("[]")
    try:
        return [_normalize(r) for r in json.loads(DB_PATH.read_text() or "[]")]
    except json.JSONDecodeError:
        return []


def save_data(data: list) -> None:
    DB_PATH.write_text(json.dumps(data, indent=2))


def generate_account(existing: set) -> str:
    while True:
        chars = (
            random.choices(string.digits, k=3)
            + random.choices(string.ascii_letters, k=2)
            + random.choices("!@#$%^&*", k=1)
        )
        random.shuffle(chars)
        acc = "".join(chars)
        if acc not in existing:
            return acc


def find_user(data: list, accountno: str, pin: str):
    accountno = accountno.strip()
    for u in data:
        if u["accountno"] == accountno and str(u["pin"]).zfill(4) == pin.strip():
            return u
    return None


def money(x) -> str:
    return f"₹{x:,.0f}"


THREE_HTML = r"""
<style>
  html,body{margin:0;background:transparent;overflow:hidden;font-family:sans-serif}
  #c{width:100%;height:__HEIGHT__px;cursor:grab;touch-action:pan-y}
  #c:active{cursor:grabbing}
  #hint{position:absolute;bottom:6px;width:100%;text-align:center;font-size:12px;color:#888;pointer-events:none}
</style>
<div id="c"></div><div id="hint">Drag to rotate</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const KIND = "__KIND__";
const D = __DATA__;
const el = document.getElementById('c');
let W = el.clientWidth, H = el.clientHeight;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.1, 100);
camera.position.set(0, 0, KIND === 'card' ? 7.2 : 8.5);
const renderer = new THREE.WebGLRenderer({antialias: true, alpha: true});
renderer.setSize(W, H);
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
el.appendChild(renderer.domElement);

scene.add(new THREE.AmbientLight(0xffffff, 0.75));
const dl = new THREE.DirectionalLight(0xffffff, 0.9); dl.position.set(3, 4, 5); scene.add(dl);
const pl = new THREE.PointLight(0x60a5fa, 0.7); pl.position.set(-4, -2, 3); scene.add(pl);

const obj = new THREE.Group(); scene.add(obj);

function roundedShape(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  return s;
}
function roundRectPath(ctx, x, y, w, h, r) {
  ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r);
  ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath();
}

if (KIND === 'card') {
  const CW = 3.4, CH = 2.15, CD = 0.08;

  const front = document.createElement('canvas'); front.width = 1024; front.height = 646;
  const f = front.getContext('2d');
  const g = f.createLinearGradient(0, 0, 1024, 646);
  g.addColorStop(0, '#0f766e'); g.addColorStop(1, '#1d4ed8');
  f.fillStyle = g; f.fillRect(0, 0, 1024, 646);
  f.fillStyle = 'rgba(255,255,255,0.08)';
  f.beginPath(); f.arc(900, 80, 260, 0, 7); f.fill();
  f.beginPath(); f.arc(780, 600, 200, 0, 7); f.fill();
  f.fillStyle = '#fff'; f.font = 'bold 54px sans-serif'; f.fillText('PyBank', 60, 100);
  f.fillStyle = '#facc15'; roundRectPath(f, 60, 170, 130, 100, 16); f.fill();
  f.strokeStyle = 'rgba(0,0,0,.35)'; f.lineWidth = 3;
  f.beginPath(); f.moveTo(60, 220); f.lineTo(190, 220); f.moveTo(125, 170); f.lineTo(125, 270); f.stroke();
  f.fillStyle = '#fff'; f.font = 'bold 62px monospace';
  f.fillText(String(D.accountno).split('').join(' '), 60, 380);
  f.font = '24px sans-serif'; f.fillStyle = 'rgba(255,255,255,.7)';
  f.fillText('CARD HOLDER', 60, 470); f.fillText('BALANCE', 640, 470);
  f.fillStyle = '#fff'; f.font = 'bold 44px sans-serif';
  f.fillText(String(D.name).toUpperCase().slice(0, 18), 60, 530);
  f.fillText('\u20B9' + Number(D.balance).toLocaleString('en-IN'), 640, 530);

  const back = document.createElement('canvas'); back.width = 1024; back.height = 646;
  const b = back.getContext('2d');
  b.fillStyle = '#1f2937'; b.fillRect(0, 0, 1024, 646);
  b.fillStyle = '#000'; b.fillRect(0, 80, 1024, 110);
  b.fillStyle = '#e5e7eb'; b.fillRect(60, 260, 700, 70);
  b.fillStyle = '#9ca3af'; b.font = '26px sans-serif';
  b.fillText('PyBank demo card \u2013 not a real bank', 60, 440);

  function mapTex(canvas) {
    const t = new THREE.CanvasTexture(canvas);
    t.repeat.set(1 / CW, 1 / CH); t.offset.set(0.5, 0.5);
    t.anisotropy = 4; return t;
  }
  const shape = roundedShape(CW, CH, 0.18);
  const body = new THREE.Mesh(
    new THREE.ExtrudeGeometry(shape, {depth: CD, bevelEnabled: false}),
    new THREE.MeshStandardMaterial({color: 0x111827, metalness: 0.4, roughness: 0.5}));
  body.position.z = -CD / 2; obj.add(body);

  const fm = new THREE.Mesh(new THREE.ShapeGeometry(shape), new THREE.MeshStandardMaterial({map: mapTex(front), roughness: 0.35, metalness: 0.15}));
  fm.position.z = CD / 2 + 0.002; obj.add(fm);
  const bm = new THREE.Mesh(new THREE.ShapeGeometry(shape), new THREE.MeshStandardMaterial({map: mapTex(back), roughness: 0.5}));
  bm.rotation.y = Math.PI; bm.position.z = -CD / 2 - 0.002; obj.add(bm);
} else {
  const gold = new THREE.MeshStandardMaterial({color: 0xf5b301, metalness: 0.55, roughness: 0.3, emissive: 0x3a2800});
  const tc = document.createElement('canvas'); tc.width = tc.height = 512;
  const t = tc.getContext('2d');
  t.fillStyle = '#f5b301'; t.fillRect(0, 0, 512, 512);
  t.strokeStyle = '#b45309'; t.lineWidth = 16; t.beginPath(); t.arc(256, 256, 220, 0, 7); t.stroke();
  t.fillStyle = '#92400e'; t.font = 'bold 280px sans-serif'; t.textAlign = 'center'; t.textBaseline = 'middle';
  t.fillText('\u20B9', 256, 270);
  const top = new THREE.MeshStandardMaterial({map: new THREE.CanvasTexture(tc), metalness: 0.5, roughness: 0.35});
  const geo = new THREE.CylinderGeometry(1.2, 1.2, 0.24, 64);
  for (let i = 0; i < 5; i++) {
    const c = new THREE.Mesh(geo, [gold, top, top]);
    c.position.y = -1.1 + i * 0.27; c.rotation.y = i * 0.35; obj.add(c);
  }
  const fly = new THREE.Mesh(geo, [gold, top, top]);
  fly.position.y = 1.2; fly.rotation.x = 0.4; obj.add(fly);
  obj.userData.fly = fly;
  obj.rotation.x = 0.35;
}

let drag = false, lx = 0, ly = 0, ry = 0.4, rx = obj.rotation.x;
const cv = renderer.domElement;
cv.addEventListener('pointerdown', e => { drag = true; lx = e.clientX; ly = e.clientY; });
window.addEventListener('pointerup', () => drag = false);
window.addEventListener('pointermove', e => {
  if (!drag) return;
  ry += (e.clientX - lx) * 0.01; rx += (e.clientY - ly) * 0.01;
  lx = e.clientX; ly = e.clientY;
});
window.addEventListener('resize', () => {
  W = el.clientWidth; camera.aspect = W / H; camera.updateProjectionMatrix(); renderer.setSize(W, H);
});

const clock = new THREE.Clock();
(function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  if (KIND === 'card') {
    if (!drag) { ry += (Math.sin(t * 0.8) * 0.5 - ry) * 0.02; rx += (0.08 - rx) * 0.03; }
    obj.position.y = Math.sin(t * 1.5) * 0.06;
  } else {
    if (!drag) ry += 0.012;
    obj.position.y = Math.sin(t * 1.2) * 0.12;
    obj.userData.fly.rotation.y = t * 2;
    obj.userData.fly.position.y = 1.2 + Math.sin(t * 2) * 0.1;
  }
  obj.rotation.y = ry; obj.rotation.x = rx;
  renderer.render(scene, camera);
})();
</script>
"""


def three_scene(kind: str, payload: dict | None = None, height: int = 320) -> None:
    """Render an interactive three.js scene ('card' or 'coins')."""
    safe = json.dumps(payload or {}).replace("</", "<\\/")
    html = (
        THREE_HTML.replace("__KIND__", kind)
        .replace("__HEIGHT__", str(height))
        .replace("__DATA__", safe)
    )
    components.html(html, height=height)


def account_card(user: dict) -> None:
    three_scene(
        "card",
        {"name": user["name"], "accountno": user["accountno"], "balance": user["balance"]},
        height=330,
    )


def credentials_inputs(prefix: str):
    c1, c2 = st.columns(2)
    acc = c1.text_input("Account number", key=f"{prefix}_acc", placeholder="e.g. 4a7!Bz")
    pin = c2.text_input("PIN", type="password", max_chars=4, key=f"{prefix}_pin")
    return acc, pin


# ---------- Pages ----------
def page_home(data):
    st.markdown(
        '<div class="hero"><h1>🏦 PyBank</h1>'
        "<p>A simple, friendly banking demo built with Python &amp; Streamlit.</p></div>",
        unsafe_allow_html=True,
    )
    three_scene("coins", height=300)
    c1, c2 = st.columns(2)
    c1.metric("Total accounts", len(data))
    c2.metric("Money in bank", money(sum(u["balance"] for u in data)))
    st.markdown("### What you can do")
    st.markdown(
        "- ➕ **Open** a new account\n"
        "- 💰 **Deposit** money (up to ₹10,000 at a time)\n"
        "- 💸 **Withdraw** money\n"
        "- 👤 **View** your account details\n"
        "- ✏️ **Update** your profile\n"
        "- 🗑️ **Delete** your account"
    )
    st.info("This is a demo app — please don't enter real personal or banking details.", icon="ℹ️")


def page_create(data):
    st.header("➕ Open a new account")
    with st.form("create_form", clear_on_submit=False):
        name = st.text_input("Full name")
        c1, c2 = st.columns(2)
        age = c1.number_input("Age", min_value=1, max_value=120, value=18, step=1)
        phone = c2.text_input("Contact number", max_chars=15)
        email = st.text_input("Email address")
        pin = st.text_input("Choose a 4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)

    if submitted:
        if not name.strip():
            st.error("Please enter your name.")
        elif age < 18:
            st.error("You must be at least 18 years old to open an account.")
        elif not phone.isdigit():
            st.error("Contact number should contain digits only.")
        elif "@" not in email or "." not in email:
            st.error("Please enter a valid email address.")
        elif not (pin.isdigit() and len(pin) == 4):
            st.error("PIN must be exactly 4 digits.")
        else:
            info = {
                "name": name.strip(),
                "age": int(age),
                "phoneno": int(phone),
                "email": email.strip(),
                "pin": int(pin),
                "accountno": generate_account({u["accountno"] for u in data}),
                "balance": 0,
            }
            data.append(info)
            save_data(data)
            st.success("Account created successfully! 🎉")
            st.balloons()
            account_card(info)
            st.warning("Save your account number — you'll need it along with your PIN.")


def page_deposit(data):
    st.header("💰 Deposit money")
    acc, pin = credentials_inputs("dep")
    amount = st.number_input(f"Amount (max ₹{MAX_DEPOSIT:,})", min_value=0, step=100, key="dep_amt")
    if st.button("Deposit", type="primary", use_container_width=True):
        user = find_user(data, acc, pin)
        if not user:
            st.error("Account not found or PIN is incorrect.")
        elif amount <= 0:
            st.error("Enter an amount greater than zero.")
        elif amount > MAX_DEPOSIT:
            st.error(f"Sorry, you can deposit at most ₹{MAX_DEPOSIT:,} at a time.")
        else:
            user["balance"] += int(amount)
            save_data(data)
            st.success(f"{money(amount)} deposited successfully.")
            account_card(user)


def page_withdraw(data):
    st.header("💸 Withdraw money")
    acc, pin = credentials_inputs("wd")
    amount = st.number_input("Amount", min_value=0, step=100, key="wd_amt")
    if st.button("Withdraw", type="primary", use_container_width=True):
        user = find_user(data, acc, pin)
        if not user:
            st.error("Account not found or PIN is incorrect.")
        elif amount <= 0:
            st.error("Enter an amount greater than zero.")
        elif amount > user["balance"]:
            st.error("Insufficient balance.")
        else:
            user["balance"] -= int(amount)
            save_data(data)
            st.success(f"{money(amount)} withdrawn successfully.")
            account_card(user)


def page_details(data):
    st.header("👤 Account details")
    acc, pin = credentials_inputs("show")
    if st.button("Show details", type="primary", use_container_width=True):
        user = find_user(data, acc, pin)
        if not user:
            st.error("Account not found or PIN is incorrect.")
        else:
            account_card(user)
            c1, c2 = st.columns(2)
            c1.metric("Age", user["age"])
            c2.metric("Contact", user["phoneno"])
            st.write(f"**Email:** {user['email']}")


def page_update(data):
    st.header("✏️ Update details")
    st.caption("Account number and balance can't be changed. Leave a field empty to keep it as is.")
    acc, pin = credentials_inputs("upd")
    with st.form("update_form"):
        name = st.text_input("New name")
        c1, c2 = st.columns(2)
        age = c1.text_input("New age")
        phone = c2.text_input("New contact number")
        email = st.text_input("New email")
        new_pin = st.text_input("New 4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Update", type="primary", use_container_width=True)

    if submitted:
        user = find_user(data, acc, pin)
        if not user:
            st.error("Account not found or PIN is incorrect.")
            return
        if age and not (age.isdigit() and int(age) >= 18):
            st.error("Age must be a number, 18 or above.")
        elif phone and not phone.isdigit():
            st.error("Contact number should contain digits only.")
        elif new_pin and not (new_pin.isdigit() and len(new_pin) == 4):
            st.error("PIN must be exactly 4 digits.")
        else:
            if name.strip():
                user["name"] = name.strip()
            if age:
                user["age"] = int(age)
            if phone:
                user["phoneno"] = int(phone)
            if email.strip():
                user["email"] = email.strip()
            if new_pin:
                user["pin"] = int(new_pin)
            save_data(data)
            st.success("Details updated successfully.")
            account_card(user)


def page_delete(data):
    st.header("🗑️ Delete account")
    acc, pin = credentials_inputs("del")
    confirm = st.checkbox("I understand this permanently deletes my account.")
    if st.button("Delete my account", type="primary", use_container_width=True):
        user = find_user(data, acc, pin)
        if not user:
            st.error("Account not found or PIN is incorrect.")
        elif not confirm:
            st.warning("Please tick the confirmation box first.")
        else:
            data.remove(user)
            save_data(data)
            st.success("Account deleted successfully.")


# ---------- Router ----------
PAGES = {
    "🏠 Home": page_home,
    "➕ Open account": page_create,
    "💰 Deposit": page_deposit,
    "💸 Withdraw": page_withdraw,
    "👤 My details": page_details,
    "✏️ Update details": page_update,
    "🗑️ Delete account": page_delete,
}

with st.sidebar:
    st.title("🏦 PyBank")
    choice = st.radio("Menu", list(PAGES.keys()), label_visibility="collapsed")
    st.divider()
    st.caption("Built with Python & Streamlit")

PAGES[choice](load_data())