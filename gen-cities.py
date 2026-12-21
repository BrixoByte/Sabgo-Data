"""Regenerates data/city-profiles.json (repo root = master; Gradle syncs it
into app/src/main/assets/data on preBuild and it mirrors to sabgo-data CDN).
Adds real cities per province with DISCO mapping + English taglines.
Run: python data/gen-cities.py
"""
import json, io

PJ = "https://mtmis.excise.punjab.gov.pk"
PUNJAB_PORTALS = {
    "gas": "https://www.sngpl.com.pk/login.jsp?mdids=85",
    "echallan": "https://echallan.psca.gop.pk",
    "vehicle": PJ,
    "licence": "https://dlims.punjab.gov.pk/verify",
    "token": "https://excise.punjab.gov.pk",
}
def generic_portals(gas):
    return {
        "gas": gas,
        "echallan": "https://www.pakistan.gov.pk",
        "vehicle": "https://www.pakistan.gov.pk",
        "licence": "https://www.pakistan.gov.pk",
        "token": "https://www.pakistan.gov.pk",
    }

PROV = {
    "punjab": {"en": "Punjab", "ur": "پنجاب"},
    "sindh": {"en": "Sindh", "ur": "سندھ"},
    "kpk": {"en": "Khyber Pakhtunkhwa", "ur": "خیبر پختونخوا"},
    "balochistan": {"en": "Balochistan", "ur": "بلوچستان"},
    "ict": {"en": "Islamabad", "ur": "اسلام آباد"},
    "ajk": {"en": "Azad Kashmir", "ur": "آزاد کشمیر"},
    "gb": {"en": "Gilgit-Baltistan", "ur": "گلگت بلتستان"},
}

# id, en, ur, province, lat, lon, electricity_id, gas_id, tagline (en)
CITIES = [
    # ---- Punjab ----
    ("attock", "Attock", "اٹک", "punjab", 33.7660, 72.3609, "iesco", "sngpl", "Gateway to the North"),
    ("bahawalnagar", "Bahawalnagar", "بہاولنگر", "punjab", 29.9987, 73.2536, "mepco", "sngpl", None),
    ("bahawalpur", "Bahawalpur", "بہاولپور", "punjab", 29.3956, 71.6836, "mepco", "sngpl", "City of Nawabs"),
    ("bhakkar", "Bhakkar", "بھکر", "punjab", 31.6254, 71.0655, "fesco", "sngpl", None),
    ("chakwal", "Chakwal", "چکوال", "punjab", 32.9328, 72.8630, "iesco", "sngpl", "Land of Kallar Kahar"),
    ("chiniot", "Chiniot", "چنیوٹ", "punjab", 31.7200, 72.9789, "fesco", "sngpl", "City of Woodwork"),
    ("dg-khan", "Dera Ghazi Khan", "ڈیرہ غازی خان", "punjab", 30.0561, 70.6348, "mepco", "sngpl", "Gateway to Balochistan"),
    ("faisalabad", "Faisalabad", "فیصل آباد", "punjab", 31.4504, 73.1350, "fesco", "sngpl", "The Manchester of Pakistan"),
    ("gujranwala", "Gujranwala", "گوجرانوالہ", "punjab", 32.1617, 74.1883, "gepco", "sngpl", "City of Wrestlers"),
    ("gujrat", "Gujrat", "گجرات", "punjab", 32.5737, 74.0754, "gepco", "sngpl", "City of Fans"),
    ("hafizabad", "Hafizabad", "حافظ آباد", "punjab", 32.0710, 73.6880, "gepco", "sngpl", "Rice City of Pakistan"),
    ("jhang", "Jhang", "جھنگ", "punjab", 31.2681, 72.3184, "fesco", "sngpl", "Land of Heer Ranjha"),
    ("jhelum", "Jhelum", "جہلم", "punjab", 32.9340, 73.7310, "iesco", "sngpl", "City of Soldiers"),
    ("kasur", "Kasur", "قصور", "punjab", 31.1155, 74.4467, "lesco", "sngpl", "City of Bulleh Shah"),
    ("khanewal", "Khanewal", "خانیوال", "punjab", 30.3017, 71.9320, "mepco", "sngpl", None),
    ("lahore", "Lahore", "لاہور", "punjab", 31.5204, 74.3587, "lesco", "sngpl", "Heart of Pakistan"),
    ("layyah", "Layyah", "لیہ", "punjab", 30.9640, 70.9399, "mepco", "sngpl", None),
    ("lodhran", "Lodhran", "لودھراں", "punjab", 29.5405, 71.6329, "mepco", "sngpl", None),
    ("mandi-bahauddin", "Mandi Bahauddin", "منڈی بہاؤ الدین", "punjab", 32.5861, 73.4917, "gepco", "sngpl", None),
    ("mianwali", "Mianwali", "میاںوالی", "punjab", 32.5839, 71.5370, "fesco", "sngpl", None),
    ("multan", "Multan", "ملتان", "punjab", 30.1575, 71.5249, "mepco", "sngpl", "City of Saints"),
    ("murree", "Murree", "مری", "punjab", 33.9070, 73.3943, "iesco", "sngpl", "Queen of the Hills"),
    ("muzaffargarh", "Muzaffargarh", "مظفر گڑھ", "punjab", 30.0756, 71.1933, "mepco", "sngpl", None),
    ("nankana-sahib", "Nankana Sahib", "ننکانہ صاحب", "punjab", 31.4492, 73.7124, "lesco", "sngpl", "Birthplace of Guru Nanak"),
    ("narowal", "Narowal", "نارووال", "punjab", 32.1010, 74.8730, "gepco", "sngpl", None),
    ("okara", "Okara", "اوکاڑہ", "punjab", 30.8081, 73.4458, "lesco", "sngpl", "Dairy City of Pakistan"),
    ("pakpattan", "Pakpattan", "پاکپتن", "punjab", 30.3410, 73.3869, "mepco", "sngpl", "City of Baba Farid"),
    ("rahim-yar-khan", "Rahim Yar Khan", "رحیم یار خان", "punjab", 28.4202, 70.2952, "mepco", "sngpl", None),
    ("rajanpur", "Rajanpur", "راجن پور", "punjab", 29.1041, 70.3300, "mepco", "sngpl", None),
    ("rawalpindi", "Rawalpindi", "راولپنڈی", "punjab", 33.5651, 73.1569, "iesco", "sngpl", "The Garrison City"),
    ("sadiqabad", "Sadiqabad", "صادق آباد", "punjab", 28.3090, 70.1292, "mepco", "sngpl", None),
    ("sahiwal", "Sahiwal", "ساہیوال", "punjab", 30.6682, 73.1114, "mepco", "sngpl", "Home of Sahiwal Cattle"),
    ("sargodha", "Sargodha", "سرگودھا", "punjab", 32.0836, 72.6711, "fesco", "sngpl", "City of Eagles"),
    ("sheikhupura", "Sheikhupura", "شیخوپورہ", "punjab", 31.7167, 73.9850, "lesco", "sngpl", "Home of Hiran Minar"),
    ("sialkot", "Sialkot", "سیالکوٹ", "punjab", 32.4945, 74.5229, "gepco", "sngpl", "City of Iqbal"),
    ("taxila", "Taxila", "ٹیکسلا", "punjab", 33.7461, 72.8397, "iesco", "sngpl", "City of Gandhara"),
    ("toba-tek-singh", "Toba Tek Singh", "ٹوبہ ٹیک سنگھ", "punjab", 30.9712, 72.4827, "fesco", "sngpl", "City of Hockey"),
    ("vehari", "Vehari", "وہاڑی", "punjab", 30.0419, 72.3547, "mepco", "sngpl", "City of Cotton"),

    # ---- Sindh ----
    ("badin", "Badin", "بدین", "sindh", 24.6560, 68.8370, "hesco", "ssgc", None),
    ("dadu", "Dadu", "دادو", "sindh", 26.7329, 67.7763, "sepco", "ssgc", None),
    ("hyderabad", "Hyderabad", "حیدرآباد", "sindh", 25.3960, 68.3578, "hesco", "ssgc", "City of Windcatchers"),
    ("jacobabad", "Jacobabad", "جیکب آباد", "sindh", 28.2810, 68.4370, "sepco", "ssgc", None),
    ("karachi", "Karachi", "کراچی", "sindh", 24.8607, 67.0011, "", "ssgc", "City of Lights"),
    ("khairpur", "Khairpur", "خیرپور", "sindh", 27.5295, 68.7592, "sepco", "ssgc", "City of Dates"),
    ("larkana", "Larkana", "لاڑکانہ", "sindh", 27.5570, 68.2120, "sepco", "ssgc", "Land of Mohenjo-daro"),
    ("mirpurkhas", "Mirpurkhas", "میرپورخاص", "sindh", 25.5260, 69.0110, "hesco", "ssgc", "City of Mangoes"),
    ("mithi", "Mithi", "مٹھی", "sindh", 24.7440, 69.7980, "hesco", "ssgc", "Heart of Thar"),
    ("nawabshah", "Shaheed Benazirabad", "شہید بینظیرآباد", "sindh", 26.2442, 68.4100, "sepco", "ssgc", None),
    ("shikarpur", "Shikarpur", "شکارپور", "sindh", 27.9556, 68.6382, "sepco", "ssgc", None),
    ("sukkur", "Sukkur", "سکھر", "sindh", 27.7052, 68.8574, "sepco", "ssgc", "Gateway of Sindh"),
    ("thatta", "Thatta", "ٹھٹھہ", "sindh", 24.7475, 67.9234, "hesco", "ssgc", "City of Makli"),
    ("umerkot", "Umerkot", "عمرکوٹ", "sindh", 25.3616, 69.7370, "hesco", "ssgc", "Birthplace of Akbar the Great"),

    # ---- Khyber Pakhtunkhwa ----
    ("abbottabad", "Abbottabad", "ایبٹ آباد", "kpk", 34.1688, 73.2215, "hazeco", "sngpl", "City of Pines"),
    ("bannu", "Bannu", "بنوں", "kpk", 32.9889, 70.6044, "pesco", "sngpl", None),
    ("charsadda", "Charsadda", "چارسدہ", "kpk", 34.1453, 71.7308, "pesco", "sngpl", None),
    ("chitral", "Chitral", "چترال", "kpk", 35.8510, 71.7864, "pesco", "", "Jewel of the Hindu Kush"),
    ("di-khan", "Dera Ismail Khan", "ڈیرہ اسماعیل خان", "kpk", 31.8327, 70.9025, "pesco", "sngpl", None),
    ("haripur", "Haripur", "ہری پور", "kpk", 33.9946, 72.9342, "hazeco", "sngpl", None),
    ("kohat", "Kohat", "کوہاٹ", "kpk", 33.5869, 71.4414, "pesco", "sngpl", None),
    ("mansehra", "Mansehra", "مانسہرہ", "kpk", 34.3330, 73.1970, "hazeco", "sngpl", "Gateway to Kaghan Valley"),
    ("mardan", "Mardan", "مردان", "kpk", 34.1986, 72.0458, "pesco", "sngpl", None),
    ("mingora", "Mingora (Swat)", "مینگورہ (سوات)", "kpk", 34.7717, 72.3600, "pesco", "sngpl", "Switzerland of Pakistan"),
    ("nowshera", "Nowshera", "نوشہرہ", "kpk", 34.0153, 72.0188, "pesco", "sngpl", None),
    ("peshawar", "Peshawar", "پشاور", "kpk", 34.0151, 71.5249, "pesco", "sngpl", "City of Flowers"),
    ("swabi", "Swabi", "صوابی", "kpk", 34.1202, 72.4698, "pesco", "sngpl", None),
    ("timergara", "Timergara (Dir)", "تیمرگرہ (دیر)", "kpk", 35.1950, 71.8760, "pesco", "sngpl", None),

    # ---- Balochistan ----
    ("chaman", "Chaman", "چمن", "balochistan", 30.9210, 66.4597, "qesco", "ssgc", None),
    ("gwadar", "Gwadar", "گوادر", "balochistan", 25.1264, 62.3224, "qesco", "ssgc", "Gateway to CPEC"),
    ("hub", "Hub", "حب", "balochistan", 25.0390, 66.9068, "qesco", "ssgc", None),
    ("khuzdar", "Khuzdar", "خضدار", "balochistan", 27.8000, 66.6167, "qesco", "ssgc", None),
    ("quetta", "Quetta", "کوئٹہ", "balochistan", 30.1798, 66.9750, "qesco", "ssgc", "Fruit Garden of Pakistan"),
    ("sibi", "Sibi", "سبی", "balochistan", 29.5430, 67.8770, "qesco", "ssgc", None),
    ("turbat", "Turbat", "تربت", "balochistan", 25.9910, 63.0710, "qesco", "ssgc", None),
    ("zhob", "Zhob", "ژوب", "balochistan", 31.3410, 69.4480, "qesco", "ssgc", None),
    ("ziarat", "Ziarat", "زیارت", "balochistan", 30.3850, 67.7270, "qesco", "ssgc", "Land of Junipers"),

    # ---- Islamabad Capital Territory ----
    ("islamabad", "Islamabad", "اسلام آباد", "ict", 33.6844, 73.0479, "iesco", "sngpl", "The Green Capital"),

    # ---- Azad Kashmir ----
    ("mirpur", "Mirpur", "میرپور", "ajk", 33.1480, 73.7517, "", "sngpl", "Little England"),
    ("muzaffarabad", "Muzaffarabad", "مظفرآباد", "ajk", 34.3700, 73.4711, "", "sngpl", "City of Rivers"),
    ("rawalakot", "Rawalakot", "راولاکوٹ", "ajk", 33.8578, 73.7604, "", "sngpl", "Pearl Valley"),

    # ---- Gilgit-Baltistan ----
    ("gilgit", "Gilgit", "گلگت", "gb", 35.9208, 74.3144, "", "", "Gateway to the Karakoram"),
    ("hunza", "Hunza", "ہنزہ", "gb", 36.3167, 74.6500, "", "", "Mountain Paradise"),
    ("skardu", "Skardu", "اسکردو", "gb", 35.2971, 75.6337, "", "", "Gateway to K2"),
]

# Province-level fallbacks (kept from the old file; renamed to "Other …" now that
# the major cities exist as real entries). Ids are unchanged on purpose —
# saved user settings reference them.
FALLBACKS = [
    ("punjab-other", {"en": "Other Punjab cities", "ur": "پنجاب کے دیگر شہر"}, "punjab",
     31.5204, 74.3587, "", "sngpl", PUNJAB_PORTALS),
    ("sindh-other", {"en": "Other Sindh cities", "ur": "سندھ کے دیگر شہر"}, "sindh",
     24.8607, 67.0011, "hesco", "ssgc", generic_portals("https://www.ssgc.com.pk")),
    ("kpk-other", {"en": "Other KP cities", "ur": "خیبر پختونخوا کے دیگر شہر"}, "kpk",
     34.0151, 71.5249, "pesco", "sngpl", generic_portals("https://www.sngpl.com.pk")),
    ("balochistan-other", {"en": "Other Balochistan cities", "ur": "بلوچستان کے دیگر شہر"}, "balochistan",
     30.1798, 66.9750, "qesco", "ssgc", generic_portals("https://www.ssgc.com.pk")),
    ("ict-other", {"en": "Islamabad (rural & surroundings)", "ur": "اسلام آباد (دیہی اور قریبی علاقے)"}, "ict",
     33.6844, 73.0479, "iesco", "sngpl", generic_portals("https://www.sngpl.com.pk")),
    ("ajk-other", {"en": "Other Azad Kashmir cities", "ur": "آزاد کشمیر کے دیگر شہر"}, "ajk",
     34.3700, 73.4711, "", "sngpl", generic_portals("https://www.sngpl.com.pk")),
    ("gb-other", {"en": "Other Gilgit-Baltistan cities", "ur": "گلگت بلتستان کے دیگر شہر"}, "gb",
     35.9208, 74.3144, "", "", generic_portals("https://www.sngpl.com.pk")),
]

def entry(cid, name, prov, lat, lon, elec, gas, tagline, portals):
    e = {
        "id": cid,
        "name": name,
        "province": PROV[prov],
        "profile": "generic",
        "lat": lat,
        "lon": lon,
        "weather_note": None,
        "electricity_id": elec,
        "gas_id": gas,
        "portals": portals,
    }
    if tagline:
        e["tagline"] = {"en": tagline, "ur": tagline}
    return e

cities = []
for cid, en, ur, prov, lat, lon, elec, gas, tag in CITIES:
    portals = PUNJAB_PORTALS if prov == "punjab" else generic_portals(
        "https://viewbill.ssgc.com.pk" if prov in ("sindh", "balochistan") else "https://www.sngpl.com.pk/login.jsp?mdids=85"
    )
    if cid == "multan":
        # keep Multan as the only "full" profile city
        e = entry(cid, {"en": en, "ur": ur}, prov, lat, lon, elec, gas, tag, PUNJAB_PORTALS)
        e["profile"] = "full"
        cities.append(e)
        continue
    cities.append(entry(cid, {"en": en, "ur": ur}, prov, lat, lon, elec, gas, tag, portals))

for cid, name, prov, lat, lon, elec, gas, portals in FALLBACKS:
    cities.append(entry(cid, name, prov, lat, lon, elec, gas, None, portals))

out = {"schema": 1, "updated": "2026-12-18", "cities": cities}
with open("data/city-profiles.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(f"wrote {len(cities)} cities")
