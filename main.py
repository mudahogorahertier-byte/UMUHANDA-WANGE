import streamlit as st
import folium
from streamlit_folium import st_folium
import osmnx as ox
import networkx as nx
import pandas as pd
from datetime import datetime
import pytz
import os
import io
import qrcode
import streamlit.components.v1 as components
from streamlit_js_eval import get_geolocation

st.set_page_config(page_title="UMUHANDA WANGE - Kigali Smart Traffic", page_icon="🚦", layout="wide")
st.markdown("<style>.block-container {padding-top: 2.2rem;}</style>", unsafe_allow_html=True)

LANG = {
    "Kinyarwanda": {
        "title": "🚦 UMUHANDA WANGE",
        "subtitle": "Sisitemu ya Geomatics isesengura Traffic Volume ikanayobora abagenzi muri Kigali",
        "btn_traffic": "📊 Reba Traffic Volume (Km/h)",
        "btn_location": "📍 Aho Ndi (My Location)",
        "btn_route": "🛣️ Shaka Inzira Nziza (Best Route)",
        "use_my_loc": "📍 Tangirira Aho Ndi (Start from My Location)",
        "vehicle_label": "🚘 Hitamo Ikinyabiziga:",
        "origin": "Aho uva (Origin):",
        "dest": "Aho ujya (Destination):",
        "calc_route": "Erekana Best Route",
        "demo_peak": "🎬 Demo Mode: Simulate Peak Hour (18:00)",
        "heavy": "UMUBYIGANO MWINSHI (Heavy Traffic)",
        "moderate": "UMUVUNDO URINGANIYE (Moderate)",
        "clear": "UMUHANDA URERA (Clear Road)",
        "speed_label": "Umuvuduko:",
        "dist_label": "Intera:",
        "time_label": "Igihe (ETA):",
        "cost_label": "Igiciro (Est.):",
        "comp_title": "⚡ Inyungu ya Best Route (Route Comparison)",
        "steps_title": "🧭 Amabwiriza y'Urugendo (Turn-by-Turn Steps)",
        "voice_btn": "🔊 Umva Ijwi Rikuyobora (Voice Alert)",
        "report_title": "⚠️ Tanga Raporo y'ibibera mu muhanda",
        "report_type": "Hitamo ikibazo:",
        "report_loc": "Agace bibereyemo:",
        "report_btn": "Ohereza Raporo ku Ikarita",
        "emergency": "🚨 Ubutabazi (RNP Traffic Police): 113 / 0788 311 115",
        "poi_toggle": "🏥 Erekana Amavuriro & Sitasiyo za Lisansi",
        "chart_title": "📈 Umuvuduko mu masaha y'umunsi (Kigali)",
        "qr_title": "📱 Fungura kuri Telefoni (Scan QR Code)"
    },
    "English": {
        "title": "🚦 UMUHANDA WANGE",
        "subtitle": "Geomatics-driven Traffic Volume Analysis & Smart Routing for Kigali",
        "btn_traffic": "📊 Check Traffic Volume (Km/h)",
        "btn_location": "📍 My Exact Location",
        "btn_route": "🛣️ Show Best Route",
        "use_my_loc": "📍 Start from My Location",
        "vehicle_label": "🚘 Select Vehicle Mode:",
        "origin": "Starting Point (Origin):",
        "dest": "Destination:",
        "calc_route": "Find Best Route",
        "demo_peak": "🎬 Demo Mode: Simulate Peak Hour (18:00)",
        "heavy": "HEAVY TRAFFIC JAM",
        "moderate": "MODERATE TRAFFIC",
        "clear": "CLEAR ROAD",
        "speed_label": "Traffic Speed:",
        "dist_label": "Distance:",
        "time_label": "Est. Time (ETA):",
        "cost_label": "Est. Cost:",
        "comp_title": "⚡ Best Route Value Comparison",
        "steps_title": "🧭 Turn-by-Turn Navigation Steps",
        "voice_btn": "🔊 Play Voice Guidance (Audio Alert)",
        "report_title": "⚠️ Report Live Road Incident",
        "report_type": "Incident Type:",
        "report_loc": "Location / Landmark:",
        "report_btn": "Publish to Map",
        "emergency": "🚨 Emergency RNP Traffic Police: 113 / 0788 311 115",
        "poi_toggle": "🏥 Show Hospitals & Fuel Stations",
        "chart_title": "📈 Hourly Traffic Speed Profile in Kigali (Km/h)",
        "qr_title": "📱 Mobile Access (Scan QR Code)"
    },
    "Français": {
        "title": "🚦 UMUHANDA WANGE",
        "subtitle": "Système Géomatique d'analyse du trafic et d'itinéraire optimal à Kigali",
        "btn_traffic": "📊 Volume de Trafic (Km/h)",
        "btn_location": "📍 Ma Position Exacte",
        "btn_route": "🛣️ Meilleur Itinéraire (Best Route)",
        "use_my_loc": "📍 Partir de Ma Position",
        "vehicle_label": "🚘 Mode de Transport :",
        "origin": "Point de départ (Origine) :",
        "dest": "Destination :",
        "calc_route": "Calculer l'itinéraire",
        "demo_peak": "🎬 Mode Démo : Simuler Heure de Pointe (18h00)",
        "heavy": "EMBOUTEILLAGE SÉVÈRE",
        "moderate": "TRAFIC MODÉRÉ",
        "clear": "ROUTE FLUIDE",
        "speed_label": "Vitesse :",
        "dist_label": "Distance :",
        "time_label": "Temps (ETA) :",
        "cost_label": "Coût est. :",
        "comp_title": "⚡ Comparaison d'Itinéraire (Gain)",
        "steps_title": "🧭 Étapes de Navigation (Turn-by-Turn)",
        "voice_btn": "🔊 Écouter le Guidage Vocal",
        "report_title": "⚠️ Signaler un incident routier",
        "report_type": "Type d'incident :",
        "report_loc": "Quartier / Repère :",
        "report_btn": "Publier sur la carte",
        "emergency": "🚨 Urgence Police Routière (RNP) : 113 / 0788 311 115",
        "poi_toggle": "🏥 Afficher Hôpitaux & Stations-service",
        "chart_title": "📈 Profil horaire de la vitesse à Kigali (Km/h)",
        "qr_title": "📱 Ouvrir sur Mobile (QR Code)"
    }
}

KIGALI_HUBS = {
    "Nyabugogo Taxi Park": (-1.9397, 30.0445),
    "Downtown / CBD (Kigali City Tower)": (-1.9441, 30.0619),
    "Muhima (Nyabugogo - CBD Link)": (-1.9445, 30.0535),
    "Kimihurura (Kigali Heights / KCC)": (-1.9532, 30.0915),
    "Gishushu (RDB)": (-1.9546, 30.0938),
    "Kacyiru (Minagri / Telecom House)": (-1.9412, 30.0888),
    "Nyarutarama (MTN Center)": (-1.9365, 30.1035),
    "Gacuriro": (-1.9245, 30.0985),
    "Kagugu": (-1.9185, 30.0865),
    "Kibagabaga (Hospital)": (-1.9325, 30.1145),
    "Kimironko Market / Bus Park": (-1.9435, 30.1264),
    "Bibare (Kimironko)": (-1.9475, 30.1155),
    "Chez Lando (Remera)": (-1.9515, 30.1045),
    "Kisimenti (Remera)": (-1.9555, 30.1085),
    "Giporoso (Remera)": (-1.9589, 30.1189),
    "Kabeza": (-1.9645, 30.1235),
    "Kanombe (Kigali Int. Airport)": (-1.9686, 30.1395),
    "Masaka": (-1.9885, 30.1685),
    "Rwandex (Industrial Area)": (-1.9595, 30.0985),
    "Sonatubes (Kicukiro)": (-1.9685, 30.1032),
    "Niboye (Kicukiro)": (-1.9765, 30.1115),
    "Kicukiro Centre": (-1.9865, 30.1018),
    "Gikondo (Magerwa)": (-1.9685, 30.0765),
    "Nyamirambo (Tapis Rouge)": (-1.9768, 30.0468),
    "Gatsata": (-1.9218, 30.0475),
    "Karuruma": (-1.9085, 30.0485)
}

@st.cache_resource
def load_kigali_network():
    graph_file = "kigali_network.graphml"
    if os.path.exists(graph_file):
        return ox.load_graphml(graph_file)
    for url in ["https://overpass-api.de", "https://kumi.systems"]:
        try:
            ox.settings.overpass_url = url
            ox.settings.timeout = 20
            G = ox.graph_from_point((-1.9536, 30.0906), dist=4500, network_type='drive')
            G = ox.add_edge_speeds(G)
            G = ox.add_edge_travel_times(G)
            ox.save_graphml(G, graph_file)
            return G
        except Exception:
            continue

    G = nx.MultiDiGraph(crs="epsg:4326")
    nodes = {
        1: (-1.9397, 30.0445, "Nyabugogo"), 2: (-1.9441, 30.0619, "Downtown / CBD"), 3: (-1.9445, 30.0535, "Muhima"),
        4: (-1.9532, 30.0915, "Kimihurura"), 5: (-1.9546, 30.0938, "Gishushu"), 6: (-1.9412, 30.0888, "Kacyiru"),
        7: (-1.9365, 30.1035, "Nyarutarama"), 8: (-1.9245, 30.0985, "Gacuriro"), 9: (-1.9185, 30.0865, "Kagugu"),
        10: (-1.9325, 30.1145, "Kibagabaga"), 11: (-1.9435, 30.1264, "Kimironko"), 12: (-1.9475, 30.1155, "Bibare"),
        13: (-1.9515, 30.1045, "Chez Lando"), 14: (-1.9555, 30.1085, "Kisimenti"), 15: (-1.9589, 30.1189, "Giporoso"),
        16: (-1.9645, 30.1235, "Kabeza"), 17: (-1.9686, 30.1395, "Kanombe"), 18: (-1.9885, 30.1685, "Masaka"),
        19: (-1.9595, 30.0985, "Rwandex"), 20: (-1.9685, 30.1032, "Sonatubes"), 21: (-1.9765, 30.1115, "Niboye"),
        22: (-1.9865, 30.1018, "Kicukiro Centre"), 23: (-1.9685, 30.0765, "Gikondo"), 24: (-1.9768, 30.0468, "Nyamirambo"),
        25: (-1.9218, 30.0475, "Gatsata"), 26: (-1.9085, 30.0485, "Karuruma")
    }
    for nid, (lat, lon, label) in nodes.items():
        G.add_node(nid, y=lat, x=lon, label=label)
    edges = [
        (1, 25, 2100, "primary"), (25, 26, 1600, "primary"), (1, 3, 1100, "primary"),
        (3, 2, 1000, "primary"), (1, 24, 4200, "primary"), (2, 24, 3800, "secondary"),
        (2, 6, 3200, "primary"), (2, 4, 3800, "primary"), (2, 23, 3100, "secondary"),
        (6, 4, 1500, "primary"), (6, 7, 1800, "secondary"), (7, 8, 1500, "secondary"),
        (8, 9, 1400, "tertiary"), (7, 10, 1400, "secondary"), (10, 11, 1800, "secondary"),
        (4, 5, 400, "primary"), (5, 13, 1300, "primary"), (5, 19, 1100, "primary"),
        (13, 12, 1400, "tertiary"), (12, 11, 1300, "tertiary"), (13, 14, 700, "primary"),
        (14, 15, 1300, "primary"), (15, 16, 900, "secondary"), (16, 17, 1900, "primary"),
        (17, 18, 4100, "primary"), (19, 20, 1200, "primary"), (19, 23, 2500, "secondary"),
        (23, 24, 3400, "secondary"), (20, 21, 1300, "secondary"), (14, 21, 2400, "tertiary"),
        (20, 22, 2100, "primary"), (21, 22, 1600, "secondary")
    ]
    for u, v, length, htype in edges:
        G.add_edge(u, v, length=length, highway=htype)
        G.add_edge(v, u, length=length, highway=htype)
    return G
kigali_tz = pytz.timezone('Africa/Kigali')
now_kigali = datetime.now(kigali_tz)
current_hour = now_kigali.hour
current_time_str = now_kigali.strftime("%H:%M:%S")

if 'show_traffic' not in st.session_state:
    st.session_state.show_traffic = True
if 'user_loc' not in st.session_state:
    st.session_state.user_loc = None
if 'route_data' not in st.session_state or (isinstance(st.session_state.route_data, dict) and 'time_saved' not in st.session_state.route_data):
    st.session_state.route_data = None
if 'incidents' not in st.session_state:
    st.session_state.incidents = [{"type": "Roadwork / Imirimo y'umuhanda", "loc": "Sonatubes (Kicukiro)", "coords": (-1.9685, 30.1032)}]

with st.sidebar:
    selected_lang = st.selectbox("🌐 Hitamo Ururimi / Language / Langue", ["Kinyarwanda", "English", "Français"])
    T = LANG[selected_lang]

    simulate_peak = st.toggle(T["demo_peak"], value=False)
    eval_hour = 18 if simulate_peak else current_hour

    def get_realtime_traffic_metrics(hour):
        if (7 <= hour <= 9) or (17 <= hour <= 20):
            return 14.5, "heavy", "red"
        elif (12 <= hour <= 14) or (16 == hour):
            return 28.0, "moderate", "orange"
        else:
            return 48.0, "clear", "green"

    base_speed_kmh, status_key, traffic_color = get_realtime_traffic_metrics(eval_hour)

    st.markdown(f"### 🕒 Kigali Live Time: `{current_time_str}`")
    st.caption("📡 Data Source: OpenStreetMap Geomatics + RNP / Live Speed Model")
    st.info(T["emergency"])
    st.divider()

    vehicle_mode = st.radio(T["vehicle_label"], ["🏍️ Moto", "🚗 Private Car", "🚌 Public Bus (Tap&Go)"], horizontal=True)
    if "Moto" in vehicle_mode:
        avg_speed_kmh = round(base_speed_kmh * 1.25, 1)
    elif "Bus" in vehicle_mode:
        avg_speed_kmh = round(base_speed_kmh * 0.85, 1)
    else:
        avg_speed_kmh = base_speed_kmh

    if st.button(T["btn_traffic"], use_container_width=True):
        st.session_state.show_traffic = True
    if st.session_state.show_traffic:
        st.metric(label=T["speed_label"], value=f"{avg_speed_kmh} Km/h")
        if status_key == "heavy":
            st.error(f"🔴 {T['heavy']}")
        elif status_key == "moderate":
            st.warning(f"🟠 {T['moderate']}")
        else:
            st.success(f"🟢 {T['clear']}")

    st.divider()
    if st.button(T["btn_location"], use_container_width=True):
        st.session_state.get_gps = True

    if st.session_state.get("get_gps", False) or st.session_state.get("start_from_gps", False):
        loc = get_geolocation()
        if loc and 'coords' in loc:
            lat, lon, acc = loc['coords']['latitude'], loc['coords']['longitude'], loc['coords'].get('accuracy', 10)
            st.session_state.user_loc = (lat, lon, acc)
            st.success(f"GPS: {lat:.5f}, {lon:.5f} (±{acc:.1f}m)")

    st.divider()
    st.subheader(T["btn_route"])
    start_from_here = st.checkbox(T["use_my_loc"], key="start_from_gps")

    if start_from_here:
        if st.session_state.user_loc:
            orig_name = "📍 My Current Location (GPS)"
            orig_coords = (st.session_state.user_loc[0], st.session_state.user_loc[1])
            st.info(f"{T['origin']} {orig_name}")
        else:
            st.warning("⏳ Tegereza GPS ibone aho uri (Allow Location in Browser)...")
            orig_name = "Niboye (Kicukiro)"
            orig_coords = KIGALI_HUBS[orig_name]
    else:
        orig_name = st.selectbox(T["origin"], list(KIGALI_HUBS.keys()), index=0)
        orig_coords = KIGALI_HUBS[orig_name]

    dest_name = st.selectbox(T["dest"], list(KIGALI_HUBS.keys()), index=10)

    if st.button(T["calc_route"], type="primary", use_container_width=True):
        if orig_name == dest_name:
            st.warning("⚠️ Hitamo ahantu hatandukanye / Select different locations.")
        else:
            with st.spinner("Calculating Optimal Route..."):
                G = load_kigali_network()
                dest_coords = KIGALI_HUBS[dest_name]
                orig_node = ox.distance.nearest_nodes(G, X=orig_coords[1], Y=orig_coords[0])
                dest_node = ox.distance.nearest_nodes(G, X=dest_coords[1], Y=dest_coords[0])

                for u, v, k, data in G.edges(keys=True, data=True):
                    htype = data.get('highway', '')
                    if isinstance(htype, list):
                        htype = htype[0]
                    if "Bus" in vehicle_mode:
                        eff_speed = avg_speed_kmh if htype in ['primary', 'secondary', 'trunk'] else 5.0
                    elif status_key == "heavy" and htype in ['primary', 'trunk']:
                        eff_speed = avg_speed_kmh * 0.65
                    else:
                        eff_speed = avg_speed_kmh * 1.2
                    data['dynamic_time'] = ((data.get('length', 100) / 1000.0) / max(eff_speed, 5.0)) * 60.0

                best_nodes = nx.shortest_path(G, orig_node, dest_node, weight='dynamic_time')
                std_nodes = nx.shortest_path(G, orig_node, dest_node, weight='length')

                best_coords = [orig_coords] + [(G.nodes[n]['y'], G.nodes[n]['x']) for n in best_nodes]
                std_coords = [orig_coords] + [(G.nodes[n]['y'], G.nodes[n]['x']) for n in std_nodes]

                dist_km = sum(G[u][v][0].get('length', 0) for u, v in zip(best_nodes[:-1], best_nodes[1:])) / 1000.0
                std_dist_km = sum(G[u][v][0].get('length', 0) for u, v in zip(std_nodes[:-1], std_nodes[1:])) / 1000.0

                eta_min = max(3, int((dist_km / avg_speed_kmh) * 60.0))
                std_speed = avg_speed_kmh * 0.65 if status_key == "heavy" else avg_speed_kmh * 0.9
                std_eta_min = max(eta_min + 2, int((std_dist_km / std_speed) * 60.0))
                time_saved = max(0, std_eta_min - eta_min)

                if "Moto" in vehicle_mode:
                    trip_cost = max(400, int(dist_km * 180))
                elif "Bus" in vehicle_mode:
                    trip_cost = 300 if dist_km < 6 else 500
                else:
                    trip_cost = int((dist_km / 12.0) * 1650)

                steps = [f"1. Tangirira kuri **{orig_name}** ({vehicle_mode})"]
                step_num = 2
                for idx in range(len(best_nodes) - 1):
                    u_n, v_n = best_nodes[idx], best_nodes[idx + 1]
                    seg_km = G[u_n][v_n][0].get('length', 0) / 1000.0
                    lbl = G.nodes[v_n].get('label', f"Junction {v_n}")
                    steps.append(f"{step_num}. Komeza ugana **{lbl}** ({seg_km:.1f} km)")
                    step_num += 1
                steps.append(f"{step_num}. Urageze kuri **{dest_name}** ✅")

                st.session_state.route_data = {
                    "best_coords": best_coords, "std_coords": std_coords,
                    "orig_name": orig_name, "dest_name": dest_name,
                    "orig_coords": orig_coords, "dest_coords": dest_coords,
                    "dist_km": dist_km, "eta_min": eta_min, "std_eta_min": std_eta_min,
                    "time_saved": time_saved, "cost_rwf": trip_cost,
                    "steps": steps, "vehicle": vehicle_mode
                }

    st.divider()
    show_pois = st.checkbox(T["poi_toggle"], value=True)

st.title(T["title"])
st.caption(T["subtitle"])

if st.session_state.route_data:
    rd = st.session_state.route_data
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(T["dist_label"], f"{rd['dist_km']:.2f} km")
    c2.metric(T["time_label"], f"{rd['eta_min']} min", delta=f"-{rd['time_saved']} min saved")
    c3.metric(T["speed_label"], f"{avg_speed_kmh} Km/h")
    c4.metric(T["cost_label"], f"{rd['cost_rwf']:,} RWF")

    comp_col, voice_col = st.columns([2.5, 1])
    with comp_col:
        st.success(f"**{T['comp_title']}:** Main Road: `{rd['std_eta_min']} min` ➔ **Best Route ({rd['vehicle']}):** `{rd['eta_min']} min` (**Wungutse iminota {rd['time_saved']}!**)")
    with voice_col:
        if st.button(T["voice_btn"], use_container_width=True):
            speech_text = f"Umuhanda wange alert. From {rd['orig_name']} to {rd['dest_name']}, distance is {rd['dist_km']:.1f} kilometers. Estimated time is {rd['eta_min']} minutes. You saved {rd['time_saved']} minutes."
            components.html(f"""
                <script>
                    window.speechSynthesis.cancel();
                    var msg = new SpeechSynthesisUtterance("{speech_text}");
                    msg.rate = 0.95;
                    window.speechSynthesis.speak(msg);
                </script>
            """, height=0)

map_center = [st.session_state.user_loc[0], st.session_state.user_loc[1]] if st.session_state.user_loc else [-1.9536, 30.0906]
m = folium.Map(location=map_center, zoom_start=13, tiles="OpenStreetMap")

for hub_name, coords in KIGALI_HUBS.items():
    folium.CircleMarker(location=coords, radius=4, color="#d32f2f", fill=True, fill_color="#d32f2f", tooltip=f"📍 {hub_name}").add_to(m)
    folium.Marker(
        location=coords,
        icon=folium.DivIcon(html=f'<div style="font-size:10px;font-weight:bold;color:#111;background:rgba(255,255,255,0.85);padding:1px 5px;border:1px solid #ccc;border-radius:4px;white-space:nowrap;">{hub_name}</div>')
    ).add_to(m)

if st.session_state.user_loc:
    u_lat, u_lon, u_acc = st.session_state.user_loc
    folium.Marker([u_lat, u_lon], popup=f"My Location (±{u_acc:.1f}m)", tooltip="📍 My Location", icon=folium.Icon(color="blue", icon="user", prefix="fa")).add_to(m)
    folium.Circle([u_lat, u_lon], radius=u_acc, color="blue", fill=True, fill_opacity=0.15).add_to(m)

if st.session_state.route_data:
    rd = st.session_state.route_data
    folium.PolyLine(rd["std_coords"], color=traffic_color, weight=6, opacity=0.65, dash_array="10", tooltip=f"Main Road ({rd['std_eta_min']} min)").add_to(m)
    folium.PolyLine(rd["best_coords"], color="#00C853", weight=8, opacity=0.95, tooltip=f"✅ Best Route ({rd['dist_km']:.2f} km | {rd['eta_min']} min)").add_to(m)
    folium.Marker(rd["orig_coords"], popup=f"Start: {rd['orig_name']}", icon=folium.Icon(color="green", icon="play")).add_to(m)
    folium.Marker(rd["dest_coords"], popup=f"End: {rd['dest_name']}", icon=folium.Icon(color="red", icon="flag")).add_to(m)

if show_pois:
    for p in [
        {"name": "King Faisal Hospital", "coords": (-1.9439, 30.0955), "icon": "plus-square", "color": "darkred"},
        {"name": "CHUK Hospital", "coords": (-1.9554, 30.0604), "icon": "plus-square", "color": "darkred"},
        {"name": "Kibagabaga Hospital", "coords": (-1.9325, 30.1145), "icon": "plus-square", "color": "darkred"},
        {"name": "SP Petrol Station (Remera)", "coords": (-1.9542, 30.1112), "icon": "tint", "color": "orange"},
        {"name": "Engen Station (Nyabugogo)", "coords": (-1.9385, 30.0462), "icon": "tint", "color": "orange"}
    ]:
        folium.Marker(p["coords"], tooltip=p["name"], icon=folium.Icon(color=p["color"], icon=p["icon"], prefix="fa")).add_to(m)

for inc in st.session_state.incidents:
    folium.Marker(inc["coords"], tooltip=f"⚠️ {inc['type']} ({inc['loc']})", icon=folium.Icon(color="black", icon="exclamation-triangle", prefix="fa")).add_to(m)

st_folium(m, width=1200, height=520)

if st.session_state.route_data:
    with st.expander(T["steps_title"], expanded=True):
        for s in st.session_state.route_data["steps"]:
            st.markdown(s)

col_left, col_mid, col_right = st.columns([1, 1.3, 0.8])
with col_left:
    st.subheader(T["report_title"])
    inc_type = st.selectbox(T["report_type"], ["Accident / Impanuka", "Heavy Jam / Ambutiyaje", "Road Closed / Umuhanda ufunze", "Flood / Amazi mu muhanda"])
    inc_hub = st.selectbox(T["report_loc"], list(KIGALI_HUBS.keys()))
    if st.button(T["report_btn"]):
        st.session_state.incidents.append({"type": inc_type, "loc": inc_hub, "coords": KIGALI_HUBS[inc_hub]})
        st.success("✅ Raporo yageze ku ikarita!")
        st.rerun()

with col_mid:
    st.subheader(T["chart_title"])
    chart_df = pd.DataFrame({"Hour": [f"{h:02d}:00" for h in range(6, 22)], "Speed (Km/h)": [45, 22, 14, 18, 38, 44, 30, 28, 35, 42, 26, 15, 13, 16, 25, 46]}).set_index("Hour")
    st.line_chart(chart_df)

with col_right:
    st.subheader(T["qr_title"])
     qr_url = st.text_input("App URL:", value="https://umuhandawangebynkwayabyte.streamlit.app/")

    qr_img = qrcode.make(qr_url)
    buf = io.BytesIO()
    qr_img.save(buf, format="PNG")
    st.image(buf.getvalue(), width=170, caption="Scan to open on Phone")
