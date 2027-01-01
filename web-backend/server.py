#!/usr/bin/env python3
"""
Kadr Photographers Platform — FastAPI + SQLite Backend
Features:
- Real SQLite persistence (users, sessions, photographers, packages, portfolio, availability, bookings, reviews, settings)
- Secure scrypt password hashing + token authentication
- Real image upload endpoint saved to ./uploads/
- Full Photographer Dashboard CRUD (profile, packages, portfolio photos, availability calendar, booking status)
- Client auth, online booking requests, double-booking prevention, live reviews & ratings
- Platform branding / accent theme / currency settings (all Arab/Middle East currencies)
- Photographers across the Arab world & Middle East (country + city, intl phones)
- Serves the static web/PWA frontend on the same origin
"""
import hashlib
import html as html_lib
import ipaddress
import time
from collections import deque
import json as json_lib
import hmac
import os
import re
import secrets
import smtplib
import sqlite3
import threading
from email.message import EmailMessage
from email.utils import formataddr, format_datetime, make_msgid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
try:
    from zoneinfo import ZoneInfo
except Exception:  # pragma: no cover
    ZoneInfo = None
from pathlib import Path
from typing import Any, List, Optional

from fastapi import Depends, FastAPI, File, Header, HTTPException, Query, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

BASE_DIR = Path(__file__).resolve().parent

# Single source of truth for the current published Android app version:
# the download redirect and the version label next to the download button
# on the website both derive from this. Bump it with each new release.
APP_VERSION = "1.0.52"


def apk_filename(version: str = APP_VERSION) -> str:
    """Release asset name for an app version.

    The APK file carries its version so downloads on the phone are
    tellable apart: kadr-app-<version>.apk for 1.0.48-1.0.50, and
    kadr-<version>.apk from 1.0.51 on (the name those releases were
    actually published with). Releases up to 1.0.47 were published as
    kadr-app-release.apk and keep that name forever.
    """
    try:
        parts = tuple(int(x) for x in version.split("."))
    except ValueError:
        return "kadr-app-release.apk"
    if parts >= (1, 0, 51):
        return f"kadr-{version}.apk"
    if parts >= (1, 0, 48):
        return f"kadr-app-{version}.apk"
    return "kadr-app-release.apk"


APP_APK_FILENAME = apk_filename()

# Kadr Cut is its own standalone Android app (separate from the Kadr app),
# published on the same GitHub Releases page under its own tag per version
# (kadr-cut-v<version>). Like the Kadr app, every version stays available
# forever from the first to the latest — old releases are never deleted —
# and the download file name carries the version next to the name
# (kadr-cut-app-1.0.0.apk). Bump CUT_APP_VERSION only after that version
# is actually published, so the download button never points at a 404.
CUT_APP_VERSION = "1.0.0"
CUT_APP_APK_FILENAME = f"kadr-cut-app-{CUT_APP_VERSION}.apk"
DB_PATH = Path(os.environ.get("KADR_DB_PATH", str(BASE_DIR / "kadr.db")))
UPLOAD_DIR = Path(os.environ.get("KADR_UPLOAD_DIR", str(BASE_DIR / "uploads")))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
# «Kadr Cut» (Kadr Cut): a separate product whose built static web
# app is served under /montage/ on this site; the Kadr app opens the same
# page. Only the built files live on the server (web-backend/montage/ by
# default, or KADR_MONTAGE_DIR); its source stays in a private repository
# and is never part of this public repo.
MONTAGE_DIR = Path(os.environ.get("KADR_MONTAGE_DIR", str(BASE_DIR / "montage")))

ALLOWED_CURRENCIES = {
    "EGP": {"code": "EGP", "symbol": "ج.م", "label": "جنيه مصري", "rate": 1.0},
    "SAR": {"code": "SAR", "symbol": "ر.س", "label": "ريال سعودي", "rate": 0.076},
    "AED": {"code": "AED", "symbol": "د.إ", "label": "درهم إماراتي", "rate": 0.074},
    "QAR": {"code": "QAR", "symbol": "ر.ق", "label": "ريال قطري", "rate": 0.077},
    "KWD": {"code": "KWD", "symbol": "د.ك", "label": "دينار كويتي", "rate": 0.0065},
    "BHD": {"code": "BHD", "symbol": "د.ب", "label": "دينار بحريني", "rate": 0.008},
    "OMR": {"code": "OMR", "symbol": "ر.ع", "label": "ريال عُماني", "rate": 0.0081},
    "YER": {"code": "YER", "symbol": "ر.ي", "label": "ريال يمني", "rate": 5.3},
    "IQD": {"code": "IQD", "symbol": "د.ع", "label": "دينار عراقي", "rate": 27.7},
    "SYP": {"code": "SYP", "symbol": "ل.س", "label": "ليرة سورية", "rate": 277.0},
    "LBP": {"code": "LBP", "symbol": "ل.ل", "label": "ليرة لبنانية", "rate": 1900.0},
    "JOD": {"code": "JOD", "symbol": "د.أ", "label": "دينار أردني", "rate": 0.015},
    "ILS": {"code": "ILS", "symbol": "شيكل", "label": "شيكل إسرائيلي", "rate": 0.068},
    "LYD": {"code": "LYD", "symbol": "د.ل", "label": "دينار ليبي", "rate": 0.11},
    "TND": {"code": "TND", "symbol": "د.ت", "label": "دينار تونسي", "rate": 0.066},
    "DZD": {"code": "DZD", "symbol": "د.ج", "label": "دينار جزائري", "rate": 2.85},
    "MAD": {"code": "MAD", "symbol": "د.م", "label": "درهم مغربي", "rate": 0.21},
    "MRU": {"code": "MRU", "symbol": "أوقية", "label": "أوقية موريتانية", "rate": 0.84},
    "SDG": {"code": "SDG", "symbol": "ج.س", "label": "جنيه سوداني", "rate": 12.8},
    "SOS": {"code": "SOS", "symbol": "شلن", "label": "شلن صومالي", "rate": 12.2},
    "DJF": {"code": "DJF", "symbol": "فرنك", "label": "فرنك جيبوتي", "rate": 3.78},
    "KMF": {"code": "KMF", "symbol": "فرنك", "label": "فرنك قمري", "rate": 9.6},
    "TRY": {"code": "TRY", "symbol": "ليرة", "label": "ليرة تركية", "rate": 0.89},
    "IRR": {"code": "IRR", "symbol": "ريال", "label": "ريال إيراني", "rate": 900.0},
    "EUR": {"code": "EUR", "symbol": "€", "label": "يورو", "rate": 0.018},
}

# Canonical country list: the 22 Arab League states plus Türkiye, Iran and
# Cyprus (Middle East). Served to clients via /api/settings and
# /api/countries; the Flutter app carries a mirror for offline forms.
# Currency rates above are approximate display conversions from the EGP
# base price (price_egp) and should be refreshed periodically.
COUNTRIES = [
    {"code": "EG", "name": "مصر", "dial_code": "20", "currency": "EGP", "cities": ["القاهرة الكبرى", "القاهرة", "الجيزة", "الإسكندرية", "المنصورة", "طنطا", "الزقازيق", "بنها", "بورسعيد", "الإسماعيلية", "أسيوط", "الأقصر", "أسوان", "الغردقة", "شرم الشيخ", "الساحل الشمالي"]},
    {"code": "SA", "name": "السعودية", "dial_code": "966", "currency": "SAR", "cities": ["الرياض", "جدة", "مكة المكرمة", "المدينة المنورة", "الدمام", "الخبر", "الطائف", "تبوك", "أبها"]},
    {"code": "AE", "name": "الإمارات", "dial_code": "971", "currency": "AED", "cities": ["دبي", "أبوظبي", "الشارقة", "عجمان", "رأس الخيمة", "الفجيرة", "العين"]},
    {"code": "QA", "name": "قطر", "dial_code": "974", "currency": "QAR", "cities": ["الدوحة", "الريان", "الوكرة", "الخور", "لوسيل"]},
    {"code": "KW", "name": "الكويت", "dial_code": "965", "currency": "KWD", "cities": ["مدينة الكويت", "حولي", "الفروانية", "الجهراء", "الأحمدي"]},
    {"code": "BH", "name": "البحرين", "dial_code": "973", "currency": "BHD", "cities": ["المنامة", "المحرق", "الرفاع", "مدينة عيسى", "سترة"]},
    {"code": "OM", "name": "عُمان", "dial_code": "968", "currency": "OMR", "cities": ["مسقط", "صلالة", "صحار", "نزوى", "عبري", "صور"]},
    {"code": "YE", "name": "اليمن", "dial_code": "967", "currency": "YER", "cities": ["صنعاء", "عدن", "تعز", "الحديدة", "إب", "المكلا"]},
    {"code": "IQ", "name": "العراق", "dial_code": "964", "currency": "IQD", "cities": ["بغداد", "البصرة", "الموصل", "أربيل", "النجف", "كربلاء", "السليمانية", "كركوك"]},
    {"code": "SY", "name": "سوريا", "dial_code": "963", "currency": "SYP", "cities": ["دمشق", "حلب", "حمص", "اللاذقية", "حماة", "طرطوس", "درعا"]},
    {"code": "LB", "name": "لبنان", "dial_code": "961", "currency": "LBP", "cities": ["بيروت", "طرابلس", "صيدا", "صور", "جونية", "زحلة"]},
    {"code": "JO", "name": "الأردن", "dial_code": "962", "currency": "JOD", "cities": ["عمّان", "إربد", "الزرقاء", "العقبة", "السلط", "مادبا"]},
    {"code": "PS", "name": "فلسطين", "dial_code": "970", "currency": "ILS", "cities": ["القدس", "رام الله", "غزة", "نابلس", "الخليل", "بيت لحم", "جنين", "أريحا"]},
    {"code": "LY", "name": "ليبيا", "dial_code": "218", "currency": "LYD", "cities": ["طرابلس", "بنغازي", "مصراتة", "الزاوية", "سبها", "طبرق"]},
    {"code": "TN", "name": "تونس", "dial_code": "216", "currency": "TND", "cities": ["تونس", "صفاقس", "سوسة", "القيروان", "بنزرت", "قابس", "المنستير"]},
    {"code": "DZ", "name": "الجزائر", "dial_code": "213", "currency": "DZD", "cities": ["الجزائر العاصمة", "وهران", "قسنطينة", "عنابة", "البليدة", "سطيف", "تلمسان"]},
    {"code": "MA", "name": "المغرب", "dial_code": "212", "currency": "MAD", "cities": ["الدار البيضاء", "الرباط", "مراكش", "أكادير", "طنجة", "فاس", "مكناس", "وجدة"]},
    {"code": "MR", "name": "موريتانيا", "dial_code": "222", "currency": "MRU", "cities": ["نواكشوط", "نواذيبو", "روصو", "كيفه", "أطار"]},
    {"code": "SD", "name": "السودان", "dial_code": "249", "currency": "SDG", "cities": ["الخرطوم", "أم درمان", "بحري", "بورتسودان", "ود مدني", "الأبيض", "كسلا"]},
    {"code": "SO", "name": "الصومال", "dial_code": "252", "currency": "SOS", "cities": ["مقديشو", "هرجيسا", "بوساسو", "غاروي", "كيسمايو"]},
    {"code": "DJ", "name": "جيبوتي", "dial_code": "253", "currency": "DJF", "cities": ["مدينة جيبوتي", "علي صبيح", "دخيل", "تجورة", "أوبوك"]},
    {"code": "KM", "name": "جزر القمر", "dial_code": "269", "currency": "KMF", "cities": ["موروني", "موتسامودو", "فومبوني", "دوموني"]},
    {"code": "TR", "name": "تركيا", "dial_code": "90", "currency": "TRY", "cities": ["إسطنبول", "أنقرة", "إزمير", "أنطاليا", "بورصة", "غازي عنتاب", "قونية", "أضنة"]},
    {"code": "IR", "name": "إيران", "dial_code": "98", "currency": "IRR", "cities": ["طهران", "مشهد", "أصفهان", "شيراز", "تبريز", "قم", "الأهواز", "كرمان"]},
    {"code": "CY", "name": "قبرص", "dial_code": "357", "currency": "EUR", "cities": ["نيقوسيا", "ليماسول", "لارنكا", "فاماغوستا", "بافوس"]},
]
AREAS_BY_CITY = {
 "EG": {
  "القاهرة": ["مدينة نصر","مصر الجديدة","التجمع الخامس","التجمع الأول","المعادي","زهراء المعادي","حلوان","شبرا","روض الفرج","الزيتون","عين شمس","المطرية","المرج","السلام","النزهة","الوايلي","باب الشعرية","الجمالية","الدرب الأحمر","السيدة زينب","مصر القديمة","الخليفة","المقطم","البساتين","دار السلام","حدائق القبة","الشرابية","الزاوية الحمراء","وسط البلد","جاردن سيتي","الزمالك","المنيل","القاهرة الجديدة","العاصمة الإدارية","بدر","الشروق","مدينتي","الرحاب"],
  "الجيزة": ["المهندسين","الدقي","العجوزة","إمبابة","بولاق الدكرور","الهرم","فيصل","حدائق الأهرام","الشيخ زايد","6 أكتوبر","العمرانية","الطالبية","الوراق","أوسيم","كرداسة","البدرشين","العياط","الصف","أطفيح","منشأة القناطر"],
  "الإسكندرية": ["سموحة","سيدي جابر","محرم بك","المنتزه","العصافرة","ميامي","سيدي بشر","لوران","جليم","ستانلي","رشدي","كليوباترا","سبورتنج","الإبراهيمية","الشاطبي","الأزاريطة","محطة الرمل","المنشية","بحري","الأنفوشي","القباري","العجمي","الهانوفيل","برج العرب","أبو قير","المندرة","فلمنج","باكوس","الحضرة"],
  "المنصورة": ["حي الجامعة","توريل","المختلط","جديلة","قولنجيل","الجلاء","شارع قناة السويس","ميت حدر","سندوب","الدراسات"],
  "طنطا": ["حي أول طنطا","حي ثان طنطا","الاستاد","الجلاء","سبرباي","العجيزي","سيجر","كفر عصام"],
  "الزقازيق": ["القومية","المنتزه","الحسينية","الزراعة","الجامعة","الإشارة","كفر الزقازيق","شيبة"],
  "بنها": ["وسط بنها","الفلل","كفر الجزار","بطا","عزبة السوق","المنشية"],
  "بورسعيد": ["حي الشرق","حي العرب","حي المناخ","حي الضواحي","حي الزهور","بورفؤاد"],
  "الإسماعيلية": ["حي أول","حي ثان","حي ثالث","الشيخ زايد","الجامعة القديمة","التل الكبير","فايد","القنطرة"],
  "أسيوط": ["حي شرق","حي غرب","الوليدية","الأربعين","سيتي","الجمهورية","أسيوط الجديدة"],
  "الأقصر": ["وسط الأقصر","الكرنك","العوامية","البياضية","أرمنت","إسنا","القرنة"],
  "أسوان": ["وسط أسوان","كورنيش النيل","الصداقة","السيل","المحمودية","إدفو","كوم أمبو","دراو"],
  "الغردقة": ["الدهار","السقالة","الممشى السياحي","الأحياء","الجونة","سهل حشيش","مكادي"],
  "شرم الشيخ": ["نعمة باي","خليج القرش","الهضبة","نبق","السوق القديم","رأس نصراني"],
  "الساحل الشمالي": ["مارينا","العلمين الجديدة","سيدي عبد الرحمن","مراسي","أمواج","هاسيندا","سيدي كرير","الكيلو 21"],
 },
 "SA": {"الرياض":["الملز","العليا","النرجس","الياسمين","حطين","الروضة","الشفا","لبن","البديعة","النسيم"],"جدة":["الروضة","السلامة","الحمراء","الصفا","أبحر الشمالية","أبحر الجنوبية","البلد","الفيصلية"],"مكة المكرمة":["العزيزية","الشوقية","العوالي","الزاهر","الششة"],"المدينة المنورة":["العوالي","قرباء","العزيزية","بني حارثة"],"الدمام":["الشاطئ","الفيصلية","الجلوية","العنود"],"الخبر":["العقربية","الراكة","الثقبة","الكورنيش"]},
 "AE": {"دبي":["ديرة","بر دبي","جميرا","البرشاء","مارينا دبي","الخليج التجاري","القصيص","المحيصنة","جبل علي","الورقاء"],"أبوظبي":["الكورنيش","الخالدية","المصفح","بني ياس","جزيرة الريم","جزيرة ياس"],"الشارقة":["المجاز","الخان","القاسمية","مويلح","النهدة"],"العين":["المركزية","الجيمي","المقام","الهيلي"]},
 "QA": {"الدوحة":["الخليج الغربي","اللؤلؤة","مشيرب","السد","الوعب","الغرافة"],"الريان":["الريان الجديد","معيذر","الغرافة"],"لوسيل":["المارينا","فوكس هيلز"]},
 "KW": {"مدينة الكويت":["شرق","القبلة","المرقاب","الدسمة","الشويخ"],"حولي":["السالمية","الجابرية","مشرف","بيان"],"الفروانية":["خيطان","العارضية","الرقعي"]},
 "BH": {"المنامة":["الجفير","العدلية","الحورة","القضيبية"],"المحرق":["الحد","عراد","قلالي"],"الرفاع":["الرفاع الشرقي","الرفاع الغربي","البحير"]},
 "OM": {"مسقط":["الخوير","الغبرة","بوشر","السيب","مطرح","العامرات"],"صلالة":["الدهاريز","الحافة","عوقد"]},
 "YE": {"صنعاء":["حدة","السبعين","التحرير","شعوب"],"عدن":["كريتر","المعلا","التواهي","المنصورة","خور مكسر"]},
 "IQ": {"بغداد":["الكرادة","المنصور","الأعظمية","الكاظمية","زيونة","الدورة","الشعب"],"البصرة":["العشار","الجبيلة","المعقل"],"أربيل":["عينكاوة","القلعة","شورش"],"الموصل":["الجانب الأيمن","الجانب الأيسر","الجامعة"]},
 "SY": {"دمشق":["المزة","الشعلان","المالكي","جرمانا","برزة","القابون"],"حلب":["الفرقان","حلب الجديدة","الجميلية","السريان"],"اللاذقية":["المشروع","الكورنيش","الصليبة"]},
 "LB": {"بيروت":["الحمراء","الأشرفية","الجميرة","راس بيروت","المزرعة"],"طرابلس":["الميناء","أبو سمراء","التبانة"],"صيدا":["الهلالية","عبرا"],"جونية":["ساحل علما","غزير","حريصا"]},
 "JO": {"عمّان":["عبدون","الجبيهة","تلاع العلي","خلدا","الصويفية","ماركا","طبربور","الشميساني"],"إربد":["الحي الشرقي","الحي الجنوبي","إيدون"],"الزرقاء":["الزرقاء الجديدة","الرصيفة","الهاشمية"]},
 "PS": {"القدس":["البلدة القديمة","الشيخ جراح","بيت حنينا","شعفاط"],"رام الله":["الماصيون","الطيرة","البالوع"],"غزة":["الرمال","الشجاعية","تل الهوا","النصر"],"نابلس":["رفيديا","المخفية"],"الخليل":["عين سارة","الحرس"]},
 "LY": {"طرابلس":["حي الأندلس","سوق الجمعة","عين زارة","تاجوراء","جنزور"],"بنغازي":["البركة","السلماني","الفويهات","الكويفية"],"مصراتة":["وسط مصراتة","قصر أحمد"]},
 "TN": {"تونس":["المنزه","لافاييت","باب البحر","المرسى","قرطاج"],"صفاقس":["وسط صفاقس","ساقية الزيت","طريق تونس"],"سوسة":["خزامة","سهلول","القلعة الكبرى"]},
 "DZ": {"الجزائر العاصمة":["باب الزوار","حيدرة","الشراقة","درارية","القصبة"],"وهران":["وسط وهران","السانية","بئر الجير"],"قسنطينة":["وسط قسنطينة","الخروب","علي منجلي"]},
 "MA": {"الدار البيضاء":["المعاريف","عين الذئاب","أنفا","الحي المحمدي","سيدي البرنوصي"],"الرباط":["أكدال","السويسي","حسان","يعقوب المنصور"],"مراكش":["جيليز","المدينة القديمة","المحاميد"],"طنجة":["وسط طنجة","مالاباطا","بني مكادة"],"أكادير":["حي السلام","فونتي","الداخلة"]},
 "MR": {"نواكشوط":["تفرغ زينة","لكصر","السبخة","عرفات"],"نواذيبو":["وسط نواذيبو","الغيران"]},
 "SD": {"الخرطوم":["الرياض","العمارات","المنشية","جبرة","الصحافة"],"أم درمان":["المهندسين","الثورة","العرضة"],"بحري":["شمبات","الصبابي","كافوري"],"بورتسودان":["وسط بورتسودان","ديم مدينة"]},
 "SO": {"مقديشو":["هودان","وابري","شنغاني","عبد العزيز"],"هرجيسا":["وسط هرجيسا","إبراهيم كودبور"]},
 "DJ": {"مدينة جيبوتي":["وسط جيبوتي","بلبالا","الهراموس"]},
 "KM": {"موروني":["وسط موروني","إكوني"]},
 "TR": {"إسطنبول":["تقسيم","شيشلي","بشكتاش","كاديكوي","أسكودار","الفاتح","بكركوي"],"أنقرة":["تشانكايا","كيزيلاي","ماماك"],"إزمير":["ألسانجاك","كوناك","بورنوفا"],"أنطاليا":["لارا","كونيالتي","مراد باشا"]},
 "IR": {"طهران":["ونك","سعادت آباد","تجريش","بازار طهران"],"مشهد":["أحمد آباد","قاسم آباد"],"أصفهان":["مرداويج","جلفا"],"شيراز":["قصر الدشت","معالي آباد"]},
 "CY": {"نيقوسيا":["وسط نيقوسيا","ستروفولوس","لاكاتاميا"],"ليماسول":["وسط ليماسول","غيرماسوغيا"],"لارنكا":["وسط لارنكا","فينكودس"]},
}


# Approximate city coordinates (public data) so clients can pick the
# nearest country/city ON THE DEVICE from the visitor's geolocation.
# The visitor's own coordinates are never sent to or stored on the
# server. "القاهرة الكبرى" is intentionally absent: auto-detection
# lands on the concrete city (القاهرة/الجيزة), Greater Cairo stays a
# manual choice.
CITY_COORDS = {
 "EG": {"القاهرة": [30.044, 31.236], "الجيزة": [30.013, 31.209], "الإسكندرية": [31.200, 29.919], "المنصورة": [31.041, 31.378], "طنطا": [30.786, 31.000], "الزقازيق": [30.588, 31.502], "بنها": [30.466, 31.184], "بورسعيد": [31.265, 32.302], "الإسماعيلية": [30.596, 32.272], "أسيوط": [27.181, 31.184], "الأقصر": [25.687, 32.640], "أسوان": [24.089, 32.899], "الغردقة": [27.257, 33.812], "شرم الشيخ": [27.916, 34.330], "الساحل الشمالي": [30.982, 28.920]},
 "SA": {"الرياض": [24.714, 46.675], "جدة": [21.486, 39.192], "مكة المكرمة": [21.389, 39.857], "المدينة المنورة": [24.467, 39.614], "الدمام": [26.434, 50.103], "الخبر": [26.217, 50.197], "الطائف": [21.270, 40.415], "تبوك": [28.384, 36.566], "أبها": [18.216, 42.505]},
 "AE": {"دبي": [25.205, 55.271], "أبوظبي": [24.453, 54.377], "الشارقة": [25.346, 55.421], "عجمان": [25.406, 55.513], "رأس الخيمة": [25.790, 55.943], "الفجيرة": [25.128, 56.326], "العين": [24.207, 55.744]},
 "QA": {"الدوحة": [25.285, 51.531], "الريان": [25.292, 51.424], "الوكرة": [25.165, 51.603], "الخور": [25.680, 51.497], "لوسيل": [25.420, 51.490]},
 "KW": {"مدينة الكويت": [29.376, 47.977], "حولي": [29.333, 48.028], "الفروانية": [29.277, 47.958], "الجهراء": [29.337, 47.658], "الأحمدي": [29.076, 48.083]},
 "BH": {"المنامة": [26.228, 50.586], "المحرق": [26.257, 50.612], "الرفاع": [26.130, 50.555], "مدينة عيسى": [26.173, 50.548], "سترة": [26.155, 50.622]},
 "OM": {"مسقط": [23.588, 58.406], "صلالة": [17.015, 54.092], "صحار": [24.342, 56.708], "نزوى": [22.933, 57.531], "عبري": [23.225, 56.512], "صور": [22.566, 59.528]},
 "YE": {"صنعاء": [15.369, 44.191], "عدن": [12.785, 45.019], "تعز": [13.579, 44.020], "الحديدة": [14.798, 42.954], "إب": [13.966, 44.183], "المكلا": [14.542, 49.127]},
 "IQ": {"بغداد": [33.315, 44.366], "البصرة": [30.508, 47.783], "الموصل": [36.335, 43.119], "أربيل": [36.191, 44.010], "النجف": [32.000, 44.333], "كربلاء": [32.616, 44.024], "السليمانية": [35.561, 45.435], "كركوك": [35.468, 44.392]},
 "SY": {"دمشق": [33.514, 36.277], "حلب": [36.202, 37.134], "حمص": [34.733, 36.713], "اللاذقية": [35.540, 35.790], "حماة": [35.131, 36.757], "طرطوس": [34.889, 35.887], "درعا": [32.621, 36.102]},
 "LB": {"بيروت": [33.894, 35.502], "طرابلس": [34.437, 35.834], "صيدا": [33.557, 35.372], "صور": [33.270, 35.203], "جونية": [33.981, 35.617], "زحلة": [33.846, 35.902]},
 "JO": {"عمّان": [31.954, 35.934], "إربد": [32.556, 35.846], "الزرقاء": [32.073, 36.088], "العقبة": [29.532, 35.006], "السلط": [32.039, 35.727], "مادبا": [31.717, 35.794]},
 "PS": {"القدس": [31.768, 35.214], "رام الله": [31.903, 35.203], "غزة": [31.501, 34.467], "نابلس": [32.222, 35.262], "الخليل": [31.532, 35.095], "بيت لحم": [31.705, 35.202], "جنين": [32.461, 35.300], "أريحا": [31.861, 35.461]},
 "LY": {"طرابلس": [32.897, 13.191], "بنغازي": [32.117, 20.068], "مصراتة": [32.377, 15.092], "الزاوية": [32.757, 12.728], "سبها": [27.037, 14.428], "طبرق": [32.083, 23.977]},
 "TN": {"تونس": [36.807, 10.181], "صفاقس": [34.740, 10.760], "سوسة": [35.825, 10.641], "القيروان": [35.678, 10.096], "بنزرت": [37.274, 9.874], "قابس": [33.881, 10.098], "المنستير": [35.778, 10.826]},
 "DZ": {"الجزائر العاصمة": [36.754, 3.059], "وهران": [35.697, -0.634], "قسنطينة": [36.365, 6.615], "عنابة": [36.900, 7.767], "البليدة": [36.420, 2.828], "سطيف": [36.191, 5.414], "تلمسان": [34.878, -1.315]},
 "MA": {"الدار البيضاء": [33.573, -7.590], "الرباط": [34.020, -6.841], "مراكش": [31.630, -7.993], "أكادير": [30.427, -9.598], "طنجة": [35.780, -5.814], "فاس": [34.033, -5.000], "مكناس": [33.894, -5.554], "وجدة": [34.682, -1.908]},
 "MR": {"نواكشوط": [18.086, -15.978], "نواذيبو": [20.933, -17.033], "روصو": [16.513, -15.805], "كيفه": [16.622, -11.406], "أطار": [20.516, -13.049]},
 "SD": {"الخرطوم": [15.501, 32.560], "أم درمان": [15.645, 32.478], "بحري": [15.612, 32.535], "بورتسودان": [19.616, 37.216], "ود مدني": [14.401, 33.519], "الأبيض": [13.185, 30.217], "كسلا": [15.456, 36.403]},
 "SO": {"مقديشو": [2.047, 45.318], "هرجيسا": [9.562, 44.077], "بوساسو": [11.284, 49.181], "غاروي": [8.406, 48.484], "كيسمايو": [-0.358, 42.545]},
 "DJ": {"مدينة جيبوتي": [11.589, 43.145], "علي صبيح": [11.156, 42.712], "دخيل": [11.097, 42.348], "تجورة": [11.791, 42.884], "أوبوك": [11.964, 43.285]},
 "KM": {"موروني": [-11.702, 43.256], "موتسامودو": [-12.167, 44.399], "فومبوني": [-12.282, 43.741], "دوموني": [-12.257, 44.527]},
 "TR": {"إسطنبول": [41.008, 28.978], "أنقرة": [39.933, 32.860], "إزمير": [38.419, 27.129], "أنطاليا": [36.884, 30.705], "بورصة": [40.183, 29.067], "غازي عنتاب": [37.066, 37.378], "قونية": [37.874, 32.493], "أضنة": [37.000, 35.321]},
 "IR": {"طهران": [35.689, 51.389], "مشهد": [36.260, 59.617], "أصفهان": [32.654, 51.668], "شيراز": [29.592, 52.583], "تبريز": [38.080, 46.291], "قم": [34.641, 50.875], "الأهواز": [31.319, 48.670], "كرمان": [30.292, 57.067]},
 "CY": {"نيقوسيا": [35.185, 33.382], "ليماسول": [34.678, 33.041], "لارنكا": [34.917, 33.629], "فاماغوستا": [35.125, 33.939], "بافوس": [34.776, 32.424]},
}


# Approximate area coordinates (public data) for the biggest cities, so
# the profile form's location button can also pick the nearest AREA on
# the device. Cities without area coordinates keep manual area choice.
AREA_COORDS = {"EG": {"القاهرة": {"مدينة نصر": [30.051, 31.365], "مصر الجديدة": [30.087, 31.324], "التجمع الخامس": [30.026, 31.491], "التجمع الأول": [30.053, 31.449], "المعادي": [29.96, 31.257], "زهراء المعادي": [29.978, 31.311], "حلوان": [29.841, 31.334], "شبرا": [30.07, 31.247], "روض الفرج": [30.09, 31.24], "الزيتون": [30.1, 31.31], "عين شمس": [30.128, 31.318], "المطرية": [30.121, 31.308], "المرج": [30.153, 31.336], "السلام": [30.17, 31.405], "النزهة": [30.107, 31.345], "الوايلي": [30.06, 31.278], "باب الشعرية": [30.057, 31.262], "الجمالية": [30.047, 31.262], "الدرب الأحمر": [30.04, 31.26], "السيدة زينب": [30.029, 31.235], "مصر القديمة": [30.006, 31.231], "الخليفة": [30.021, 31.256], "المقطم": [30.011, 31.287], "البساتين": [29.979, 31.269], "دار السلام": [29.976, 31.238], "حدائق القبة": [30.082, 31.283], "الشرابية": [30.077, 31.268], "الزاوية الحمراء": [30.097, 31.278], "وسط البلد": [30.045, 31.238], "جاردن سيتي": [30.033, 31.231], "الزمالك": [30.061, 31.219], "المنيل": [30.025, 31.229], "القاهرة الجديدة": [30.03, 31.47], "العاصمة الإدارية": [30.014, 31.739], "بدر": [30.143, 31.713], "الشروق": [30.142, 31.606], "مدينتي": [30.093, 31.63], "الرحاب": [30.06, 31.491]}, "الجيزة": {"المهندسين": [30.053, 31.2], "الدقي": [30.038, 31.212], "العجوزة": [30.054, 31.21], "إمبابة": [30.084, 31.208], "بولاق الدكرور": [30.035, 31.183], "الهرم": [29.987, 31.133], "فيصل": [29.999, 31.163], "حدائق الأهرام": [29.976, 31.061], "الشيخ زايد": [30.045, 30.971], "6 أكتوبر": [29.976, 30.916], "العمرانية": [29.993, 31.185], "الطالبية": [30.003, 31.188], "الوراق": [30.118, 31.2], "أوسيم": [30.12, 31.139], "كرداسة": [30.031, 31.113], "البدرشين": [29.852, 31.272], "العياط": [29.619, 31.258], "الصف": [29.562, 31.285], "أطفيح": [29.407, 31.255], "منشأة القناطر": [30.182, 31.086]}, "الإسكندرية": {"سموحة": [31.21, 29.947], "سيدي جابر": [31.219, 29.942], "محرم بك": [31.192, 29.912], "المنتزه": [31.288, 30.015], "العصافرة": [31.271, 29.999], "ميامي": [31.269, 29.987], "سيدي بشر": [31.262, 29.978], "لوران": [31.248, 29.968], "جليم": [31.241, 29.96], "ستانلي": [31.235, 29.949], "رشدي": [31.23, 29.946], "كليوباترا": [31.223, 29.937], "سبورتنج": [31.218, 29.93], "الإبراهيمية": [31.213, 29.924], "الشاطبي": [31.208, 29.916], "الأزاريطة": [31.204, 29.909], "محطة الرمل": [31.2, 29.9], "المنشية": [31.195, 29.892], "بحري": [31.203, 29.886], "الأنفوشي": [31.206, 29.88], "القباري": [31.188, 29.875], "العجمي": [31.098, 29.796], "الهانوفيل": [31.116, 29.773], "برج العرب": [30.912, 29.543], "أبو قير": [31.319, 30.068], "المندرة": [31.283, 30.008], "فلمنج": [31.238, 29.955], "باكوس": [31.236, 29.947], "الحضرة": [31.203, 29.923]}}, "SA": {"الرياض": {"الملز": [24.665, 46.737], "العليا": [24.694, 46.685], "النرجس": [24.842, 46.642], "الياسمين": [24.82, 46.648], "حطين": [24.764, 46.607], "الروضة": [24.737, 46.774], "الشفا": [24.578, 46.695], "لبن": [24.63, 46.562], "البديعة": [24.596, 46.623], "النسيم": [24.743, 46.828]}, "جدة": {"الروضة": [21.563, 39.193], "السلامة": [21.575, 39.167], "الحمراء": [21.521, 39.157], "الصفا": [21.578, 39.219], "أبحر الشمالية": [21.747, 39.103], "أبحر الجنوبية": [21.66, 39.118], "البلد": [21.486, 39.187], "الفيصلية": [21.552, 39.205]}}, "AE": {"دبي": {"ديرة": [25.269, 55.309], "بر دبي": [25.253, 55.297], "جميرا": [25.222, 55.256], "البرشاء": [25.108, 55.205], "مارينا دبي": [25.08, 55.14], "الخليج التجاري": [25.186, 55.263], "القصيص": [25.278, 55.385], "المحيصنة": [25.248, 55.436], "جبل علي": [25.011, 55.115], "الورقاء": [25.188, 55.407]}}}


def nearest_city(lat: float, lng: float, max_km: float = 700.0):
    """Nearest supported (country_code, city, distance_km) or None.

    Pure helper mirrored on the clients; the visitor's coordinates are
    only ever processed on their own device, never sent here.
    """
    import math

    best = None
    for code, cities in CITY_COORDS.items():
        for city, (clat, clng) in cities.items():
            p1, p2 = math.radians(lat), math.radians(clat)
            dp = math.radians(clat - lat)
            dl = math.radians(clng - lng)
            a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
            km = 6371.0 * 2 * math.asin(math.sqrt(a))
            if best is None or km < best[2]:
                best = (code, city, km)
    return best if best and best[2] <= max_km else None


def nearest_area(country_code: str, city: str, lat: float, lng: float, max_km: float = 60.0):
    """Nearest known (area, distance_km) inside a city, or None."""
    import math

    best = None
    for area, (alat, alng) in AREA_COORDS.get(country_code, {}).get(city, {}).items():
        p1, p2 = math.radians(lat), math.radians(alat)
        dp = math.radians(alat - lat)
        dl = math.radians(alng - lng)
        a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
        km = 6371.0 * 2 * math.asin(math.sqrt(a))
        if best is None or km < best[1]:
            best = (area, km)
    return best if best and best[1] <= max_km else None


for _c in COUNTRIES:
    _c["areas_by_city"] = AREAS_BY_CITY.get(_c["code"], {})
    _c["city_coords"] = CITY_COORDS.get(_c["code"], {})
    _c["area_coords"] = AREA_COORDS.get(_c["code"], {})
COUNTRY_BY_CODE = {c["code"]: c for c in COUNTRIES}
DEFAULT_COUNTRY = "EG"


def normalize_country(value: Optional[str]) -> str:
    code = (value or DEFAULT_COUNTRY).strip().upper()
    if code not in COUNTRY_BY_CODE:
        # Accept the Arabic country name too (older clients / free text).
        for c in COUNTRIES:
            if c["name"] == (value or "").strip():
                return c["code"]
        raise HTTPException(status_code=400, detail="الدولة غير مدعومة بعد")
    return code


ALLOWED_THEMES = {
    "bronze": {"id": "bronze", "label": "برونزي كلاسيكي", "accent": "#b87c32", "accent_dark": "#d9a056"},
    "emerald": {"id": "emerald", "label": "زمردي هادئ", "accent": "#1b7a5a", "accent_dark": "#34b88a"},
    "sapphire": {"id": "sapphire", "label": "أزرق عصري", "accent": "#2557a7", "accent_dark": "#5c92eb"},
    "terracotta": {"id": "terracotta", "label": "تراكوتا دافئ", "accent": "#b2503b", "accent_dark": "#e07b65"},
}

CATEGORY_LABELS = {
    "weddings": "أفراح ومناسبات",
    "portrait": "بورتريه وفاشون",
    "products": "منتجات وتجاري",
    "family": "أطفال وعائلات",
    "architecture": "عقارات ومعمار",
    "events": "فعاليات وحفلات",
}

def normalize_specialties(specialties=None, specialty=None, default="portrait"):
    """Valid, de-duplicated specialty list; falls back to legacy single field."""
    out=[]
    for item in (specialties or []):
        if item in CATEGORY_LABELS and item not in out:
            out.append(item)
    if not out and specialty in CATEGORY_LABELS:
        out=[specialty]
    if not out and default in CATEGORY_LABELS:
        out=[default]
    return out

def specialties_from_row(row):
    import json
    raw = row["specialties_json"] if "specialties_json" in row.keys() else None
    try:
        parsed=json.loads(raw) if raw else []
    except Exception:
        parsed=[]
    return normalize_specialties(parsed, row["specialty"])

def specialty_labels(specialties):
    return [CATEGORY_LABELS[x] for x in specialties]


ALLOWED_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
# Portfolio videos sit beside the photos in the gallery. MP4/WebM play
# in every browser; MOV covers iPhone recordings (plays in Safari and
# most Android browsers).
VIDEO_EXTS = {".mp4", ".webm", ".mov"}


def media_type_for_url(url):
    ext = Path((url or "").split("?")[0]).suffix.lower()
    return "video" if ext in VIDEO_EXTS else "photo"

# ---- Admin team roles (Facebook-page style) ----
# The platform owner is fixed: this account can never be removed or
# demoted through the API. KADR_OWNER_EMAIL may override it for a
# different deployment/test, but production keeps the default.
OWNER_EMAIL = os.environ.get("KADR_OWNER_EMAIL", "montosasa84@gmail.com").strip().lower()
ADMIN_ROLES = ("owner", "admin", "moderator", "editor")
# Permission matrix enforced server-side on every admin operation:
#   owner/admin : everything, incl. platform settings + team management
#                 (admins can never touch the owner account)
#   moderator   : photographers, verification, bookings, reviews, edits
#   editor      : view + edit photographer content only (no delete,
#                 no verification, no settings, no team management)
ROLE_PERMISSIONS = {
    "owner": {"overview", "settings", "team", "accounts", "archive", "delete_account", "verify", "delete", "bookings", "edit", "support", "featured"},
    "admin": {"overview", "settings", "team", "accounts", "archive", "delete_account", "verify", "delete", "bookings", "edit", "support", "featured"},
    "moderator": {"overview", "accounts", "archive", "verify", "delete", "bookings", "edit", "support"},
    "editor": {"overview", "accounts", "edit", "support"},
}


def effective_admin_role(email, stored, account_role=""):
    """Owner email always resolves to owner; legacy admins to admin."""
    if (email or "").strip().lower() == OWNER_EMAIL:
        return "owner"
    if stored in ADMIN_ROLES and stored != "owner":
        return stored
    if account_role == "admin":
        return "admin"
    return None


def user_permissions(admin_role):
    return sorted(ROLE_PERMISSIONS.get(admin_role or "", set()))

# Every photographer starts with ONE total storage space of 50 MB for
# everything they upload together (portfolio photos + videos, avatar
# and cover). The limit is on the total, not on each file. The
# owner/admin can raise that photographer's total from their profile
# page; the value is stored per photographer in
# photographers.storage_limit_mb (see the admin endpoint). The old
# per-file video/photo columns stay in the table for history but no
# longer limit anything.
DEFAULT_STORAGE_LIMIT_MB = 50
DEFAULT_VIDEO_UPLOAD_LIMIT_MB = 50
MAX_VIDEO_UPLOAD_BYTES = DEFAULT_VIDEO_UPLOAD_LIMIT_MB * 1024 * 1024
DEFAULT_IMAGE_UPLOAD_LIMIT_MB = 8
MAX_UPLOAD_BYTES = DEFAULT_IMAGE_UPLOAD_LIMIT_MB * 1024 * 1024


def normalize_storage_limit_mb(value) -> int:
    """A photographer's total storage limit in MB; never below default."""
    try:
        limit = int(value)
    except (TypeError, ValueError):
        return DEFAULT_STORAGE_LIMIT_MB
    return max(DEFAULT_STORAGE_LIMIT_MB, limit)


def storage_limit_mb_from_row(row) -> int:
    if row is None:
        return DEFAULT_STORAGE_LIMIT_MB
    try:
        keys = row.keys()
    except Exception:
        keys = []
    if "storage_limit_mb" not in keys:
        return DEFAULT_STORAGE_LIMIT_MB
    return normalize_storage_limit_mb(row["storage_limit_mb"])


def _local_upload_filename(url):
    """Filename for our own ./uploads/<name> URLs, else None."""
    text = str(url or "").strip()
    for prefix in ("./uploads/", "/uploads/", "uploads/"):
        if text.startswith(prefix):
            name = text[len(prefix):].split("?")[0].split("#")[0]
            if name and "/" not in name and "\\" not in name and name not in (".", ".."):
                return name
            return None
    return None


def photographer_storage_used_bytes(conn, photographer_id) -> int:
    """Bytes this photographer's own uploaded files take on disk.

    Counts every local upload referenced by their portfolio, avatar
    and cover (each file once). Stock/external URLs are not our
    storage and never count.
    """
    if not photographer_id:
        return 0
    names = set()
    for r in conn.execute(
            "SELECT image_url FROM portfolio_items WHERE photographer_id = ?",
            (photographer_id,)):
        name = _local_upload_filename(r["image_url"])
        if name:
            names.add(name)
    row = conn.execute(
        "SELECT avatar_url, cover_url FROM photographers WHERE id = ?",
        (photographer_id,)).fetchone()
    if row:
        for key in ("avatar_url", "cover_url"):
            try:
                name = _local_upload_filename(row[key])
            except Exception:
                name = None
            if name:
                names.add(name)
    total = 0
    for name in names:
        try:
            total += (UPLOAD_DIR / name).stat().st_size
        except OSError:
            pass
    return total


def photographer_storage_state(conn, photographer_id, row=None) -> dict:
    """Total limit + used + remaining for one photographer."""
    if row is None and photographer_id:
        row = conn.execute(
            "SELECT storage_limit_mb FROM photographers WHERE id = ?",
            (photographer_id,)).fetchone()
    limit_mb = storage_limit_mb_from_row(row)
    used = photographer_storage_used_bytes(conn, photographer_id)
    limit_bytes = limit_mb * 1024 * 1024
    return {
        "storage_limit_mb": limit_mb,
        "storage_used_mb": round(used / (1024 * 1024), 1),
        "storage_remaining_mb": round(max(0, limit_bytes - used) / (1024 * 1024), 1),
        "_used_bytes": used,
        "_remaining_bytes": max(0, limit_bytes - used),
    }


def storage_full_detail(state) -> str:
    return (f"مساحتك الإجمالية {state['storage_limit_mb']} ميجابايت "
            f"(المستخدم {state['storage_used_mb']} والمتبقي "
            f"{state['storage_remaining_mb']}) — امسح حاجة من أعمالك "
            f"أو اطلب من الإدارة تزود مساحتك")


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def hash_password(password: str, salt: Optional[str] = None) -> str:
    salt_hex = salt or secrets.token_hex(16)
    dk = hashlib.scrypt(
        password.encode("utf-8"),
        salt=bytes.fromhex(salt_hex),
        n=16384,
        r=8,
        p=1,
        dklen=32,
    )
    return f"{salt_hex}:{dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, hash_hex = stored.split(":", 1)
        expected = hash_password(password, salt=salt_hex).split(":", 1)[1]
        return hmac.compare_digest(expected, hash_hex)
    except Exception:
        return False


DEMO_EMAIL_SUFFIX = "@kadr.demo"


def env_flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in {"1", "true", "yes", "on"}


def demo_mode_enabled() -> bool:
    """Demo accounts exist only when explicitly seeded and not disabled."""
    return env_flag("KADR_SEED_DEMO") and not env_flag("KADR_DISABLE_DEMO_ACCOUNTS")


# ---- Featured (paid) photographers: built, but OFF by default ----
# Double lock, both required before anything is visible or orderable:
#   1) server env KADR_FEATURED_PHOTOGRAPHERS=1 (hosting WSGI), and
#   2) admin setting featured_enabled=1 with at least one priced plan.
# Until the owner deliberately does both, no badge, no boost in
# ordering, no order form, and the order endpoints refuse requests.
FEATURED_DEFAULT_PLANS = [
    {"days": 7, "price_egp": 0},
    {"days": 30, "price_egp": 0},
    {"days": 90, "price_egp": 0},
]


def featured_plans(conn) -> list:
    row = conn.execute(
        "SELECT value FROM settings WHERE key = 'featured_plans_json'"
    ).fetchone()
    plans = []
    if row:
        try:
            parsed = json_lib.loads(row[0] or "[]")
        except Exception:
            parsed = []
        for item in parsed if isinstance(parsed, list) else []:
            try:
                days = int(item.get("days", 0))
                price = int(item.get("price_egp", 0))
            except Exception:
                continue
            if 1 <= days <= 365 and price >= 0:
                plans.append({"days": days, "price_egp": price})
    return plans or [dict(x) for x in FEATURED_DEFAULT_PLANS]


def featured_config(conn) -> dict:
    row = conn.execute(
        "SELECT value FROM settings WHERE key = 'featured_enabled'"
    ).fetchone()
    setting_enabled = bool(row and str(row[0]).strip() in ("1", "true", "yes", "on"))
    env_enabled = env_flag("KADR_FEATURED_PHOTOGRAPHERS")
    plans = featured_plans(conn)
    return {
        # Effective public state: BOTH locks open and a priced plan exists.
        "enabled": bool(env_enabled and setting_enabled
                        and any(x["price_egp"] > 0 for x in plans)),
        "env_enabled": env_enabled,
        "setting_enabled": setting_enabled,
        "plans": plans,
    }


def featured_active_until(row, enabled: bool):
    """ISO end time if this photographer is featured right now, else None.

    Always None while the feature is disabled, so a stored date can
    never leak a badge or ordering boost before activation.
    """
    if not enabled or "featured_until" not in row.keys():
        return None
    raw = row["featured_until"]
    if not raw:
        return None
    try:
        until = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    except Exception:
        return None
    if until.tzinfo is None:
        until = until.replace(tzinfo=timezone.utc)
    return until.isoformat() if until > datetime.now(timezone.utc) else None


SHOWCASE_NO_PHONE_DISPLAY = "التواصل عبر المنصة قريباً"
# Exact phrases seeded into showcase bios; swapped when a contact number
# is configured so the bio never contradicts the contact buttons.
SHOWCASE_BIO_NO_CONTACT = "الحجز والتواصل غير متاحين بعد"
SHOWCASE_BIO_WITH_CONTACT = "الحجز غير متاح بعد، والتواصل على الرقم الموضح"


def normalize_showcase_phone(raw_value: str) -> tuple[str, str]:
    """Validate an Egyptian mobile number; return (display, intl digits).

    Accepts local (01xxxxxxxxx), +20/0020/20-prefixed forms, with spaces
    or dashes. Raises RuntimeError on anything else so a typo in the
    hosting env vars fails loudly instead of publishing a wrong number.
    The value itself is never echoed in the error.
    """
    digits = re.sub(r"[\s\-()]", "", raw_value.strip())
    if digits.startswith("+"):
        digits = digits[1:]
    if digits.startswith("0020"):
        digits = "0" + digits[4:]
    elif digits.startswith("20") and len(digits) == 12:
        digits = "0" + digits[2:]
    if not re.fullmatch(r"01[0125]\d{8}", digits):
        raise RuntimeError(
            "KADR_SHOWCASE_PHONE is not a valid Egyptian mobile number "
            "(expected 01xxxxxxxxx or +20 1xxxxxxxxx); fix or unset it."
        )
    display = f"{digits[:3]} {digits[3:7]} {digits[7:]}"
    return display, "20" + digits[1:]


def apply_showcase_phone(conn: sqlite3.Connection):
    """Sync showcase profiles' contact number with KADR_SHOWCASE_PHONE.

    The env var is the single source of truth for the showcase number and
    lives only on the server, never in git. When set, every showcase
    profile (freshly seeded or pre-existing) shows that number; when
    unset, showcase profiles carry no number. Only the phone fields (and
    the seeded contact phrase in the bio) are touched — other admin
    edits, packages and bookings are preserved, and nothing is reseeded.
    """
    raw_value = os.environ.get("KADR_SHOWCASE_PHONE", "").strip()
    if raw_value:
        display, intl = normalize_showcase_phone(raw_value)
        conn.execute(
            "UPDATE photographers SET phone_display = ?, phone_raw = ? WHERE is_showcase = 1",
            (display, intl),
        )
        conn.execute(
            "UPDATE photographers SET bio = REPLACE(bio, ?, ?) WHERE is_showcase = 1",
            (SHOWCASE_BIO_NO_CONTACT, SHOWCASE_BIO_WITH_CONTACT),
        )
    else:
        conn.execute(
            "UPDATE photographers SET phone_display = ?, phone_raw = '' WHERE is_showcase = 1",
            (SHOWCASE_NO_PHONE_DISPLAY,),
        )
        conn.execute(
            "UPDATE photographers SET bio = REPLACE(bio, ?, ?) WHERE is_showcase = 1",
            (SHOWCASE_BIO_WITH_CONTACT, SHOWCASE_BIO_NO_CONTACT),
        )


def ensure_demo_admin(conn: sqlite3.Connection):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    conn.execute(
        "INSERT OR IGNORE INTO users (name, email, password_hash, role, phone, created_at, admin_role, email_verified_at) VALUES (?, ?, ?, 'admin', ?, ?, 'admin', ?)",
        ("مدير المنصة", "admin@kadr.demo", hash_password("admin123"), "010 0000 0001", now, now),
    )


def ensure_env_admin(conn: sqlite3.Connection) -> Optional[str]:
    """Create/update the real admin from KADR_ADMIN_EMAIL/KADR_ADMIN_PASSWORD.

    No credential is ever hardcoded: both variables must be set together and
    the password must be at least 10 characters, otherwise startup fails
    loudly instead of silently leaving the platform without a known admin.
    Re-running with a new password rotates it and revokes old sessions.
    """
    email = os.environ.get("KADR_ADMIN_EMAIL", "").strip().lower()
    password = os.environ.get("KADR_ADMIN_PASSWORD", "")
    if not email and not password:
        return None
    if not email or not password:
        raise RuntimeError("KADR_ADMIN_EMAIL and KADR_ADMIN_PASSWORD must be set together")
    if "@" not in email:
        raise RuntimeError("KADR_ADMIN_EMAIL is not a valid email address")
    if len(password) < 10:
        raise RuntimeError("KADR_ADMIN_PASSWORD must be at least 10 characters")
    name = os.environ.get("KADR_ADMIN_NAME", "").strip()
    phone = os.environ.get("KADR_ADMIN_PHONE", "").strip()
    row = conn.execute(
        "SELECT id, password_hash FROM users WHERE email = ?", (email,)
    ).fetchone()
    if row:
        # init_db() runs on every server start / deploy Reload. Only a
        # genuinely changed env password rotates the hash and revokes
        # sessions; re-running with the same password must keep the
        # admin signed in, otherwise every deploy logs the owner out
        # and the next page refresh looks like a random logout.
        password_changed = not verify_password(password, row["password_hash"])
        if password_changed:
            conn.execute(
                "UPDATE users SET role = 'admin', admin_role = ?, password_hash = ?, name = CASE WHEN ? != '' THEN ? ELSE name END, phone = CASE WHEN ? != '' THEN ? ELSE phone END WHERE id = ?",
                ("owner" if email == OWNER_EMAIL else "admin", hash_password(password), name, name, phone, phone, row["id"]),
            )
            conn.execute("DELETE FROM sessions WHERE user_id = ?", (row["id"],))
        else:
            conn.execute(
                "UPDATE users SET role = 'admin', admin_role = ?, name = CASE WHEN ? != '' THEN ? ELSE name END, phone = CASE WHEN ? != '' THEN ? ELSE phone END WHERE id = ?",
                ("owner" if email == OWNER_EMAIL else "admin", name, name, phone, phone, row["id"]),
            )
    else:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        conn.execute(
            "INSERT INTO users (name, email, password_hash, role, phone, created_at, admin_role, email_verified_at) VALUES (?, ?, ?, 'admin', ?, ?, ?, ?)",
            (name or "مدير المنصة", email, hash_password(password), phone, now, "owner" if email == OWNER_EMAIL else "admin", now),
        )
    return email


def disable_demo_accounts(conn: sqlite3.Connection, keep_email: Optional[str] = None):
    """Scramble demo-account passwords and revoke their sessions.

    Profiles/bookings are kept; only login is disabled. If a demo admin is
    the only admin left, it is kept (with a loud warning) so the owner is
    never locked out — set KADR_ADMIN_EMAIL/KADR_ADMIN_PASSWORD first, then
    re-deploy with KADR_DISABLE_DEMO_ACCOUNTS=1 to finish the job.
    """
    rows = conn.execute(
        "SELECT id, email, role, admin_role FROM users WHERE email LIKE ?",
        ("%" + DEMO_EMAIL_SUFFIX,),
    ).fetchall()
    targets = [r for r in rows if r["email"] != keep_email]
    if not targets:
        return
    target_ids = {r["id"] for r in targets}
    other_admins = conn.execute(
        "SELECT COUNT(*) FROM users WHERE (role = 'admin' OR admin_role IS NOT NULL) AND id NOT IN (%s)"
        % ",".join("?" * len(target_ids)),
        tuple(target_ids),
    ).fetchone()[0]
    for r in targets:
        if (r["role"] == "admin" or r["admin_role"]) and other_admins == 0:
            print(
                "WARNING: keeping demo admin %s because it is the only admin. "
                "Set KADR_ADMIN_EMAIL/KADR_ADMIN_PASSWORD and re-deploy to disable it." % r["email"],
                flush=True,
            )
            continue
        conn.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (hash_password(secrets.token_urlsafe(32)), r["id"]),
        )
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (r["id"],))


def normalize_phone(raw: str, country: str = DEFAULT_COUNTRY) -> tuple[str, str]:
    """Normalize a regional phone number to (display, intl digits).

    Accepts international form (+966..., 00966...) for any country, and
    local form (with or without the trunk 0) interpreted in `country`.
    Egyptian local numbers keep their legacy display format. The intl
    digits (no plus) are what tel:/wa.me links use.
    """
    text = (raw or "").strip()
    digits = re.sub(r"\D", "", text)
    dial = COUNTRY_BY_CODE.get((country or DEFAULT_COUNTRY).upper(), COUNTRY_BY_CODE[DEFAULT_COUNTRY])["dial_code"]
    if text.startswith("+") or digits.startswith("00"):
        intl = digits[2:] if digits.startswith("00") else digits
    elif digits.startswith(dial) and len(digits) >= len(dial) + 7:
        intl = digits
    else:
        local = digits[1:] if digits.startswith("0") else digits
        intl = dial + local
    if not (10 <= len(intl) <= 15):
        raise HTTPException(status_code=400, detail="رقم الموبايل غير صحيح، اكتبه بصيغة دولية مثل +9665xxxxxxxx")
    if intl.startswith("20") and len(intl) == 12 and intl[2] == "1":
        local = "0" + intl[2:]
        display = f"{local[:3]} {local[3:7]} {local[7:]}"
    else:
        # Split the dial code back out for a readable +<dial> <rest> display.
        matched = max(
            (c["dial_code"] for c in COUNTRIES if intl.startswith(c["dial_code"])),
            key=len, default="",
        )
        display = f"+{matched} {intl[len(matched):]}" if matched else f"+{intl}"
    return display, intl

def normalize_national_id(raw: str, country: str = DEFAULT_COUNTRY) -> str:
    """Validate/normalize a national ID. Egyptian IDs are 14 digits;
    other countries accept a general 5-20 character alphanumeric form.
    Returns "" when empty (legacy accounts/clients without one)."""
    text = (raw or "").strip()
    if not text:
        return ""
    # Arabic-Indic digits -> Western digits.
    text = text.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789"))
    compact = re.sub(r"[\s\-]", "", text).upper()
    if (country or DEFAULT_COUNTRY).upper() == "EG":
        if not re.fullmatch(r"[23]\d{13}", compact):
            raise HTTPException(status_code=400, detail="الرقم القومي غير صحيح، اكتبه 14 رقمًا")
    elif not re.fullmatch(r"[A-Z0-9]{5,20}", compact):
        raise HTTPException(status_code=400, detail="الرقم القومي غير صحيح")
    return compact


def national_id_hash(normalized: str) -> str:
    """One-way hash so the full national ID is never stored or shown."""
    return hashlib.sha256(f"kadr-national-id:{normalized}".encode()).hexdigest() if normalized else ""


def national_id_masked(normalized: str) -> str:
    return ("•" * max(0, len(normalized) - 4) + normalized[-4:]) if normalized else ""



# ---- Visitor statistics (privacy-light) ----
CAIRO_TZ = ZoneInfo("Africa/Cairo") if ZoneInfo else timezone(timedelta(hours=2))
VISITOR_ID_RE = re.compile(r"^[A-Za-z0-9_-]{16,64}$")
# "Visitors now" is real-time (owner 2027-01-01: لحظي مش آخر ٥ دقائق):
# clients heartbeat every 5 seconds while open and send a leaving ping
# on close/hide, so the live count only covers the last few seconds.
VISITOR_ACTIVE_SECONDS = 20


def cairo_now() -> datetime:
    return datetime.now(CAIRO_TZ)


_AR_WEEKDAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة",
                "السبت", "الأحد"]
_AR_MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
              "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]


def welcome_sent_stamp(now: Optional[datetime] = None) -> str:
    """Send date/time line for welcome messages, in Cairo time.

    Owner 2026-12-31: show when the welcome was sent, in both the
    email (text + HTML) and the in-site support welcome.
    """
    now = now or cairo_now()
    hour12 = now.hour % 12 or 12
    period = "صباحًا" if now.hour < 12 else "مساءً"
    return (f"🕐 اتبعتت يوم {_AR_WEEKDAYS[now.weekday()]} "
            f"{now.day} {_AR_MONTHS[now.month - 1]} {now.year}، "
            f"الساعة {hour12}:{now.minute:02d} {period} بتوقيت القاهرة.")


def visitor_hash(visitor_id: str) -> str:
    return hashlib.sha256(f"kadr-visitor:{visitor_id}".encode()).hexdigest()


def record_visit(conn, visitor_id: str, source: str, new_visit: bool, now: Optional[datetime] = None, leaving: bool = False):
    now = now or cairo_now()
    day = now.date().isoformat()
    stamp = now.isoformat()
    vhash = visitor_hash(visitor_id)
    row = conn.execute(
        "SELECT visits, last_seen FROM visitor_activity WHERE visitor_hash = ? AND day = ? AND source = ?",
        (vhash, day, source),
    ).fetchone()
    if leaving:
        # Real-time exit: drop out of "visitors now" immediately. The
        # day's unique/visits figures stay; only last_seen moves back.
        # A second open tab/app re-adds itself on its next heartbeat.
        if row is not None:
            gone = (now - timedelta(seconds=VISITOR_ACTIVE_SECONDS + 5)).isoformat()
            conn.execute(
                "UPDATE visitor_activity SET last_seen = ? WHERE visitor_hash = ? AND day = ? AND source = ?",
                (gone, vhash, day, source),
            )
        return
    if row is None:
        conn.execute(
            "INSERT INTO visitor_activity (visitor_hash, day, source, visits, first_seen, last_seen) VALUES (?, ?, ?, 1, ?, ?)",
            (vhash, day, source, stamp, stamp),
        )
    else:
        # Heartbeats arrive every 5 seconds (per tab): skip the write
        # when this device was already seen moments ago.
        if not new_visit:
            try:
                seen = datetime.fromisoformat(str(row[1]))
                if (now - seen).total_seconds() < 3:
                    return
            except (TypeError, ValueError):
                pass
        conn.execute(
            "UPDATE visitor_activity SET visits = visits + ?, last_seen = ? WHERE visitor_hash = ? AND day = ? AND source = ?",
            (1 if new_visit else 0, stamp, vhash, day, source),
        )
    # Keep just over a year so the yearly figure stays complete.
    cutoff = (now.date() - timedelta(days=400)).isoformat()
    conn.execute("DELETE FROM visitor_activity WHERE day < ?", (cutoff,))


def visitor_stats(conn, now: Optional[datetime] = None) -> dict[str, Any]:
    now = now or cairo_now()
    today = now.date()
    active_since = (now - timedelta(seconds=VISITOR_ACTIVE_SECONDS)).isoformat()
    now_count = conn.execute(
        "SELECT COUNT(DISTINCT visitor_hash) FROM visitor_activity WHERE last_seen >= ?",
        (active_since,),
    ).fetchone()[0]
    periods = {}
    for key, days in (("today", 1), ("week", 7), ("month", 30), ("year", 365)):
        start = (today - timedelta(days=days - 1)).isoformat()
        row = conn.execute(
            """
            SELECT COUNT(DISTINCT visitor_hash) AS unique_visitors,
                   COALESCE(SUM(visits), 0) AS visits
            FROM visitor_activity WHERE day >= ?
            """,
            (start,),
        ).fetchone()
        periods[key] = {"unique_visitors": row[0], "visits": row[1]}
    # Registered visitors = client accounts (visitors in Kadr terms),
    # total plus how many registered in each period. Archived
    # (soft-deleted) accounts do not count.
    registered = {
        "total": conn.execute(
            "SELECT COUNT(*) FROM users WHERE role = 'client' AND archived_at IS NULL"
        ).fetchone()[0],
    }
    for key, days in (("today", 1), ("week", 7), ("month", 30), ("year", 365)):
        start = (today - timedelta(days=days - 1)).isoformat()
        registered[key] = conn.execute(
            "SELECT COUNT(*) FROM users WHERE role = 'client' "
            "AND archived_at IS NULL AND substr(created_at, 1, 10) >= ?",
            (start,),
        ).fetchone()[0]
    return {
        "now": now_count,
        "registered": registered,
        "active_seconds": VISITOR_ACTIVE_SECONDS,
        "today": periods["today"],
        "week": periods["week"],
        "month": periods["month"],
        "year": periods["year"],
    }


def record_profile_visit(conn, photographer_id: str, visitor_id: str, source: str, now: Optional[datetime] = None):
    """Count one opening of a photographer's public profile.

    Only a hash of the random on-device visitor id is stored (same
    privacy model as visitor_activity): no IP, no account, no name.
    Repeat openings by the same device raise `visits`; `visitors`
    counts distinct devices, which is the "how many people came" number.
    """
    now = now or cairo_now()
    day = now.date().isoformat()
    stamp = now.isoformat()
    vhash = visitor_hash(visitor_id)
    row = conn.execute(
        "SELECT visits FROM profile_visits WHERE photographer_id = ? AND visitor_hash = ? AND day = ? AND source = ?",
        (photographer_id, vhash, day, source),
    ).fetchone()
    if row is None:
        conn.execute(
            "INSERT INTO profile_visits (photographer_id, visitor_hash, day, source, visits, first_seen, last_seen) VALUES (?, ?, ?, ?, 1, ?, ?)",
            (photographer_id, vhash, day, source, stamp, stamp),
        )
    else:
        conn.execute(
            "UPDATE profile_visits SET visits = visits + 1, last_seen = ? WHERE photographer_id = ? AND visitor_hash = ? AND day = ? AND source = ?",
            (stamp, photographer_id, vhash, day, source),
        )


def profile_visit_stats(conn, photographer_id: str, now: Optional[datetime] = None) -> dict[str, Any]:
    now = now or cairo_now()
    today = now.date().isoformat()
    total = conn.execute(
        "SELECT COUNT(DISTINCT visitor_hash) AS visitors, COALESCE(SUM(visits), 0) AS visits "
        "FROM profile_visits WHERE photographer_id = ?",
        (photographer_id,),
    ).fetchone()
    day = conn.execute(
        "SELECT COUNT(DISTINCT visitor_hash) AS visitors, COALESCE(SUM(visits), 0) AS visits "
        "FROM profile_visits WHERE photographer_id = ? AND day = ?",
        (photographer_id, today),
    ).fetchone()
    return {
        "visitors": int(total["visitors"] or 0),
        "visits": int(total["visits"] or 0),
        "today_visitors": int(day["visitors"] or 0),
        "today_visits": int(day["visits"] or 0),
    }


def init_db():
    with get_db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('client', 'photographer', 'admin')),
                admin_role TEXT CHECK(admin_role IN ('owner', 'admin', 'moderator', 'editor')),
                phone TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                archived_at TEXT
            );

            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                expires_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS photographers (
                id TEXT PRIMARY KEY,
                user_id INTEGER UNIQUE,
                name TEXT NOT NULL,
                specialty TEXT NOT NULL,
                specialty_label TEXT NOT NULL,
                specialties_json TEXT DEFAULT '[]',
                country TEXT NOT NULL DEFAULT 'EG',
                city TEXT NOT NULL,
                area TEXT DEFAULT '',
                phone_display TEXT NOT NULL,
                phone_raw TEXT NOT NULL,
                years_exp INTEGER DEFAULT 3,
                shoots_completed INTEGER DEFAULT 0,
                response_time TEXT DEFAULT 'خلال ساعة',
                verified INTEGER DEFAULT 0,
                is_showcase INTEGER DEFAULT 0,
                is_published INTEGER DEFAULT 1,
                republished_at TEXT,
                featured_until TEXT,
                video_upload_limit_mb INTEGER NOT NULL DEFAULT 50,
                image_upload_limit_mb INTEGER NOT NULL DEFAULT 8,
                storage_limit_mb INTEGER NOT NULL DEFAULT 50,
                bio TEXT DEFAULT '',
                gear TEXT DEFAULT '',
                cover_url TEXT NOT NULL,
                avatar_url TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                archived_at TEXT,
                archived_with_account INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS packages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                photographer_id TEXT NOT NULL,
                name TEXT NOT NULL,
                price_egp INTEGER NOT NULL,
                duration TEXT DEFAULT 'ساعتان',
                featured INTEGER DEFAULT 0,
                is_active INTEGER DEFAULT 1,
                features_json TEXT DEFAULT '[]',
                FOREIGN KEY (photographer_id) REFERENCES photographers(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS portfolio_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                photographer_id TEXT NOT NULL,
                image_url TEXT NOT NULL,
                title TEXT DEFAULT 'صورة من معرض الأعمال',
                created_at TEXT NOT NULL,
                FOREIGN KEY (photographer_id) REFERENCES photographers(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS availability (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                photographer_id TEXT NOT NULL,
                date TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('available', 'busy', 'booked')),
                note TEXT DEFAULT '',
                UNIQUE(photographer_id, date),
                FOREIGN KEY (photographer_id) REFERENCES photographers(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                photographer_id TEXT NOT NULL,
                user_id INTEGER,
                author TEXT NOT NULL,
                rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
                comment TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (photographer_id) REFERENCES photographers(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                photographer_id TEXT,
                package_id INTEGER,
                package_name TEXT NOT NULL,
                price_egp INTEGER NOT NULL,
                client_user_id INTEGER,
                photographer_name_snapshot TEXT DEFAULT '',
                client_deleted INTEGER DEFAULT 0,
                photographer_deleted INTEGER DEFAULT 0,
                client_name TEXT NOT NULL,
                client_phone TEXT NOT NULL,
                booking_date TEXT NOT NULL,
                location TEXT DEFAULT '',
                notes TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'confirmed', 'completed', 'cancelled')),
                created_at TEXT NOT NULL,
                FOREIGN KEY (photographer_id) REFERENCES photographers(id) ON DELETE SET NULL,
                FOREIGN KEY (client_user_id) REFERENCES users(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS admin_invites (
                email TEXT PRIMARY KEY,
                admin_role TEXT NOT NULL CHECK(admin_role IN ('admin', 'moderator', 'editor')),
                invited_by TEXT DEFAULT '',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            -- Privacy-light visitor stats: only a hash of a random
            -- on-device visitor id, the Cairo day, and first/last seen.
            -- No raw IP addresses and no personal data are stored.
            CREATE TABLE IF NOT EXISTS visitor_activity (
                visitor_hash TEXT NOT NULL,
                day TEXT NOT NULL,
                source TEXT NOT NULL DEFAULT 'web',
                visits INTEGER NOT NULL DEFAULT 1,
                first_seen TEXT NOT NULL,
                last_seen TEXT NOT NULL,
                PRIMARY KEY (visitor_hash, day, source)
            );
            CREATE INDEX IF NOT EXISTS idx_visitor_activity_day ON visitor_activity(day);
            CREATE INDEX IF NOT EXISTS idx_visitor_activity_last_seen ON visitor_activity(last_seen);

            -- Per-photographer profile visits: same privacy model as
            -- visitor_activity (hash of a random on-device id only),
            -- so each photographer can see how many people opened
            -- their profile. Owner/staff openings are not counted.
            CREATE TABLE IF NOT EXISTS profile_visits (
                photographer_id TEXT NOT NULL,
                visitor_hash TEXT NOT NULL,
                day TEXT NOT NULL,
                source TEXT NOT NULL DEFAULT 'web',
                visits INTEGER NOT NULL DEFAULT 1,
                first_seen TEXT NOT NULL,
                last_seen TEXT NOT NULL,
                PRIMARY KEY (photographer_id, visitor_hash, day, source)
            );
            CREATE INDEX IF NOT EXISTS idx_profile_visits_photographer
                ON profile_visits(photographer_id, day);

            -- Support chat: one private thread per account, or per guest
            -- device (only a hash of the random guest id is stored).
            CREATE TABLE IF NOT EXISTS support_conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER REFERENCES users(id),
                guest_key_hash TEXT,
                display_name TEXT NOT NULL DEFAULT '',
                contact_email TEXT NOT NULL DEFAULT '',
                contact_phone TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'open',
                unread_admin INTEGER NOT NULL DEFAULT 0,
                unread_user INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                last_message_at TEXT NOT NULL
            );
            CREATE UNIQUE INDEX IF NOT EXISTS idx_support_user
                ON support_conversations(user_id) WHERE user_id IS NOT NULL;
            CREATE UNIQUE INDEX IF NOT EXISTS idx_support_guest
                ON support_conversations(guest_key_hash) WHERE guest_key_hash IS NOT NULL;
            CREATE TABLE IF NOT EXISTS support_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL REFERENCES support_conversations(id),
                sender_type TEXT NOT NULL CHECK(sender_type IN ('user','admin')),
                sender_user_id INTEGER REFERENCES users(id),
                body TEXT NOT NULL,
                created_at TEXT NOT NULL,
                read_at TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_support_messages_conv
                ON support_messages(conversation_id, id);

            -- Direct client<->photographer chat (like Dubizzle): one
            -- private thread per client account + photographer profile.
            -- Signed-in users only; nobody else can read a thread.
            CREATE TABLE IF NOT EXISTS chat_conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_user_id INTEGER NOT NULL REFERENCES users(id),
                photographer_id TEXT NOT NULL REFERENCES photographers(id),
                photographer_user_id INTEGER REFERENCES users(id),
                unread_client INTEGER NOT NULL DEFAULT 0,
                unread_photographer INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                last_message_at TEXT NOT NULL,
                UNIQUE(client_user_id, photographer_id)
            );
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL REFERENCES chat_conversations(id),
                sender_user_id INTEGER NOT NULL REFERENCES users(id),
                sender_role TEXT NOT NULL CHECK(sender_role IN ('client','photographer')),
                body TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_chat_messages_conv
                ON chat_messages(conversation_id, id);

            -- Saved alerts: notify me when a new photographer matching
            -- my area/specialty joins. Notifications are created at
            -- photographer registration time, never retroactively.
            CREATE TABLE IF NOT EXISTS saved_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id),
                country TEXT NOT NULL DEFAULT '',
                city TEXT NOT NULL DEFAULT '',
                area TEXT NOT NULL DEFAULT '',
                specialty TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS alert_notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                alert_id INTEGER NOT NULL REFERENCES saved_alerts(id) ON DELETE CASCADE,
                user_id INTEGER NOT NULL REFERENCES users(id),
                photographer_id TEXT NOT NULL,
                seen INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                UNIQUE(alert_id, photographer_id)
            );
            -- Featured (paid) photographer orders. The feature ships
            -- disabled (see featured_config); rows only appear after
            -- the owner activates it and a photographer orders.
            CREATE TABLE IF NOT EXISTS featured_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                photographer_id TEXT NOT NULL REFERENCES photographers(id) ON DELETE CASCADE,
                user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
                days INTEGER NOT NULL,
                price_egp INTEGER NOT NULL,
                payment_note TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK(status IN ('pending','approved','rejected','cancelled')),
                created_at TEXT NOT NULL,
                decided_at TEXT,
                decided_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
                starts_at TEXT,
                ends_at TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_featured_orders_status
                ON featured_orders(status, id);
            """
        )

        # Migration: portfolio items can be a photo or a video.
        pcols = [r[1] for r in conn.execute("PRAGMA table_info(portfolio_items)").fetchall()]
        if pcols and "media_type" not in pcols:
            conn.execute("ALTER TABLE portfolio_items ADD COLUMN media_type TEXT DEFAULT 'photo'")

        # Migration for databases created before showcase profiles existed.
        cols = [r[1] for r in conn.execute("PRAGMA table_info(photographers)").fetchall()]
        if "is_showcase" not in cols:
            conn.execute("ALTER TABLE photographers ADD COLUMN is_showcase INTEGER DEFAULT 0")
        if "featured_until" not in cols:
            conn.execute("ALTER TABLE photographers ADD COLUMN featured_until TEXT")
        if "avatar_url" not in cols:
            # Small round profile photo shown beside the photographer's
            # name on cards, the profile and chats; empty = initial letter.
            conn.execute("ALTER TABLE photographers ADD COLUMN avatar_url TEXT DEFAULT ''")
        if "country" not in cols:
            # Existing/live photographers (incl. the six showcase profiles)
            # are Egyptian; new registrations choose their own country.
            conn.execute("ALTER TABLE photographers ADD COLUMN country TEXT NOT NULL DEFAULT 'EG'")
        conn.execute("UPDATE photographers SET country = 'EG' WHERE country IS NULL OR country = ''")
        if "specialties_json" not in cols:
            conn.execute("ALTER TABLE photographers ADD COLUMN specialties_json TEXT DEFAULT '[]'")
        # Backfill multi-specialty list from the legacy single specialty.
        import json as _json
        for _r in conn.execute("SELECT id, specialty, specialties_json FROM photographers").fetchall():
            try:
                _parsed=_json.loads(_r[2]) if _r[2] else []
            except Exception:
                _parsed=[]
            _specs=normalize_specialties(_parsed, _r[1])
            conn.execute("UPDATE photographers SET specialties_json=?, specialty=?, specialty_label=? WHERE id=?",
                         (_json.dumps(_specs), _specs[0], "، ".join(specialty_labels(_specs)), _r[0]))
        # Migration: admin-team roles. Legacy admins become 'admin';
        # the fixed owner email becomes (and stays) 'owner'.
        user_cols = [r[1] for r in conn.execute("PRAGMA table_info(users)").fetchall()]
        if "admin_role" not in user_cols:
            conn.execute("ALTER TABLE users ADD COLUMN admin_role TEXT")
        conn.execute("UPDATE users SET admin_role = 'admin' WHERE role = 'admin' AND admin_role IS NULL")
        conn.execute("UPDATE users SET admin_role = 'owner' WHERE lower(email) = ?", (OWNER_EMAIL,))
        conn.execute(
            "UPDATE users SET admin_role = 'admin' WHERE admin_role = 'owner' AND lower(email) != ?",
            (OWNER_EMAIL,),
        )

        # Migration: soft-delete/archive. Archived accounts/profiles are
        # hidden everywhere public and cannot log in, until restored or
        # permanently deleted from the admin archive.
        if "archived_at" not in user_cols:
            conn.execute("ALTER TABLE users ADD COLUMN archived_at TEXT")
        if "national_id_hash" not in user_cols:
            conn.execute("ALTER TABLE users ADD COLUMN national_id_hash TEXT DEFAULT ''")
        if "national_id_masked" not in user_cols:
            conn.execute("ALTER TABLE users ADD COLUMN national_id_masked TEXT DEFAULT ''")
        if "referral_code" not in user_cols:
            # Invite code every account (visitor or photographer) can
            # share; 5 successful signups earn the yellow badge.
            conn.execute("ALTER TABLE users ADD COLUMN referral_code TEXT DEFAULT ''")
        if "referred_by" not in user_cols:
            conn.execute("ALTER TABLE users ADD COLUMN referred_by INTEGER")
        for _u in conn.execute(
            "SELECT id FROM users WHERE referral_code IS NULL OR referral_code = ''"
        ).fetchall():
            conn.execute(
                "UPDATE users SET referral_code = ? WHERE id = ?",
                (make_referral_code(conn), _u["id"]),
            )
        if "last_seen_at" not in user_cols:
            # Presence for the admin accounts list: last authenticated
            # activity (site or app), shown only to the admin team.
            conn.execute("ALTER TABLE users ADD COLUMN last_seen_at TEXT")
        if "accounts_seen_id" not in user_cols:
            # Per-admin marker for the red "new accounts" badge on the
            # accounts square: highest user id this admin has already
            # seen in the accounts list. NULL = never opened it, so
            # the first overview seeds it to the current max (existing
            # accounts are not "new"); later registrations count up.
            conn.execute("ALTER TABLE users ADD COLUMN accounts_seen_id INTEGER")
        if "email_verified_at" not in user_cols:
            # Email confirmation code (6 digits) sent on registration.
            # Accounts that already exist when this ships are marked
            # verified so nobody old gets locked out or nagged.
            conn.execute("ALTER TABLE users ADD COLUMN email_verified_at TEXT")
            conn.execute("ALTER TABLE users ADD COLUMN email_verify_code_hash TEXT DEFAULT ''")
            conn.execute("ALTER TABLE users ADD COLUMN email_verify_expires_at TEXT")
            conn.execute("ALTER TABLE users ADD COLUMN email_verify_attempts INTEGER DEFAULT 0")
            conn.execute("ALTER TABLE users ADD COLUMN email_verify_sent_at TEXT")
            conn.execute(
                "UPDATE users SET email_verified_at = created_at "
                "WHERE email_verified_at IS NULL"
            )
        if "archived_at" not in cols:
            conn.execute("ALTER TABLE photographers ADD COLUMN archived_at TEXT")
        if "archived_with_account" not in cols:
            conn.execute("ALTER TABLE photographers ADD COLUMN archived_with_account INTEGER DEFAULT 0")
        # Migration: bookings survive photographer deletion, anonymized
        # (photographer_id becomes NULL instead of cascading away).
        _bsql = conn.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name='bookings'"
        ).fetchone()
        if _bsql and "photographer_id TEXT NOT NULL" in (_bsql[0] or ""):
            _bcols = [r[1] for r in conn.execute("PRAGMA table_info(bookings)").fetchall()]
            conn.execute("PRAGMA foreign_keys = OFF")
            conn.execute("ALTER TABLE bookings RENAME TO bookings_old_archive_migration")
            conn.execute(
                """
                CREATE TABLE bookings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    photographer_id TEXT,
                    package_id INTEGER,
                    package_name TEXT NOT NULL,
                    price_egp INTEGER NOT NULL,
                    client_user_id INTEGER,
                    client_name TEXT NOT NULL,
                    client_phone TEXT NOT NULL,
                    booking_date TEXT NOT NULL,
                    location TEXT DEFAULT '',
                    notes TEXT DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'confirmed', 'completed', 'cancelled')),
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (photographer_id) REFERENCES photographers(id) ON DELETE SET NULL,
                    FOREIGN KEY (client_user_id) REFERENCES users(id) ON DELETE SET NULL
                )
                """
            )
            _common = [c for c in _bcols if c in (
                "id", "photographer_id", "package_id", "package_name", "price_egp",
                "client_user_id", "client_name", "client_phone", "booking_date",
                "location", "notes", "status", "created_at")]
            conn.execute(
                f"INSERT INTO bookings ({', '.join(_common)}) SELECT {', '.join(_common)} FROM bookings_old_archive_migration"
            )
            conn.execute("DROP TABLE bookings_old_archive_migration")
            conn.execute("PRAGMA foreign_keys = ON")

        # Migration: historical bookings keep the photographer's name
        # after permanent deletion (owner decision: bookings stay as
        # they were, with the names of the people involved).
        _bcols = [r[1] for r in conn.execute("PRAGMA table_info(bookings)").fetchall()]
        if _bcols and "photographer_name_snapshot" not in _bcols:
            if "photographer_name" in _bcols:
                conn.execute("ALTER TABLE bookings RENAME COLUMN photographer_name TO photographer_name_snapshot")
            else:
                conn.execute("ALTER TABLE bookings ADD COLUMN photographer_name_snapshot TEXT DEFAULT ''")

        # Migration: bookings show a «حساب محذوف» label beside the
        # kept name when either side's account is deleted (archived
        # accounts are detected live; permanent deletion sets a flag
        # because the account row itself is gone).
        _bcols = [r[1] for r in conn.execute("PRAGMA table_info(bookings)").fetchall()]
        for _col in ("client_deleted", "photographer_deleted"):
            if _bcols and _col not in _bcols:
                conn.execute(f"ALTER TABLE bookings ADD COLUMN {_col} INTEGER DEFAULT 0")

        # Migration: support-chat contact details (account email for
        # signed-in users; mandatory mobile + personal email for guests).
        support_cols = [r[1] for r in conn.execute("PRAGMA table_info(support_conversations)").fetchall()]
        if "contact_email" not in support_cols:
            conn.execute("ALTER TABLE support_conversations ADD COLUMN contact_email TEXT NOT NULL DEFAULT ''")
        if "contact_phone" not in support_cols:
            conn.execute("ALTER TABLE support_conversations ADD COLUMN contact_phone TEXT NOT NULL DEFAULT ''")

        # Migration: «seen» ticks in support chat. read_at is set when
        # the other side opens the thread (user opens -> admin replies
        # seen; admin opens -> user messages seen).
        support_msg_cols = [r[1] for r in conn.execute("PRAGMA table_info(support_messages)").fetchall()]
        if support_msg_cols and "read_at" not in support_msg_cols:
            conn.execute("ALTER TABLE support_messages ADD COLUMN read_at TEXT")

        # Migration: easy profile/package management (pause/republish a
        # profile, hide a package) — existing rows stay published/active.
        if "is_published" not in cols:
            conn.execute("ALTER TABLE photographers ADD COLUMN is_published INTEGER DEFAULT 1")
        if "republished_at" not in cols:
            conn.execute("ALTER TABLE photographers ADD COLUMN republished_at TEXT")
        package_cols = [r[1] for r in conn.execute("PRAGMA table_info(packages)").fetchall()]
        if "is_active" not in package_cols:
            conn.execute("ALTER TABLE packages ADD COLUMN is_active INTEGER DEFAULT 1")

        # Migration: per-photographer portfolio-video upload limit.
        # Existing and newly registered photographers start at the
        # 50 MB default; only the owner/admin can raise it, from the
        # photographer's profile page.
        photographer_cols = [r[1] for r in conn.execute("PRAGMA table_info(photographers)").fetchall()]
        if "video_upload_limit_mb" not in photographer_cols:
            conn.execute(
                "ALTER TABLE photographers ADD COLUMN video_upload_limit_mb "
                "INTEGER NOT NULL DEFAULT 50"
            )
        conn.execute(
            "UPDATE photographers SET video_upload_limit_mb = ? "
            "WHERE video_upload_limit_mb IS NULL OR video_upload_limit_mb < ?",
            (DEFAULT_VIDEO_UPLOAD_LIMIT_MB, DEFAULT_VIDEO_UPLOAD_LIMIT_MB),
        )

        # Migration: per-photographer photo upload limit, same idea:
        # existing and newly registered photographers start at the
        # 8 MB default; only the owner/admin can raise it, from the
        # photographer's profile page.
        photographer_cols = [r[1] for r in conn.execute("PRAGMA table_info(photographers)").fetchall()]
        if "image_upload_limit_mb" not in photographer_cols:
            conn.execute(
                "ALTER TABLE photographers ADD COLUMN image_upload_limit_mb "
                "INTEGER NOT NULL DEFAULT 8"
            )
        conn.execute(
            "UPDATE photographers SET image_upload_limit_mb = ? "
            "WHERE image_upload_limit_mb IS NULL OR image_upload_limit_mb < ?",
            (DEFAULT_IMAGE_UPLOAD_LIMIT_MB, DEFAULT_IMAGE_UPLOAD_LIMIT_MB),
        )

        # Migration: ONE total storage limit per photographer (photos
        # + videos together) replacing the per-file limits. Everyone
        # starts at 50 MB total; a photographer whose per-video limit
        # the admin had already raised keeps at least that as total.
        photographer_cols = [r[1] for r in conn.execute("PRAGMA table_info(photographers)").fetchall()]
        if "storage_limit_mb" not in photographer_cols:
            conn.execute(
                "ALTER TABLE photographers ADD COLUMN storage_limit_mb "
                "INTEGER NOT NULL DEFAULT 50"
            )
            conn.execute(
                "UPDATE photographers SET storage_limit_mb = MAX(?, "
                "COALESCE(video_upload_limit_mb, ?))",
                (DEFAULT_STORAGE_LIMIT_MB, DEFAULT_STORAGE_LIMIT_MB),
            )
        conn.execute(
            "UPDATE photographers SET storage_limit_mb = ? "
            "WHERE storage_limit_mb IS NULL OR storage_limit_mb < ?",
            (DEFAULT_STORAGE_LIMIT_MB, DEFAULT_STORAGE_LIMIT_MB),
        )

        # Default platform settings
        defaults = {
            "brand_name": "كادر",
            "brand_subtitle": "منصة المصورين",
            "currency": "EGP",
            "theme": "bronze",
            # Support WhatsApp number (international digits). Empty by
            # default: the WhatsApp button stays hidden until the admin
            # sets the platform number in settings. No number in code.
            "support_whatsapp": "",
            # Featured photographers: prepared but NOT activated.
            "featured_enabled": "0",
            "featured_plans_json": json_lib.dumps(FEATURED_DEFAULT_PLANS),
        }
        for k, v in defaults.items():
            conn.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))

        # Demo data/accounts are opt-in only (local trials). Production
        # deploys get no known-password accounts unless KADR_SEED_DEMO=1.
        if env_flag("KADR_SEED_DEMO"):
            ensure_demo_admin(conn)
            count = conn.execute("SELECT COUNT(*) FROM photographers").fetchone()[0]
            if count == 0:
                seed_data(conn)

        # Showcase profiles are separate from demo mode: sample photographer
        # profiles/packages/portfolio only — no login accounts, no known
        # passwords, booking disabled (see seed_data(showcase=True)). Safe
        # for a fresh production launch until real photographers join.
        # Idempotent per photographer.
        if env_flag("KADR_SEED_SHOWCASE"):
            seed_data(conn, showcase=True)

        # Optional contact number for showcase profiles, from the server
        # environment only (KADR_SHOWCASE_PHONE). Applied after seeding so
        # both new and pre-existing showcase profiles are updated in place.
        apply_showcase_phone(conn)

        # Real admin from environment (create/update/rotate), then the
        # explicit demo-account kill switch for pre-existing databases.
        env_admin_email = ensure_env_admin(conn)
        if env_flag("KADR_DISABLE_DEMO_ACCOUNTS"):
            disable_demo_accounts(conn, keep_email=env_admin_email)


SHOWCASE_BIO_PREFIX = "بروفايل عرض مبدئي مؤقت لتوضيح شكل المنصة — الحجز والتواصل غير متاحين بعد. "


def seed_data(conn: sqlite3.Connection, showcase: bool = False):
    """Seed sample photographers.

    showcase=False (demo mode, local only): also creates demo login
    accounts, reviews, busy dates and a sample booking.
    showcase=True (KADR_SEED_SHOWCASE=1): profiles/packages/portfolio
    only — no user accounts at all, not verified, bio clearly marked as a
    temporary showcase, and bookings/reviews are rejected for these
    profiles. Seeded with no phone number; apply_showcase_phone() then
    stamps the optional KADR_SHOWCASE_PHONE env number on them. Existing
    photographers (by id) are left
    completely untouched, so re-running never duplicates or overwrites
    admin edits/bookings.
    """
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    today = datetime.now(timezone.utc).date()

    if not showcase:
        # Demo Client Account
        conn.execute(
            "INSERT OR IGNORE INTO users (name, email, password_hash, role, phone, created_at, email_verified_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("أحمد العميل", "client@kadr.demo", hash_password("123456"), "client", "010 5555 1234", now, now),
        )

    seed_photographers = [
        {
            "id": "youssef-mansoury",
            "email": "youssef@kadr.demo",
            "name": "يوسف المنصوري",
            "specialty": "weddings",
            "city": "القاهرة",
            "area": "التجمع الخامس",
            "phone_display": "010 2847 9315",
            "phone_raw": "201028479315",
            "years_exp": 8,
            "shoots_completed": 215,
            "response_time": "خلال ساعة",
            "verified": 1,
            "bio": "مصور أفراح وكتب كتاب بأسلوب وثائقي دافئ يركز على اللحظات العفوية والإضاءة الطبيعية في الأماكن التاريخية والفنادق المفتوحة.",
            "gear": "Sony A7R V, FE 85mm f/1.4 GM, FE 35mm f/1.4 GM, Godox AD400Pro",
            "cover": "./assets/wedding_hero.webp",
            "portfolio": [
                ("./assets/wedding_hero.webp", "جلسة فرح كلاسيكية — القاهرة التاريخية"),
                ("./assets/wedding_detail.webp", "تفاصيل العروسين وسط إضاءة الغروب"),
                ("./assets/wedding_bw.webp", "تعديل فيلمي أبيض وأسود كلاسيكي"),
                ("./assets/wedding_film.webp", "درجات لونية دافئة بطابع سينمائي"),
            ],
            "packages": [
                ("باقة كتب الكتاب", 4500, "3 ساعات", 0, ["100 صورة معدلة بالكامل بأعلى جودة", "تغطية كتب الكتاب وجلسة تصوير العروسين", "رابط تسليم سحابي خلال 5 أيام عمل", "مصور مساعد لتنظيم الإضاءة"]),
                ("باقة الفرح الكاملة", 9500, "8 ساعات", 1, ["300 صورة معدلة باحترافية", "فوتوسيشن خارجي قبل الحفل + تغطية الحفل", "ألبوم مطبوع فاخر 30×40 سم", "تسليم أولي (20 صورة) خلال 48 ساعة"]),
                ("باقة VIP مع فيديو", 16500, "يوم كامل", 0, ["500 صورة + تغطية بمصورَين", "برومو فيديو سينمائي 3 دقائق", "ألبومين (للعروسين والأهل)", "تسليم كامل خلال 7 أيام"]),
            ],
            "reviews": [
                ("أحمد ومحمود سالم", 5, "2026-11-18", "تعامل راقٍ جداً والتزام بالمواعيد، الصور طلعت طبيعية ودافئة بشكل فاق توقعاتنا."),
                ("ندى حسن", 5, "2026-10-29", "أكتر حاجة عجبتني إنه بيسيبكم على طبيعتكم فالصور بتطلع حقيقية ومش مصطنعة."),
                ("كريم فؤاد", 4, "2026-10-02", "جودة ممتازة وتسليم سريع، السعر واضح من البداية من غير أي مصاريف مفاجئة."),
            ],
        },
        {
            "id": "salma-abdelrahman",
            "email": "salma@kadr.demo",
            "name": "سلمى عبدالرحمن",
            "specialty": "portrait",
            "city": "الإسكندرية",
            "area": "كفر عبده",
            "phone_display": "012 7610 4482",
            "phone_raw": "201276104482",
            "years_exp": 6,
            "shoots_completed": 184,
            "response_time": "خلال ساعتين",
            "verified": 1,
            "bio": "مصورة بورتريه وبراندات أزياء محلية، أعمل على إظهار الشخصية والهوية البصرية بإضاءة ناعمة وزوايا مجلات عصرية.",
            "gear": "Canon EOS R5, RF 50mm f/1.2L, RF 28-70mm f/2L, Profoto B10",
            "cover": "./assets/portrait_hero.webp",
            "portfolio": [
                ("./assets/portrait_hero.webp", "إطلالة تحريرية على بحر الإسكندرية"),
                ("./assets/portrait_detail.webp", "بورتريه مقرب بإضاءة طبيعية ناعمة"),
                ("./assets/portrait_bw.webp", "نسخة مونكروم فنية للكتالوج"),
                ("./assets/portrait_film.webp", "معالجة لونية دافئة بطابع فيلم"),
            ],
            "packages": [
                ("جلسة بورتريه شخصية", 1800, "ساعتان", 0, ["25 صورة معدلة بدقة عالية", "تغيير إطلالتين (Outfits)", "اختيار لوكيشن خارجي أو ستوديو", "تسليم خلال 3 أيام عمل"]),
                ("باقة صناع المحتوى", 3400, "4 ساعات", 1, ["60 صورة جاهزة للسوشيال ميديا", "4 إطلالات مختلفة + توجيه كامل", "نسخ مقصوصة للريلز والقصص", "تسليم خلال 4 أيام عمل"]),
                ("تصوير كولكشن فاشون", 7800, "يوم تصوير", 0, ["120 صورة لوك بوك وإعلانات", "تجهيز الإضاءة ومساعد ستايلنج", "ترخيص استخدام تجاري كامل", "تسليم أولي خلال 48 ساعة"]),
            ],
            "reviews": [
                ("لينا الشافعي", 5, "2026-11-24", "سلمى بتريحك جداً قدام الكاميرا، أول مرة أحب كل صوري في السيشن بدون استثناء!"),
                ("براند رمال", 5, "2026-11-05", "صوّرنا معاها كولكشن الشتاء والمبيعات زادت بشكل ملحوظ بسبب نقاء الصور."),
            ],
        },
        {
            "id": "karim-shennawy",
            "email": "karim@kadr.demo",
            "name": "كريم الشناوي",
            "specialty": "products",
            "city": "الجيزة",
            "area": "الشيخ زايد",
            "phone_display": "010 9532 1170",
            "phone_raw": "201095321170",
            "years_exp": 7,
            "shoots_completed": 310,
            "response_time": "خلال 30 دقيقة",
            "verified": 1,
            "bio": "ستوديو متخصص في تصوير المنتجات الفاخرة، العطور، الأطعمة، ومتاجر التجارة الإلكترونية مع عناية دقيقة بالخامات والانعكاسات.",
            "gear": "Fujifilm GFX 100S, GF 120mm Macro, GF 80mm f/1.7, Godox QT600II",
            "cover": "./assets/product_hero.webp",
            "portfolio": [
                ("./assets/product_hero.webp", "تصوير إعلاني لعطر على حجر الترافرتين"),
                ("./assets/product_detail.webp", "لقطة ماكرو للزجاج والانعكاسات الضوئية"),
                ("./assets/product_bw.webp", "تباين أحادي لإبراز ملمس الخامة"),
                ("./assets/product_film.webp", "تكوين تجاري بألوان برونزية دافئة"),
            ],
            "packages": [
                ("باقة المتجر الصغير", 2500, "10 منتجات", 0, ["20 صورة بخلفية نظيفة أو ديكور بسيط", "إزالة الانعكاسات وتنسيق الإضاءة", "مقاسات جاهزة للمتجر وإنستجرام", "تسليم خلال 3 أيام عمل"]),
                ("باقة الحملة الإعلانية", 5500, "25 صورة إبداعية", 1, ["إكسسوارات وديكور مخصص", "معالجة ريتاتش إعلاني متقدم", "صلاحية استخدام في الإعلانات الممولة", "مراجعة أولية مع العميل"]),
                ("إنتاج شهري للبراندات", 11000, "شهرياً", 0, ["50 صورة منتج ولايف ستايل", "مقطعا فيديو قصيران للمنتجات", "أولوية في مواعيد الاستوديو", "تسليم على دفعتين"]),
            ],
            "reviews": [
                ("دار عطور العنبر", 5, "2026-12-01", "أعلى مستوى تفاصيل في الزجاج والظلال اتعاملنا معاه في مصر. دقة وتنظيم رائع."),
                ("محمد الجندي", 5, "2026-11-12", "استلمت الصور جاهزة للمتجر الإلكتروني بجودة عالية جداً."),
            ],
        },
        {
            "id": "mariam-hossam",
            "email": "mariam@kadr.demo",
            "name": "مريم حسام",
            "specialty": "family",
            "city": "القاهرة",
            "area": "المعادي",
            "phone_display": "011 4208 6693",
            "phone_raw": "201142086693",
            "years_exp": 5,
            "shoots_completed": 162,
            "response_time": "خلال ساعة",
            "verified": 1,
            "bio": "جلسات منزلية وفي الحدائق للعائلات والأطفال حديثي الولادة بإضاءة طبيعية هادئة تحفظ ذكريات البيت بكل صدق ودفء.",
            "gear": "Nikon Z8, NIKKOR Z 35mm f/1.4, NIKKOR Z 85mm f/1.8, Natural Light Kit",
            "cover": "./assets/family_hero.webp",
            "portfolio": [
                ("./assets/family_hero.webp", "جلسة عائلية منزلية في إضاءة الصباح"),
                ("./assets/family_detail.webp", "ضحكات ولحظات عفوية مع الأطفال"),
                ("./assets/family_bw.webp", "ذكريات كلاسيكية بالأبيض والأسود"),
                ("./assets/family_film.webp", "تلوين كريمي دافئ وناعم"),
            ],
            "packages": [
                ("جلسة ميني عائلية", 1600, "ساعة واحدة", 0, ["20 صورة معدلة بألوان هادئة", "مناسبة للآباء مع طفل أو طفلين", "إمكانية التصوير في منزلك", "تسليم خلال 4 أيام"]),
                ("باقة الذكريات الكاملة", 2900, "ساعتان ونصف", 1, ["45 صورة معدلة بالكامل", "شاملة العائلة الكبيرة", "10 صور مطبوعة مقاس 15×20 سم", "ألبوم رقمي سريع"]),
                ("باقة البيبي + العائلة", 4200, "3 ساعات مرنة", 0, ["60 صورة مع استراحات مريحة للطفل", "إكسسوارات ألوان محايدة معقمة", "ألبوم مطبوع صغير هدية", "تسليم خلال 5 أيام"]),
            ],
            "reviews": [
                ("هبة طارق", 5, "2026-11-28", "صبورة جداً مع الأطفال وعرفت تاخد ضحكات طبيعية من غير ما الولد يمل خالص."),
                ("رامي عادل", 4, "2026-10-14", "الصور في البيت طلعت أحلى بكتير من الاستوديو. بالتأكيد هنكرر التجربة."),
            ],
        },
        {
            "id": "omar-farouk",
            "email": "omar@kadr.demo",
            "name": "عمر فاروق",
            "specialty": "architecture",
            "city": "الساحل الشمالي",
            "area": "سيدي عبدالرحمن",
            "phone_display": "015 5190 3844",
            "phone_raw": "201551903844",
            "years_exp": 9,
            "shoots_completed": 142,
            "response_time": "خلال ساعتين",
            "verified": 1,
            "bio": "تصوير معماري وفندقي للفيلات والمنتجعات وشركات التطوير العقاري بتقنيات HDR متوازنة وإضاءة الشفق الأزرق.",
            "gear": "Sony A7 IV, FE 12-24mm f/2.8 GM, TS-E 24mm Tilt-Shift, DJI Mavic 3 Pro",
            "cover": "./assets/arch_hero.webp",
            "portfolio": [
                ("./assets/arch_hero.webp", "فيلا ساحلية وقت الشفق مع المسبح"),
                ("./assets/arch_detail.webp", "تفاصيل الواجهة المائية والخطوط المعمارية"),
                ("./assets/arch_bw.webp", "دراسة معمارية بالأبيض والأسود"),
                ("./assets/arch_film.webp", "تناغم الإضاءة الدافئة والخشب الطبيعي"),
            ],
            "packages": [
                ("شقة أو وحدة سكنية", 3000, "ساعتان", 0, ["18 صورة داخلية بتصحيح خطوط", "معالجة HDR متوازنة", "مناسبة للإعلانات العقارية", "تسليم خلال 48 ساعة"]),
                ("فيلا فاخرة (مع درون)", 6500, "4 ساعات", 1, ["35 صورة داخلية وخارجية وشفق", "8 لقطات جوية بالدرون", "ترتيب الأثاث البسيط", "تسليم خلال 3 أيام"]),
                ("تغطية منتجع أو مشروع", 14500, "يومين عمل", 0, ["70 صورة معمارية وفندقية شاملة", "فيديو جولة عقارية 4K", "ترخيص إعلاني كامل", "تسليم منظم حسب المرافق"]),
            ],
            "reviews": [
                ("المهندس وائل زكي", 5, "2026-11-19", "عمر بيفهم الزوايا المعمارية والخطوط المستقيمة صح، صور المشروع اتباعت بيها الوحدات بسرعة."),
                ("ساحل فيلاز", 5, "2026-09-22", "لقطات الغروب والدرون كانت خرافية والتزام عالي جداً بالجدول."),
            ],
        },
        {
            "id": "nour-tarek",
            "email": "nour@kadr.demo",
            "name": "نورالدين طارق",
            "specialty": "events",
            "city": "شرم الشيخ",
            "area": "خليج نعمة",
            "phone_display": "010 6621 5098",
            "phone_raw": "201066215098",
            "years_exp": 6,
            "shoots_completed": 198,
            "response_time": "خلال ساعة",
            "verified": 1,
            "bio": "تغطية سينمائية للمؤتمرات، حفلات العشاء الخاصة، الفعاليات السياحية وتجمعات الشركات في شرم الشيخ والقاهرة والجونة.",
            "gear": "Sony A7S III, Sony A7 IV, 24-70mm f/2.8 GM II, 70-200mm f/2.8 GM II",
            "cover": "./assets/events_hero.webp",
            "portfolio": [
                ("./assets/events_hero.webp", "حفل عشاء خاص تحت أضواء الجبل والبحر"),
                ("./assets/events_detail.webp", "أجواء الضيوف وتفاصيل الطاولة المضيئة"),
                ("./assets/events_bw.webp", "توثيق ليلي بأسلوب الصحافة المصورة"),
                ("./assets/events_film.webp", "أجواء شفقية دافئة بالبحر الأحمر"),
            ],
            "packages": [
                ("تغطية فعالية قصيرة", 3800, "3 ساعات", 0, ["100 صورة معدلة جاهزة للنشر", "تغطية المتحدثين والضيوف", "تسليم سريع خلال 48 ساعة", "نسخ للصحافة والسوشيال"]),
                ("باقة المؤتمرات والحفلات", 7200, "6 ساعات", 1, ["220 صورة تغطية شاملة", "إرسال 15 صورة فورية أثناء الفعالية", "إضاءة إضافية", "رابط معرض خاص للعميل"]),
                ("باقة الفعاليات الكبرى", 15000, "يوم كامل", 0, ["400+ صورة بفريق مصورَين", "ملخص فيديو Highlights 90 ثانية", "أرشفة عالية الدقة لمدة سنة", "إمكانية السفر لجميع المحافظات"]),
            ],
            "reviews": [
                ("شركة أفق للفعاليات", 5, "2026-12-03", "اشتغلنا مع نور في 4 مؤتمرات السنة دي، دايماً حاضر في اللحظة الصح وبعتلنا الصور في نفس الليلة."),
                ("دينا مجدي", 5, "2026-10-17", "تصويره لحفلة العشاء على البحر طلع كأنه فيلم. الألوان والجو العام تحفة."),
            ],
        },
    ]

    import json
    for idx, p in enumerate(seed_photographers):
        if conn.execute("SELECT id FROM photographers WHERE id = ?", (p["id"],)).fetchone():
            continue  # idempotent: never duplicate or overwrite existing data
        user_id = None
        if not showcase:
            cur = conn.execute(
                "INSERT INTO users (name, email, password_hash, role, phone, created_at, email_verified_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (p["name"], p["email"], hash_password("123456"), "photographer", p["phone_display"], now, now),
            )
            user_id = cur.lastrowid
        conn.execute(
            """
            INSERT INTO photographers
            (id, user_id, name, specialty, specialty_label, specialties_json, country, city, area, phone_display, phone_raw,
             years_exp, shoots_completed, response_time, verified, is_showcase, bio, gear, cover_url, created_at)
            VALUES (?, ?, ?, ?, ?, ?, 'EG', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                p["id"],
                user_id,
                p["name"],
                p["specialty"],
                CATEGORY_LABELS[p["specialty"]],
                json.dumps([p["specialty"]]),
                p["city"],
                p["area"],
                # Showcase profiles seed with no number; the optional
                # KADR_SHOWCASE_PHONE env value is applied afterwards.
                SHOWCASE_NO_PHONE_DISPLAY if showcase else p["phone_display"],
                "" if showcase else p["phone_raw"],
                p["years_exp"],
                p["shoots_completed"],
                p["response_time"],
                0 if showcase else p["verified"],
                1 if showcase else 0,
                (SHOWCASE_BIO_PREFIX + p["bio"]) if showcase else p["bio"],
                p["gear"],
                p["cover"],
                now,
            ),
        )
        for img_url, title in p["portfolio"]:
            conn.execute(
                "INSERT INTO portfolio_items (photographer_id, image_url, title, created_at) VALUES (?, ?, ?, ?)",
                (p["id"], img_url, title, now),
            )
        for pk_name, price, dur, feat, feats in p["packages"]:
            conn.execute(
                "INSERT INTO packages (photographer_id, name, price_egp, duration, featured, features_json) VALUES (?, ?, ?, ?, ?, ?)",
                (p["id"], pk_name, price, dur, feat, json.dumps(feats, ensure_ascii=False)),
            )
        # No fabricated reviews or availability on showcase profiles.
        for author, rating, dt, comment in ([] if showcase else p["reviews"]):
            conn.execute(
                "INSERT INTO reviews (photographer_id, author, rating, comment, created_at) VALUES (?, ?, ?, ?, ?)",
                (p["id"], author, rating, comment, dt),
            )
        if not showcase:
            # Seed a couple of busy dates for realistic availability calendar
            busy_d1 = (today + timedelta(days=3 + idx)).isoformat()
            busy_d2 = (today + timedelta(days=9 + idx)).isoformat()
            conn.execute(
                "INSERT OR IGNORE INTO availability (photographer_id, date, status, note) VALUES (?, ?, 'busy', ?)",
                (p["id"], busy_d1, "حجز خارجي"),
            )
            conn.execute(
                "INSERT OR IGNORE INTO availability (photographer_id, date, status, note) VALUES (?, ?, 'busy', ?)",
                (p["id"], busy_d2, "يوم راحة"),
            )

    if showcase:
        return
    # Seed one sample booking for the demo client and first photographer
    sample_date = (today + timedelta(days=14)).isoformat()
    client_row = conn.execute("SELECT id FROM users WHERE email = 'client@kadr.demo'").fetchone()
    pkg_row = conn.execute("SELECT id, name, price_egp FROM packages WHERE photographer_id = 'youssef-mansoury' AND featured = 1").fetchone()
    if client_row and pkg_row:
        conn.execute(
            """
            INSERT INTO bookings
            (photographer_id, package_id, package_name, price_egp, client_user_id, client_name, client_phone, booking_date, location, notes, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'confirmed', ?)
            """,
            (
                "youssef-mansoury",
                pkg_row["id"],
                pkg_row["name"],
                pkg_row["price_egp"],
                client_row["id"],
                "أحمد العميل",
                "010 5555 1234",
                sample_date,
                "القاهرة الجديدة",
                "فوتوسيشن قبل الفرح بساعتين في حديقة الفندق",
                now,
            ),
        )
        conn.execute(
            "INSERT OR IGNORE INTO availability (photographer_id, date, status, note) VALUES (?, ?, 'booked', ?)",
            ("youssef-mansoury", sample_date, "حجز مؤكد"),
        )



# The six stock images that used to be assigned as every new real
# photographer's cover (by first specialty), so all wedding
# photographers showed the same wedding photo, etc. They are only
# for the temporary showcase profiles now; a real photographer's
# cover/slider comes from the photos they uploaded themselves.
STOCK_COVER_URLS = {
    "./assets/wedding_hero.webp",
    "./assets/portrait_hero.webp",
    "./assets/product_hero.webp",
    "./assets/family_hero.webp",
    "./assets/arch_hero.webp",
    "./assets/events_hero.webp",
}


def own_cover_photos(conn: sqlite3.Connection, pid: str, is_showcase: bool) -> list[str]:
    """The photographer's own uploaded photos, newest first (max 10).

    Stock images auto-inserted at registration are excluded for real
    photographers; showcase profiles keep their seeded gallery.
    """
    rows = conn.execute(
        "SELECT image_url, media_type FROM portfolio_items WHERE photographer_id = ? ORDER BY id DESC",
        (pid,),
    ).fetchall()
    photos = []
    for x in rows:
        url = x["image_url"] or ""
        mtype = x["media_type"] if "media_type" in x.keys() and x["media_type"] in ("photo", "video") else media_type_for_url(url)
        if mtype != "photo" or not url:
            continue
        if not is_showcase and url in STOCK_COVER_URLS:
            continue
        if url not in photos:
            photos.append(url)
        if len(photos) >= 10:
            break
    return photos


def serialize_photographer(conn: sqlite3.Connection, row: sqlite3.Row, include_details: bool = False, include_hidden_packages: bool = False, include_visit_stats: bool = False, include_storage_limit: bool = False, include_email: bool = False) -> dict[str, Any]:
    import json

    pid = row["id"]
    rev_stats = conn.execute(
        "SELECT COUNT(*) AS cnt, COALESCE(AVG(rating), 5.0) AS avg_r FROM reviews WHERE photographer_id = ?",
        (pid,),
    ).fetchone()
    min_pkg = conn.execute(
        "SELECT COALESCE(MIN(price_egp), 0) AS mp FROM packages WHERE photographer_id = ? AND COALESCE(is_active, 1) = 1",
        (pid,),
    ).fetchone()
    featured_until = featured_active_until(row, featured_config(conn)["enabled"])
    is_showcase = bool(row["is_showcase"]) if "is_showcase" in row.keys() else False
    cover_photos = own_cover_photos(conn, pid, is_showcase)
    data = {
        "id": pid,
        "user_id": row["user_id"],
        "name": row["name"],
        "specialty": specialties_from_row(row)[0],
        "specialties": specialties_from_row(row),
        "specialties_labels": specialty_labels(specialties_from_row(row)),
        "specialty_label": "، ".join(specialty_labels(specialties_from_row(row))),
        "country": (row["country"] if "country" in row.keys() else None) or DEFAULT_COUNTRY,
        "country_name": COUNTRY_BY_CODE.get((row["country"] if "country" in row.keys() else None) or DEFAULT_COUNTRY, COUNTRY_BY_CODE[DEFAULT_COUNTRY])["name"],
        "currency": COUNTRY_BY_CODE.get((row["country"] if "country" in row.keys() else None) or DEFAULT_COUNTRY, COUNTRY_BY_CODE[DEFAULT_COUNTRY])["currency"],
        "dial_code": COUNTRY_BY_CODE.get((row["country"] if "country" in row.keys() else None) or DEFAULT_COUNTRY, COUNTRY_BY_CODE[DEFAULT_COUNTRY])["dial_code"],
        "city": row["city"],
        "area": row["area"] or "",
        "phone_display": row["phone_display"],
        "phone_raw": row["phone_raw"],
        "years_exp": row["years_exp"],
        "shoots_completed": row["shoots_completed"],
        "response_time": row["response_time"],
        "verified": bool(row["verified"]),
        **cooperative_info(conn, row["user_id"], "photographer"),
        "is_featured": bool(featured_until),
        "featured_until": featured_until,
        "is_showcase": bool(row["is_showcase"]) if "is_showcase" in row.keys() else False,
        "archived": bool(row["archived_at"]) if "archived_at" in row.keys() else False,
        "archived_at": row["archived_at"] if "archived_at" in row.keys() else None,
        # Booking is open immediately for every real photographer,
        # verified or not; only temporary showcase profiles are closed.
        "booking_open": not (bool(row["is_showcase"]) if "is_showcase" in row.keys() else False),
        "is_published": bool(row["is_published"]) if "is_published" in row.keys() and row["is_published"] is not None else True,
        "republished_at": row["republished_at"] if "republished_at" in row.keys() else None,
        "created_at": row["created_at"],
        "bio": row["bio"],
        "gear": [g.strip() for g in (row["gear"] or "").split(",") if g.strip()],
        # Cover/slider: the photographer's own uploaded photos, never
        # the shared stock image. Falls back to their avatar, then ""
        # (the UI shows their initial). Showcase keeps its seeded cover.
        "cover_photos": cover_photos,
        "cover": cover_photos[0] if cover_photos else (
            row["cover_url"] if is_showcase else ((row["avatar_url"] or "") if "avatar_url" in row.keys() else "")
        ),
        "avatar_url": (row["avatar_url"] or "") if "avatar_url" in row.keys() else "",
        # QR code is generated automatically from the profile link, so
        # every photographer (new or existing) has one from day one.
        "qr_url": f"/api/photographers/{pid}/qr.svg",
        # No reviews yet (e.g. showcase profiles) must not read as 5.0.
        "rating": round(float(rev_stats["avg_r"]), 1) if rev_stats["cnt"] else 0,
        "review_count": int(rev_stats["cnt"]),
        "min_price_egp": int(min_pkg["mp"]),
    }
    if include_email:
        # Account email for the admin dashboard photographers list
        # only (owner request: see + copy the email from the list).
        # Never on the public list/profile, so login emails are not
        # harvested by visitors.
        u = conn.execute("SELECT email FROM users WHERE id = ?", (row["user_id"],)).fetchone()
        data["email"] = (u["email"] if u else "") or ""
    if include_visit_stats:
        # Only for the photographer's own dashboard: how many people
        # opened their profile. Never sent on the public profile.
        data["profile_visits"] = profile_visit_stats(conn, pid)
    if include_storage_limit or include_hidden_packages:
        # Private allocation: sent to the photographer themself (their
        # dashboard responses carry hidden packages) and to the
        # owner/admin opening the profile, never to public visitors.
        state = photographer_storage_state(conn, pid, row)
        data["storage_limit_mb"] = state["storage_limit_mb"]
        data["storage_used_mb"] = state["storage_used_mb"]
        data["storage_remaining_mb"] = state["storage_remaining_mb"]
    if include_details:
        p_items = conn.execute(
            "SELECT id, image_url, title, created_at, media_type FROM portfolio_items WHERE photographer_id = ? ORDER BY id DESC",
            (pid,),
        ).fetchall()
        pkgs = conn.execute(
            "SELECT id, name, price_egp, duration, featured, features_json, COALESCE(is_active, 1) AS is_active FROM packages "
            "WHERE photographer_id = ?" + ("" if include_hidden_packages else " AND COALESCE(is_active, 1) = 1") +
            " ORDER BY price_egp ASC",
            (pid,),
        ).fetchall()
        revs = conn.execute(
            "SELECT r.id, r.author, r.rating, r.comment, r.created_at, "
            "(SELECT COUNT(*) FROM users ru WHERE ru.referred_by = r.user_id AND ru.archived_at IS NULL) AS author_referrals "
            "FROM reviews r WHERE r.photographer_id = ? ORDER BY r.id DESC",
            (pid,),
        ).fetchall()
        avails = conn.execute(
            "SELECT date, status, note FROM availability WHERE photographer_id = ? ORDER BY date ASC",
            (pid,),
        ).fetchall()
        data["portfolio"] = [
            {"id": x["id"], "src": x["image_url"], "title": x["title"], "created_at": x["created_at"],
             "media_type": (x["media_type"] if "media_type" in x.keys() and x["media_type"] in ("photo", "video")
                            else media_type_for_url(x["image_url"]))}
            for x in p_items
            if is_showcase or x["image_url"] not in STOCK_COVER_URLS
        ]
        data["packages"] = [
            {
                "id": x["id"],
                "name": x["name"],
                "price_egp": int(x["price_egp"]),
                "duration": x["duration"],
                "featured": bool(x["featured"]),
                "is_active": bool(x["is_active"]),
                "features": json.loads(x["features_json"] or "[]"),
            }
            for x in pkgs
        ]
        data["reviews"] = [
            {"id": x["id"], "author": x["author"], "rating": int(x["rating"]), "comment": x["comment"], "date": x["created_at"],
             **{"author_" + k: v for k, v in cooperative_info_from_count(
                 int(x["author_referrals"] or 0), "client").items()}}
            for x in revs
        ]
        data["availability"] = [
            {"date": x["date"], "status": x["status"], "note": x["note"]}
            for x in avails
        ]
    return data


# ---- FastAPI App ----
# Interactive API docs are disabled in production: they hand attackers a
# map of every endpoint for free. The website and app never use them.
app = FastAPI(title="Kadr Photographers API", version="2.0.0",
              docs_url=None, redoc_url=None, openapi_url=None)
# CORS is limited to the site itself (plus local development). The
# native app does not use CORS; a future custom domain can be added
# through KADR_CORS_ORIGINS (comma-separated) without a code change.
_cors_origins = [
    origin.strip() for origin in os.environ.get(
        "KADR_CORS_ORIGINS",
        "https://kadrplatform.pythonanywhere.com,"
        "http://localhost:8000,http://127.0.0.1:8000",
    ).split(",") if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


# ---- Attack / abuse protection ----
# Per-visitor rate limits, login lockout, request-size caps and
# security headers. A visitor is identified only by an HMAC
# fingerprint of their address (keyed with a per-process random
# secret unless KADR_SECURITY_SECRET is set); the raw IP address is
# never stored, logged or written to the database. Buckets live in
# memory, which fits the single free-hosting worker; a restart simply
# clears them. Limits are deliberately generous for shared mobile
# networks (many real users can share one public address) while still
# stopping one source from hammering the site, guessing passwords,
# spamming bookings/messages or flooding uploads. This blunts small
# attacks and abuse; a large distributed flood still needs a CDN /
# WAF (e.g. Cloudflare) in front of a custom domain.
_SECURITY_SECRET = (
    os.environ.get("KADR_SECURITY_SECRET") or secrets.token_hex(32)
).encode("utf-8")

# name -> (max requests, window seconds) per visitor fingerprint.
RATE_LIMITS = {
    "static": (600, 60),
    "api_read": (300, 60),
    "api_write": (120, 60),
    "login": (60, 600),
    "register": (30, 3600),
    "booking": (20, 3600),
    "review": (20, 3600),
    "message_minute": (20, 60),
    "message_hour": (120, 3600),
    "upload": (60, 3600),
    # Real-time visitor heartbeat is every 5s per open page/app, and
    # many real users can share one public address.
    "visit": (3600, 3600),
    "email_verify": (10, 3600),
    "email_resend": (5, 3600),
}
LOGIN_MAX_FAILURES = 8
LOGIN_LOCKOUT_SECONDS = 900
MAX_JSON_BODY_BYTES = 1 * 1024 * 1024

_rate_buckets: dict[str, deque] = {}
_login_failures: dict[str, deque] = {}
_security_lock = threading.Lock()


def _client_address(scope) -> str:
    client = scope.get("client") or ("", 0)
    address = str(client[0] or "")
    # Behind the hosting load balancer the direct peer is a private
    # proxy address and the real visitor is the last X-Forwarded-For
    # entry (appended by the balancer, so a visitor cannot forge it
    # by sending their own header). Direct public peers are used as-is.
    try:
        is_private_peer = ipaddress.ip_address(address).is_private
    except ValueError:
        is_private_peer = False
    if is_private_peer or os.environ.get("KADR_TRUST_PROXY") == "1":
        for name, value in scope.get("headers") or []:
            if name.lower() == b"x-forwarded-for":
                forwarded = value.decode("latin-1").split(",")[-1].strip()
                if forwarded:
                    return forwarded
    return address or "unknown"


def visitor_fingerprint(scope) -> str:
    """Hashed visitor identity; the raw address never leaves here."""
    return hmac.new(
        _SECURITY_SECRET, _client_address(scope).encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()[:32]


def _rate_rules(method: str, path: str) -> list[str]:
    if path == "/api/health" or method == "OPTIONS":
        return []
    if method == "POST" and path == "/api/auth/login":
        return ["login", "api_write"]
    if method == "POST" and path == "/api/auth/register":
        return ["register", "api_write"]
    if method == "POST" and path == "/api/bookings":
        return ["booking", "api_write"]
    if method == "POST" and path.startswith("/api/photographers/") and path.endswith("/reviews"):
        return ["review", "api_write"]
    if method == "POST" and (
        path == "/api/support/messages"
        or (path.startswith("/api/chat/conversations/") and path.endswith("/messages"))
    ):
        return ["message_minute", "message_hour", "api_write"]
    if method == "POST" and path == "/api/upload":
        return ["upload", "api_write"]
    if method == "POST" and path == "/api/visit":
        return ["visit", "api_write"]
    if method == "POST" and path.startswith("/api/photographers/") and path.endswith("/visit"):
        return ["visit", "api_write"]
    if method == "POST" and path == "/api/auth/email-verification/verify":
        return ["email_verify", "api_write"]
    if method == "POST" and path == "/api/auth/email-verification/resend":
        return ["email_resend", "api_write"]
    if path.startswith("/api/"):
        return ["api_read"] if method in ("GET", "HEAD") else ["api_write"]
    return ["static"]


def _check_rate_limit(fingerprint: str, method: str, path: str):
    """Return (rule, retry_after_seconds) when a limit is exceeded."""
    now = time.monotonic()
    with _security_lock:
        # Opportunistic cleanup so buckets cannot grow without bound.
        if len(_rate_buckets) > 20000:
            for key in [k for k, v in _rate_buckets.items() if not v]:
                del _rate_buckets[key]
        for rule in _rate_rules(method, path):
            limit, window = RATE_LIMITS[rule]
            bucket = _rate_buckets.setdefault(f"{rule}:{fingerprint}", deque())
            while bucket and bucket[0] <= now - window:
                bucket.popleft()
            if len(bucket) >= limit:
                return rule, max(1, int(bucket[0] + window - now) + 1)
        for rule in _rate_rules(method, path):
            _rate_buckets[f"{rule}:{fingerprint}"].append(now)
    return None


def _login_failure_key(request: Request, email: str) -> str:
    return hmac.new(
        _SECURITY_SECRET,
        f"login:{visitor_fingerprint(request.scope)}:{email}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()[:32]


def _login_lockout_retry(key: str):
    now = time.monotonic()
    with _security_lock:
        failures = _login_failures.get(key)
        if not failures:
            return None
        while failures and failures[0] <= now - LOGIN_LOCKOUT_SECONDS:
            failures.popleft()
        if len(failures) >= LOGIN_MAX_FAILURES:
            return max(1, int(failures[0] + LOGIN_LOCKOUT_SECONDS - now) + 1)
    return None


def _record_login_failure(key: str) -> None:
    with _security_lock:
        _login_failures.setdefault(key, deque()).append(time.monotonic())


def _clear_login_failures(key: str) -> None:
    with _security_lock:
        _login_failures.pop(key, None)


def _security_headers(scope) -> list[tuple[bytes, bytes]]:
    # Kadr Cut runs entirely on the visitor's device: its editor needs
    # blob workers and WebAssembly, which the main site's CSP forbids.
    # Relax only under /montage/; every other path keeps the strict CSP.
    if (scope.get("path") or "").startswith("/montage"):
        csp = (
            b"default-src 'self'; script-src 'self' 'unsafe-inline' "
            b"'wasm-unsafe-eval' blob:; "
            b"style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            b"font-src 'self' https://fonts.gstatic.com data:; "
            b"img-src 'self' data: blob: https:; "
            b"media-src 'self' blob: data:; "
            b"connect-src 'self' blob: data:; "
            b"worker-src 'self' blob:; manifest-src 'self'; "
            b"object-src 'none'; base-uri 'self'; form-action 'self'; "
            b"frame-ancestors 'self'"
        )
    else:
        csp = (
            b"default-src 'self'; script-src 'self' 'unsafe-inline'; "
            b"style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            b"font-src 'self' https://fonts.gstatic.com; "
            b"img-src 'self' data: blob: https:; media-src 'self' blob:; "
            b"connect-src 'self'; worker-src 'self'; manifest-src 'self'; "
            b"object-src 'none'; base-uri 'self'; form-action 'self'; "
            b"frame-ancestors 'self'"
        )
    headers = [
        (b"x-content-type-options", b"nosniff"),
        (b"x-frame-options", b"SAMEORIGIN"),
        (b"referrer-policy", b"strict-origin-when-cross-origin"),
        (b"permissions-policy",
         b"camera=(), microphone=(), geolocation=(self), payment=()"),
        (b"cross-origin-opener-policy", b"same-origin"),
        (b"content-security-policy", csp),
    ]
    forwarded_proto = ""
    for name, value in scope.get("headers") or []:
        if name.lower() == b"x-forwarded-proto":
            forwarded_proto = value.decode("latin-1").split(",")[0].strip()
    if scope.get("scheme") == "https" or forwarded_proto == "https":
        headers.append((b"strict-transport-security",
                        b"max-age=31536000; includeSubDomains"))
    return headers


def _upload_video_limit_mb(scope) -> int:
    """Upload cap (MB) for /api/upload based on the uploader.

    The default cap is the 50 MB total storage. A photographer whose
    total the admin raised gets that total here too, otherwise this
    guard would reject their file before the upload endpoint (which
    enforces the exact remaining space) ever sees it. Anyone without
    a valid session/photographer profile keeps the default cap.
    """
    limit_mb = DEFAULT_STORAGE_LIMIT_MB
    authorization = ""
    for name, value in scope.get("headers") or []:
        if name.lower() == b"authorization":
            authorization = value.decode("latin-1")
            break
    if authorization.startswith("Bearer "):
        try:
            with get_db() as conn:
                row = conn.execute(
                    """
                    SELECT p.storage_limit_mb
                    FROM sessions s
                    JOIN users u ON u.id = s.user_id
                    LEFT JOIN photographers p
                      ON p.user_id = u.id AND p.archived_at IS NULL
                    WHERE s.token = ? AND s.expires_at > ?
                      AND u.archived_at IS NULL
                    """,
                    (authorization[7:], datetime.now(timezone.utc).isoformat()),
                ).fetchone()
            if row is not None:
                limit_mb = storage_limit_mb_from_row(row)
        except Exception:
            limit_mb = DEFAULT_STORAGE_LIMIT_MB
    return limit_mb


class SecurityMiddleware:
    """Pure-ASGI guard: rate limits, body-size cap, security headers."""

    def __init__(self, asgi_app):
        self.asgi_app = asgi_app

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            await self.asgi_app(scope, receive, send)
            return
        method = scope.get("method", "GET")
        path = scope.get("path", "/")
        extra_headers = _security_headers(scope)

        async def reject(status: int, detail: str, retry_after=None):
            headers = dict(extra_headers)
            if retry_after:
                headers[b"retry-after"] = str(retry_after).encode()
            response = JSONResponse({"detail": detail}, status_code=status)
            # JSONResponse is itself an ASGI app; merge our headers in.
            async def send_with_headers(message):
                if message["type"] == "http.response.start":
                    existing = {k.lower() for k, _ in message.get("headers", [])}
                    message["headers"] = list(message.get("headers", [])) + [
                        (k, v) for k, v in headers.items() if k not in existing
                    ]
                await send(message)
            await response(scope, receive, send_with_headers)

        # Scanner probes for docs, secrets and admin panels get a
        # plain 404 instead of the SPA fallback page.
        if path in ("/docs", "/redoc", "/openapi.json", "/.env") or \
                path.startswith(("/.git", "/wp-admin", "/wp-login", "/phpmyadmin")):
            await reject(404, "غير موجود")
            return

        # Reject oversized bodies before the app reads them. Uploads
        # get their own (larger) cap, enforced again while streaming.
        content_length = None
        for name, value in scope.get("headers") or []:
            if name.lower() == b"content-length":
                try:
                    content_length = int(value)
                except ValueError:
                    content_length = None
        if content_length is not None:
            upload_limit_mb = _upload_video_limit_mb(scope) if path == "/api/upload" else None
            cap = ((upload_limit_mb * 1024 * 1024 + 1024 * 1024)
                   if upload_limit_mb is not None else MAX_JSON_BODY_BYTES)
            if content_length > cap:
                detail = (f"حجم الملف يجب ألا يتجاوز {upload_limit_mb} ميجابايت"
                          if upload_limit_mb is not None
                          else "حجم الطلب أكبر من المسموح")
                await reject(413, detail)
                return

        limited = _check_rate_limit(visitor_fingerprint(scope), method, path)
        if limited:
            _, retry_after = limited
            await reject(
                429,
                "طلبات كتير بسرعة، استنى شوية وحاول تاني",
                retry_after=retry_after,
            )
            return

        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                existing = {k.lower() for k, _ in message.get("headers", [])}
                message["headers"] = list(message.get("headers", [])) + [
                    (k, v) for k, v in extra_headers if k not in existing
                ]
            await send(message)

        await self.asgi_app(scope, receive, send_with_headers)


app.add_middleware(SecurityMiddleware)


PRESENCE_ONLINE_MINUTES = 5


def touch_last_seen(conn, user_id: int, previous: Optional[str] = None) -> None:
    """Record account activity, at most once a minute per account."""
    now = datetime.now(timezone.utc)
    if previous:
        try:
            prev = datetime.fromisoformat(str(previous).replace("Z", "+00:00"))
            if prev.tzinfo is None:
                prev = prev.replace(tzinfo=timezone.utc)
            if (now - prev).total_seconds() < 60:
                return
        except Exception:
            pass
    conn.execute("UPDATE users SET last_seen_at = ? WHERE id = ?",
                 (now.isoformat(), user_id))


def presence_fields(last_seen_at: Optional[str], archived: bool = False) -> dict[str, Any]:
    """Online flag + last activity for the admin accounts list only."""
    online = False
    if last_seen_at and not archived:
        try:
            seen = datetime.fromisoformat(str(last_seen_at).replace("Z", "+00:00"))
            if seen.tzinfo is None:
                seen = seen.replace(tzinfo=timezone.utc)
            online = (datetime.now(timezone.utc) - seen).total_seconds() <= PRESENCE_ONLINE_MINUTES * 60
        except Exception:
            online = False
    return {"online": online, "last_seen_at": last_seen_at or None}


def get_current_user(authorization: Optional[str] = Header(default=None)) -> dict[str, Any]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="يلزم تسجيل الدخول أولاً")
    token = authorization.split(" ", 1)[1].strip()
    with get_db() as conn:
        row = conn.execute(
            """
            SELECT u.id, u.name, u.email, u.role, u.admin_role, u.phone, u.archived_at, u.referral_code, u.last_seen_at, u.email_verified_at, p.id AS photographer_id
            FROM sessions s
            JOIN users u ON u.id = s.user_id
            LEFT JOIN photographers p ON p.user_id = u.id AND p.archived_at IS NULL
            WHERE s.token = ? AND s.expires_at > ?
            """,
            (token, datetime.now(timezone.utc).isoformat()),
        ).fetchone()
    if not row or row["archived_at"]:
        raise HTTPException(status_code=401, detail="انتهت الجلسة، سجل الدخول مرة أخرى")
    user = dict(row)
    user.pop("archived_at", None)
    last_seen_at = user.pop("last_seen_at", None)
    with get_db() as conn:
        touch_last_seen(conn, user["id"], last_seen_at)
        if not user.get("referral_code"):
            user["referral_code"] = make_referral_code(conn)
            conn.execute("UPDATE users SET referral_code = ? WHERE id = ?",
                         (user["referral_code"], user["id"]))
        user.update(cooperative_info(conn, user["id"], user["role"]))
    user["email_verified"] = bool(user.get("email_verified_at"))
    user["admin_role"] = effective_admin_role(user["email"], user.get("admin_role"), user["role"])
    user["permissions"] = user_permissions(user["admin_role"])
    return user


def get_optional_user(authorization: Optional[str] = Header(default=None)) -> Optional[dict[str, Any]]:
    if not authorization or not authorization.startswith("Bearer "):
        return None
    try:
        return get_current_user(authorization)
    except HTTPException:
        return None


def create_session(conn: sqlite3.Connection, user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    expires = (datetime.now(timezone.utc) + timedelta(days=30)).isoformat()
    conn.execute("INSERT INTO sessions (token, user_id, expires_at) VALUES (?, ?, ?)", (token, user_id, expires))
    return token


def require_permission(permission: str):
    def checker(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
        if permission not in user.get("permissions", []):
            raise HTTPException(status_code=403, detail="ليس لديك صلاحية تنفيذ هذا الإجراء")
        return user
    return checker


def require_admin(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    # Legacy name: any admin-team member (owner/admin/moderator/editor).
    if not user.get("admin_role"):
        raise HTTPException(status_code=403, detail="هذه اللوحة مخصصة لفريق إدارة الموقع فقط")
    return user


# ---- Schemas ----
class RegisterReq(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str
    password: str = Field(min_length=4, max_length=100)
    role: str = "client"
    phone: str = ""
    national_id: str = ""
    specialty: str = "weddings"
    specialties: List[str] = []
    country: str = "EG"
    city: str = "القاهرة"
    area: str = ""
    bio: str = ""
    basic_price_egp: int = 2000
    referral_code: str = ""


class EmailVerifyReq(BaseModel):
    code: str = Field(min_length=1, max_length=12)


class LoginReq(BaseModel):
    email: str
    password: str


class PhotographerProfileCreateReq(BaseModel):
    name: Optional[str] = None
    specialty: str = "portrait"
    specialties: List[str] = []
    country: str = "EG"
    city: str = ""
    area: str = ""
    phone: Optional[str] = None
    bio: str = ""
    basic_price_egp: Optional[int] = 2000


class PhotographerProfileLinkReq(BaseModel):
    photographer_id: str


class ProfileUpdateReq(BaseModel):
    name: Optional[str] = None
    specialty: Optional[str] = None
    specialties: Optional[List[str]] = None
    country: Optional[str] = None
    city: Optional[str] = None
    area: Optional[str] = None
    phone: Optional[str] = None
    years_exp: Optional[int] = None
    response_time: Optional[str] = None
    bio: Optional[str] = None
    gear: Optional[List[str]] = None
    cover_url: Optional[str] = None
    avatar_url: Optional[str] = None


class PackageReq(BaseModel):
    name: str = Field(min_length=2)
    price_egp: int = Field(ge=50)
    duration: str = "ساعتان"
    featured: bool = False
    features: List[str] = []


class PortfolioAddReq(BaseModel):
    image_url: str
    title: str = "صورة من معرض الأعمال"
    media_type: str = ""


class AvailabilityReq(BaseModel):
    date: str
    status: str  # 'available' | 'busy'
    note: str = ""


class AvailabilityBulkReq(BaseModel):
    dates: list[str]
    status: str  # 'available' | 'busy'
    note: str = ""


class ReviewCreateReq(BaseModel):
    author: Optional[str] = None
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=2, max_length=1000)


class BookingCreateReq(BaseModel):
    photographer_id: str
    package_id: Optional[int] = None
    package_name: str
    price_egp: int
    client_name: str
    client_phone: str
    booking_date: str
    location: str = ""
    notes: str = ""


class BookingStatusReq(BaseModel):
    status: str  # pending | confirmed | completed | cancelled


class AdminMemberReq(BaseModel):
    email: str
    admin_role: str  # admin | moderator | editor (owner is fixed)


class AdminPhotographerEditReq(BaseModel):
    name: Optional[str] = None
    specialty: Optional[str] = None
    specialties: Optional[List[str]] = None
    city: Optional[str] = None
    area: Optional[str] = None
    bio: Optional[str] = None
    gear: Optional[str] = None
    response_time: Optional[str] = None


class AdminStorageLimitReq(BaseModel):
    # The admin writes the photographer's new TOTAL storage in MB
    # (photos + videos together). 50 is the default every
    # photographer starts with; the admin can raise it to any larger
    # space for that photographer.
    storage_limit_mb: int = Field(ge=DEFAULT_STORAGE_LIMIT_MB, le=1000000)


class AdminStorageAddReq(BaseModel):
    # Admin adds one of the fixed packages to the photographer's
    # current total: a 50 MB package, then every 250 MB from 250 MB
    # up to 10 GB (10000 MB).
    add_mb: int = Field(ge=50, le=10000)

    @field_validator("add_mb")
    @classmethod
    def _add_mb_is_a_package(cls, value: int) -> int:
        if value != 50 and value % 250 != 0:
            raise ValueError("add_mb must be 50 or in 250 MB steps")
        return value


class VisitorPingReq(BaseModel):
    visitor_id: str
    source: str = "web"
    new_visit: bool = False
    leaving: bool = False


class SupportMessageReq(BaseModel):
    body: str = Field(min_length=1, max_length=1000)
    guest_id: str = ""
    name: str = Field(default="", max_length=80)
    phone: str = Field(default="", max_length=30)
    email: str = Field(default="", max_length=160)
    website: str = ""  # honeypot: real clients always leave it empty


class SupportReplyReq(BaseModel):
    body: str = Field(min_length=1, max_length=1000)


class WelcomeSendReq(BaseModel):
    # Owner choice 2026-12-31: email, support message, or both.
    channel: str = "both"


class ChatStartReq(BaseModel):
    photographer_id: str


class ChatMessageReq(BaseModel):
    body: str = Field(min_length=1, max_length=1000)


class SavedAlertReq(BaseModel):
    country: str = ""
    city: str = ""
    area: str = ""
    specialty: str = ""


class ProfileVisibilityReq(BaseModel):
    is_published: bool
class FeaturedOrderReq(BaseModel):
    days: int
    payment_note: str = Field(default="", max_length=300)


class FeaturedConfigReq(BaseModel):
    enabled: bool
    plans: List[dict] = []


class FeaturedGrantReq(BaseModel):
    photographer_id: str
    days: int = Field(ge=1, le=365)


class SettingsUpdateReq(BaseModel):
    brand_name: Optional[str] = None
    brand_subtitle: Optional[str] = None
    currency: Optional[str] = None
    theme: Optional[str] = None
    support_whatsapp: Optional[str] = None


def notify_saved_alerts(conn, photographer_id: str) -> None:
    """Create a notification for every saved alert matching a brand-new
    photographer. Called only when a profile is first created, so alerts
    never fire retroactively for photographers who joined earlier."""
    row = conn.execute("SELECT * FROM photographers WHERE id = ?", (photographer_id,)).fetchone()
    if not row or (row["is_showcase"] if "is_showcase" in row.keys() else 0):
        return
    specs = specialties_from_row(row)
    stamp = datetime.now(timezone.utc).isoformat()
    for alert in conn.execute("SELECT * FROM saved_alerts").fetchall():
        if alert["user_id"] == row["user_id"]:
            continue
        if alert["country"] and alert["country"] != (row["country"] or DEFAULT_COUNTRY):
            continue
        if alert["city"] and alert["city"] not in ("الكل", row["city"]):
            continue
        if alert["area"] and alert["area"] != (row["area"] or ""):
            continue
        if alert["specialty"] and alert["specialty"] not in ("all", *specs):
            continue
        conn.execute(
            "INSERT OR IGNORE INTO alert_notifications "
            "(alert_id, user_id, photographer_id, created_at) VALUES (?, ?, ?, ?)",
            (alert["id"], alert["user_id"], photographer_id, stamp),
        )


# ---- API Routes ----
@app.get("/api/health")
def health():
    return {"status": "ok", "service": "kadr-api"}


@app.post("/api/visit")
def visitor_ping(req: VisitorPingReq, authorization: Optional[str] = Header(default=None)):
    """Count a site/app visit without storing IPs or personal data.

    The client keeps a random visitor id on the device and pings on
    arrival (new_visit=True once per session), then every 5 seconds
    while the page/app is open, and once with leaving=True on
    close/hide — which powers the real-time "visitors now" count.
    Internal API traffic is never counted; only this explicit ping is.
    """
    visitor_id = (req.visitor_id or "").strip()
    source = (req.source or "web").strip().lower()
    if not VISITOR_ID_RE.match(visitor_id) or source not in ("web", "app"):
        raise HTTPException(status_code=400, detail="بيانات زيارة غير صحيحة")
    with get_db() as conn:
        record_visit(conn, visitor_id, source, bool(req.new_visit), leaving=bool(req.leaving))
    # Signed-in heartbeat also refreshes account presence for the
    # admin accounts list (a leaving ping must not).
    if authorization and not req.leaving:
        get_optional_user(authorization)
    return {"ok": True}


@app.get("/api/settings")
def get_settings():
    with get_db() as conn:
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
    data = {r["key"]: r["value"] for r in rows}
    data["currencies"] = ALLOWED_CURRENCIES
    data["countries"] = COUNTRIES
    data["themes"] = ALLOWED_THEMES
    data["demo_mode"] = demo_mode_enabled()
    # Latest published app version: the app compares it with its own
    # installed version and only then shows «حدّث التطبيق».
    data["app_version"] = APP_VERSION
    data["app_apk_filename"] = APP_APK_FILENAME
    data.setdefault("support_whatsapp", "")
    # Never leak the raw featured settings/plans while disabled.
    data.pop("featured_enabled", None)
    data.pop("featured_plans_json", None)
    with get_db() as conn:
        cfg = featured_config(conn)
    data["featured"] = {
        "enabled": cfg["enabled"],
        "plans": [x for x in cfg["plans"] if x["price_egp"] > 0] if cfg["enabled"] else [],
    }
    return data


@app.get("/api/countries")
def list_countries():
    return {"countries": COUNTRIES}


@app.put("/api/settings")
def update_settings(req: SettingsUpdateReq, user: dict[str, Any] = Depends(require_permission("settings"))):
    # Platform-wide identity/currency/theme are admin-only. Visitors keep
    # their own currency/theme preference locally in the client instead.
    whatsapp = None
    if req.support_whatsapp is not None:
        # Store international digits only (wa.me format). Empty clears it
        # and hides the button everywhere.
        whatsapp = "".join(ch for ch in req.support_whatsapp if ch.isdigit())
        if whatsapp.startswith("00"):
            whatsapp = whatsapp[2:]
        if whatsapp and not (7 <= len(whatsapp) <= 15):
            raise HTTPException(status_code=400, detail="رقم واتساب الدعم غير صحيح، اكتبه بكود الدولة")
    with get_db() as conn:
        if req.brand_name is not None and req.brand_name.strip():
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('brand_name', ?)", (req.brand_name.strip()[:30],))
        if req.brand_subtitle is not None:
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('brand_subtitle', ?)", (req.brand_subtitle.strip()[:40],))
        if req.currency and req.currency in ALLOWED_CURRENCIES:
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('currency', ?)", (req.currency,))
        if req.theme and req.theme in ALLOWED_THEMES:
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('theme', ?)", (req.theme,))
        if whatsapp is not None:
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('support_whatsapp', ?)", (whatsapp,))
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
    data = {r["key"]: r["value"] for r in rows}
    data["currencies"] = ALLOWED_CURRENCIES
    data["countries"] = COUNTRIES
    data["themes"] = ALLOWED_THEMES
    data["demo_mode"] = demo_mode_enabled()
    # Latest published app version: the app compares it with its own
    # installed version and only then shows «حدّث التطبيق».
    data["app_version"] = APP_VERSION
    data["app_apk_filename"] = APP_APK_FILENAME
    data.setdefault("support_whatsapp", "")
    data.pop("featured_enabled", None)
    data.pop("featured_plans_json", None)
    with get_db() as conn:
        cfg = featured_config(conn)
    data["featured"] = {
        "enabled": cfg["enabled"],
        "plans": [x for x in cfg["plans"] if x["price_egp"] > 0] if cfg["enabled"] else [],
    }
    return data



# ---------------------------------------------------------------------------
# Invite codes + five-colour strength badge (visitors AND photographers).
# Every account gets a code; as more friends register with it, the badge
# grows like a tree through five colours, weakest to strongest:
# yellow (5) -> green (10) -> blue (20) -> purple (50) -> gold (100).
# The colour shows how strong the photographer/visitor is on Kadr.
# ---------------------------------------------------------------------------
REFERRAL_GOAL = 5
BADGE_TIERS = [
    {"level": 1, "goal": 5, "color": "yellow", "color_label": "أصفر",
     "emoji": "🟡", "title": "متعاون"},
    {"level": 2, "goal": 10, "color": "green", "color_label": "أخضر",
     "emoji": "🟢", "title": "نشيط"},
    {"level": 3, "goal": 20, "color": "blue", "color_label": "أزرق",
     "emoji": "🔵", "title": "مؤثر"},
    {"level": 4, "goal": 50, "color": "purple", "color_label": "بنفسجي",
     "emoji": "🟣", "title": "قوي"},
    {"level": 5, "goal": 100, "color": "gold", "color_label": "دهبي",
     "emoji": "🟠", "title": "أسطورة"},
]


def make_referral_code(conn: sqlite3.Connection) -> str:
    while True:
        code = "KADR-" + secrets.token_hex(3).upper()
        if not conn.execute(
            "SELECT 1 FROM users WHERE referral_code = ?", (code,)
        ).fetchone():
            return code


def referral_count(conn: sqlite3.Connection, user_id) -> int:
    if not user_id:
        return 0
    row = conn.execute(
        "SELECT COUNT(*) AS c FROM users WHERE referred_by = ? AND archived_at IS NULL",
        (user_id,),
    ).fetchone()
    return int(row["c"]) if row else 0


def cooperative_label(role: str, title: str = "متعاون") -> str:
    return f"مصور {title}" if role == "photographer" else f"زائر {title}"


def badge_tier(count: int) -> dict[str, Any] | None:
    tier = None
    for candidate in BADGE_TIERS:
        if count >= candidate["goal"]:
            tier = candidate
    return tier


def cooperative_info_from_count(count: int, role: str) -> dict[str, Any]:
    count = max(0, int(count or 0))
    tier = badge_tier(count)
    next_tier = next((t for t in BADGE_TIERS if count < t["goal"]), None)
    return {
        "cooperative": tier is not None,
        "cooperative_label": cooperative_label(
            role, tier["title"] if tier else BADGE_TIERS[0]["title"]),
        "cooperative_level": tier["level"] if tier else 0,
        "cooperative_color": tier["color"] if tier else "",
        "cooperative_color_label": tier["color_label"] if tier else "",
        "cooperative_emoji": tier["emoji"] if tier else "",
        "referral_count": count,
        "referral_goal": REFERRAL_GOAL,
        "referral_next_goal": next_tier["goal"] if next_tier else None,
        "referral_next_color": next_tier["color"] if next_tier else "",
        "referral_next_color_label": (
            next_tier["color_label"] if next_tier else ""),
        "referral_remaining": (
            next_tier["goal"] - count if next_tier else 0),
    }


def cooperative_info(conn: sqlite3.Connection, user_id, role: str) -> dict[str, Any]:
    return cooperative_info_from_count(referral_count(conn, user_id), role)


# ---------------------------------------------------------------------------
# Welcome email on registration.
# Sending is ready but stays OFF until SMTP settings are provided through
# server-only environment variables (never in code/chat):
#   KADR_SMTP_HOST, KADR_SMTP_PORT (default 587), KADR_SMTP_USER,
#   KADR_SMTP_PASSWORD, KADR_SMTP_FROM (default: KADR_SMTP_USER),
#   KADR_SMTP_FROM_NAME (default: كادر), KADR_SMTP_TLS (default 1;
#   set 0 only for a plain local relay), KADR_WELCOME_EMAIL (set 0 to
#   disable even when SMTP is configured).
# Registration never fails because of email: sending runs in a background
# thread and every error is swallowed after logging to stderr.
# ---------------------------------------------------------------------------
def welcome_email_configured() -> bool:
    if os.environ.get("KADR_WELCOME_EMAIL", "1").strip() == "0":
        return False
    return bool(
        os.environ.get("KADR_SMTP_HOST", "").strip()
        and os.environ.get("KADR_SMTP_USER", "").strip()
        and os.environ.get("KADR_SMTP_PASSWORD", "")
    )


def build_welcome_email(name: str, email: str, role: str, referral_code: str = "") -> EmailMessage:
    site_url = os.environ.get("KADR_SITE_URL", "https://kadrplatform.pythonanywhere.com").rstrip("/")
    from_addr = os.environ.get("KADR_SMTP_FROM", "").strip() or os.environ.get("KADR_SMTP_USER", "").strip()
    from_name = os.environ.get("KADR_SMTP_FROM_NAME", "").strip() or "كادر"
    safe_name = (name or "").strip() or "صديقنا"
    if role == "photographer":
        intro = "حسابك كمصور بقى جاهز على كادر. كمّل بروفايلك: صورة شخصية، تخصصاتك، منطقتك، باقاتك وأسعارك، وصور من شغلك، عشان العملاء يلاقوك ويحجزوا معاك من غير أي رسوم."
        cta = "افتح «أعمالي» وكمّل بروفايلك من هنا:"
    else:
        intro = "حسابك بقى جاهز على كادر. تقدر تدوّر على مصورين قريبين منك، تقارن الأسعار والباقات والتقييمات، وتحجز موعدك أونلاين من غير أي رسوم."
        cta = "ابدأ واكتشف مصورك من هنا:"
    badge_label = cooperative_label(role)
    invite_text = ""
    invite_html = ""
    if referral_code:
        invite_link = f"{site_url}/?ref={referral_code}"
        invite_text = (
            f"\nكود الدعوة بتاعك: {referral_code}\n"
            f"رابط الدعوة: {invite_link}\n"
            f"ابعت الكود أو الرابط لخمسة من صحابك، ولو سجلوا بيه هتاخد "
            f"علامة التوثيق الصفرا ومعناها إنك {badge_label} على كادر. وكل ما دعواتك تزيد لون العلامة يكبر: أصفر ثم أخضر ثم أزرق ثم بنفسجي ثم دهبي، واللون يدل على قوتك.\n"
        )
        invite_html = (
            '<div style="margin:20px 0 0;background:#2a2113;border:1px solid #8a6a1f;'
            'border-radius:14px;padding:16px">'
            '<p style="margin:0 0 8px;font-size:15px;line-height:1.9">'
            f'🟡 كود الدعوة بتاعك: <strong dir="ltr">{html_lib.escape(referral_code)}</strong></p>'
            '<p style="margin:0 0 10px;font-size:14px;line-height:1.9;color:#d8cbb2">'
            f'ابعت الكود أو رابط الدعوة لخمسة من صحابك، ولو سجلوا بيه هتاخد '
            f'علامة التوثيق الصفرا ومعناها إنك {badge_label} على كادر. وكل ما دعواتك تزيد لون العلامة يكبر: أصفر ثم أخضر ثم أزرق ثم بنفسجي ثم دهبي.</p>'
            f'<a href="{invite_link}" dir="ltr" style="color:#e8b25c;font-size:13px">{invite_link}</a></div>'
        )
    stamp = welcome_sent_stamp()
    msg = EmailMessage()
    # Anti-spam hygiene: plain subject (no emoji) plus the standard
    # Date / Message-ID / Reply-To headers mail filters expect.
    msg["Subject"] = "أهلًا بيك في كادر"
    msg["From"] = formataddr((from_name, from_addr))
    msg["To"] = email
    msg["Date"] = format_datetime(datetime.now(CAIRO_TZ))
    msgid_domain = (from_addr.rsplit("@", 1)[-1]
                    if "@" in from_addr else "kadrplatform.pythonanywhere.com")
    msg["Message-ID"] = make_msgid(domain=msgid_domain)
    if from_addr:
        msg["Reply-To"] = formataddr((from_name, from_addr))
    text = (
        f"أهلًا {safe_name}،\n\n"
        f"نورت كادر! {intro}\n\n"
        f"{cta}\n{site_url}/\n{invite_text}\n"
        "لو احتجت أي مساعدة، فريق الدعم الفني موجود جوه الموقع والتطبيق.\n\n"
        f"{stamp}\n"
        "— فريق كادر\n"
        "كادر — منصة المصورين، من غير رسوم.\n"
    )
    msg.set_content(text)
    esc_name = html_lib.escape(safe_name)
    esc_intro = html_lib.escape(intro)
    esc_cta = html_lib.escape(cta)
    html = f"""<!doctype html>
<html lang="ar" dir="rtl"><body style="margin:0;background:#141312;font-family:Tahoma,Arial,sans-serif;color:#f3ead9">
<div style="max-width:560px;margin:0 auto;padding:32px 20px">
<div style="background:#1d1b18;border:1px solid #3a332a;border-radius:18px;padding:28px">
<h1 style="margin:0 0 6px;font-size:26px;color:#e8b25c">أهلًا بيك في كادر 🎉</h1>
<p style="margin:0 0 16px;font-size:16px;line-height:1.9">أهلًا {esc_name}، نورت كادر!</p>
<p style="margin:0 0 16px;font-size:15px;line-height:1.9;color:#d8cbb2">{esc_intro}</p>
<p style="margin:0 0 18px;font-size:15px">{esc_cta}</p>
<a href="{site_url}/" style="display:inline-block;background:#c98a2d;color:#141312;font-weight:bold;text-decoration:none;padding:12px 26px;border-radius:999px">افتح كادر</a>
{invite_html}
<p style="margin:22px 0 0;font-size:13px;line-height:1.8;color:#a99c84">لو احتجت أي مساعدة، فريق الدعم الفني موجود جوه الموقع والتطبيق.</p>
<p style="margin:10px 0 0;font-size:13px;line-height:1.8;color:#a99c84">{html_lib.escape(stamp)}<br>— فريق كادر، منصة المصورين من غير رسوم.</p>
</div></div></body></html>"""
    msg.add_alternative(html, subtype="html")
    return msg


def send_welcome_email(name: str, email: str, role: str, referral_code: str = "") -> bool:
    """Send the welcome email; returns True only when actually sent."""
    if not welcome_email_configured():
        return False
    host = os.environ.get("KADR_SMTP_HOST", "").strip()
    try:
        port = int(os.environ.get("KADR_SMTP_PORT", "587").strip() or "587")
    except ValueError:
        port = 587
    user = os.environ.get("KADR_SMTP_USER", "").strip()
    password = os.environ.get("KADR_SMTP_PASSWORD", "")
    use_tls = os.environ.get("KADR_SMTP_TLS", "1").strip() != "0"
    try:
        msg = build_welcome_email(name, email, role, referral_code)
        with smtplib.SMTP(host, port, timeout=20) as smtp:
            if use_tls:
                smtp.starttls()
            smtp.login(user, password)
            smtp.send_message(msg)
        return True
    except Exception as exc:  # never break registration because of email
        print(f"[kadr] welcome email to {email} failed: {exc}", flush=True)
        return False


def queue_welcome_email(name: str, email: str, role: str, referral_code: str = "") -> None:
    if not welcome_email_configured():
        return
    threading.Thread(
        target=send_welcome_email, args=(name, email, role, referral_code), daemon=True
    ).start()


# ---------------------------------------------------------------------------
# Email confirmation code: a free 6-digit code sent from the platform
# email on registration (same SMTP settings as the welcome email).
# The code itself is never stored, only its hash; it expires after
# EMAIL_VERIFY_TTL_MINUTES, allows EMAIL_VERIFY_MAX_ATTEMPTS wrong
# tries, and can be re-sent after a short cooldown. Accounts that
# existed before this feature were marked verified in the migration,
# so only new registrations are asked for a code.
# ---------------------------------------------------------------------------
EMAIL_VERIFY_TTL_MINUTES = 15
EMAIL_VERIFY_MAX_ATTEMPTS = 5
EMAIL_VERIFY_RESEND_COOLDOWN_SECONDS = 60


def _email_verify_code_hash(user_id: int, email: str, code: str) -> str:
    return hashlib.sha256(
        f"{user_id}:{(email or '').strip().lower()}:{code}".encode("utf-8")
    ).hexdigest()


def build_email_verification_email(name: str, email: str, code: str) -> EmailMessage:
    from_addr = os.environ.get("KADR_SMTP_FROM", "").strip() or os.environ.get("KADR_SMTP_USER", "").strip()
    from_name = os.environ.get("KADR_SMTP_FROM_NAME", "").strip() or "كادر"
    safe_name = (name or "").strip() or "صديقنا"
    msg = EmailMessage()
    msg["Subject"] = "كود تأكيد إيميلك في كادر"
    msg["From"] = formataddr((from_name, from_addr))
    msg["To"] = email
    msg["Date"] = format_datetime(datetime.now(CAIRO_TZ))
    msgid_domain = (from_addr.rsplit("@", 1)[-1]
                    if "@" in from_addr else "kadrplatform.pythonanywhere.com")
    msg["Message-ID"] = make_msgid(domain=msgid_domain)
    if from_addr:
        msg["Reply-To"] = formataddr((from_name, from_addr))
    msg.set_content(
        f"أهلًا {safe_name}،\n\n"
        f"كود تأكيد إيميلك في كادر هو: {code}\n\n"
        f"اكتب الكود في الموقع أو التطبيق عشان حسابك يتأكد. "
        f"الكود صالح لمدة {EMAIL_VERIFY_TTL_MINUTES} دقيقة.\n"
        "لو ما طلبتش الكود ده، تجاهل الرسالة.\n\n"
        "— فريق كادر\n"
    )
    html = f"""<!doctype html>
<html lang="ar" dir="rtl"><body style="margin:0;background:#141312;font-family:Tahoma,Arial,sans-serif;color:#f3ead9">
<div style="max-width:560px;margin:0 auto;padding:32px 20px">
<div style="background:#1d1b18;border:1px solid #3a332a;border-radius:18px;padding:28px;text-align:center">
<h1 style="margin:0 0 10px;font-size:24px;color:#e8b25c">تأكيد إيميلك في كادر</h1>
<p style="margin:0 0 16px;font-size:15px;line-height:1.9;color:#d8cbb2">أهلًا {html_lib.escape(safe_name)}، اكتب الكود ده في الموقع أو التطبيق عشان حسابك يتأكد:</p>
<div dir="ltr" style="display:inline-block;background:#2a2113;border:1px solid #8a6a1f;border-radius:14px;padding:14px 28px;font-size:32px;font-weight:bold;letter-spacing:8px;color:#e8b25c">{html_lib.escape(code)}</div>
<p style="margin:16px 0 0;font-size:13px;line-height:1.8;color:#a99c84">الكود صالح لمدة {EMAIL_VERIFY_TTL_MINUTES} دقيقة. لو ما طلبتش الكود ده، تجاهل الرسالة.</p>
</div></div></body></html>"""
    msg.add_alternative(html, subtype="html")
    return msg


def send_email_verification_email(name: str, email: str, code: str) -> bool:
    if not welcome_email_configured():
        return False
    host = os.environ.get("KADR_SMTP_HOST", "").strip()
    try:
        port = int(os.environ.get("KADR_SMTP_PORT", "587").strip() or "587")
    except ValueError:
        port = 587
    user = os.environ.get("KADR_SMTP_USER", "").strip()
    password = os.environ.get("KADR_SMTP_PASSWORD", "")
    use_tls = os.environ.get("KADR_SMTP_TLS", "1").strip() != "0"
    try:
        msg = build_email_verification_email(name, email, code)
        with smtplib.SMTP(host, port, timeout=20) as smtp:
            if use_tls:
                smtp.starttls()
            smtp.login(user, password)
            smtp.send_message(msg)
        return True
    except Exception as exc:  # never break registration because of email
        print(f"[kadr] verification email to {email} failed: {exc}", flush=True)
        return False


def queue_email_verification_email(name: str, email: str, code: str) -> None:
    if not welcome_email_configured():
        return
    threading.Thread(
        target=send_email_verification_email, args=(name, email, code), daemon=True
    ).start()


def issue_email_verification_code(conn, user_id: int, name: str, email: str) -> str:
    """Create a fresh 6-digit code, store only its hash, email it."""
    code = f"{secrets.randbelow(1000000):06d}"
    now = datetime.now(timezone.utc)
    conn.execute(
        "UPDATE users SET email_verify_code_hash = ?, "
        "email_verify_expires_at = ?, email_verify_attempts = 0, "
        "email_verify_sent_at = ? WHERE id = ?",
        (_email_verify_code_hash(user_id, email, code),
         (now + timedelta(minutes=EMAIL_VERIFY_TTL_MINUTES)).isoformat(),
         now.isoformat(), user_id),
    )
    queue_email_verification_email(name, email, code)
    return code


# ---------------------------------------------------------------------------
# Welcome message inside the site support chat.
# Every new account automatically gets a private support thread with a
# welcome message from the Kadr team (red unread dot on the support
# button), including their invite code. This works from the site
# itself, with no email/SMTP setup needed. The admin team can also
# re-send it to an existing account from the accounts list.
# ---------------------------------------------------------------------------
WELCOME_SUPPORT_PREFIX = "أهلًا بيك في كادر"


def welcome_support_body(name: str, role: str, referral_code: str = "") -> str:
    safe_name = (name or "").strip() or "صديقنا"
    if role == "photographer":
        intro = ("حسابك كمصور بقى جاهز على كادر. كمّل بروفايلك: صورة شخصية، "
                 "تخصصاتك، منطقتك، باقاتك وأسعارك، وصور من شغلك، عشان العملاء "
                 "يلاقوك ويحجزوا معاك من غير أي رسوم.")
    else:
        intro = ("حسابك بقى جاهز على كادر. تقدر تدوّر على مصورين قريبين منك، "
                 "تقارن الأسعار والباقات والتقييمات، وتحجز موعدك أونلاين من "
                 "غير أي رسوم.")
    invite = ""
    if referral_code:
        site_url = os.environ.get(
            "KADR_SITE_URL", "https://kadrplatform.pythonanywhere.com").rstrip("/")
        invite = (
            f"\n🟡 كود الدعوة بتاعك: {referral_code}\n"
            f"رابط الدعوة: {site_url}/?ref={referral_code}\n"
            f"ابعت الكود أو الرابط لخمسة من صحابك، ولو سجلوا بيه هتاخد "
            f"علامة التوثيق الصفرا ومعناها إنك {cooperative_label(role)} على كادر. وكل ما دعواتك تزيد لون العلامة يكبر: أصفر ثم أخضر ثم أزرق ثم بنفسجي ثم دهبي، واللون يدل على قوتك.\n"
        )
    return (
        f"{WELCOME_SUPPORT_PREFIX} يا {safe_name} 🎉\n"
        f"{intro}\n{invite}"
        "لو احتجت أي مساعدة رد علينا هنا في الدعم الفني وهنساعدك.\n"
        f"{welcome_sent_stamp()}\n"
        "— فريق كادر"
    )


def send_welcome_support_message(conn, user_id: int, name: str, email: str,
                                 phone: str, role: str,
                                 referral_code: str = "",
                                 force: bool = False) -> bool:
    """Create/open the user's support thread and post the welcome.

    Returns False without posting when a welcome was already sent and
    force is not set, so registration retries never duplicate it.
    """
    stamp = datetime.now(timezone.utc).isoformat()
    conv = conn.execute(
        "SELECT * FROM support_conversations WHERE user_id = ?", (user_id,)
    ).fetchone()
    if conv is None:
        cur = conn.execute(
            "INSERT INTO support_conversations "
            "(user_id, guest_key_hash, display_name, contact_email, contact_phone, "
            "status, unread_admin, unread_user, created_at, updated_at, last_message_at) "
            "VALUES (?, NULL, ?, ?, ?, 'open', 0, 0, ?, ?, ?)",
            (user_id, (name or "").strip()[:80] or "زائر",
             (email or "").strip().lower(), (phone or "").strip(),
             stamp, stamp, stamp),
        )
        conv_id = cur.lastrowid
    else:
        conv_id = conv["id"]
        if not force:
            already = conn.execute(
                "SELECT 1 FROM support_messages WHERE conversation_id = ? "
                "AND sender_type = 'admin' AND body LIKE ? LIMIT 1",
                (conv_id, WELCOME_SUPPORT_PREFIX + "%"),
            ).fetchone()
            if already:
                return False
    conn.execute(
        "INSERT INTO support_messages "
        "(conversation_id, sender_type, sender_user_id, body, created_at) "
        "VALUES (?, 'admin', NULL, ?, ?)",
        (conv_id, welcome_support_body(name, role, referral_code), stamp),
    )
    conn.execute(
        "UPDATE support_conversations SET status = 'open', "
        "unread_user = unread_user + 1, display_name = ?, "
        "contact_email = ?, contact_phone = ?, updated_at = ?, "
        "last_message_at = ? WHERE id = ?",
        ((name or "").strip()[:80] or "زائر",
         (email or "").strip().lower(), (phone or "").strip(),
         stamp, stamp, conv_id),
    )
    return True


@app.post("/api/auth/register")
def register(req: RegisterReq):
    email = req.email.strip().lower()
    if "@" not in email:
        raise HTTPException(status_code=400, detail="البريد الإلكتروني غير صحيح")
    if req.role not in ("client", "photographer"):
        raise HTTPException(status_code=400, detail="اختر نوع الحساب: عميل أو مصور")
    role = req.role
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    country = normalize_country(req.country)
    if len(re.sub(r"\D", "", req.phone)) < 8:
        raise HTTPException(status_code=400, detail="من فضلك اكتب رقم موبايل صحيح")
    phone_display, phone_raw = normalize_phone(req.phone, country)
    # National ID is for photographers only: required for them, never
    # asked from or stored for clients/visitors. A supplied value is
    # still checked against deleted users so a banned photographer
    # cannot slip back in as a client with the same national ID.
    nid = normalize_national_id(req.national_id, country)
    nid_hash = national_id_hash(nid)

    with get_db() as conn:
        # A deleted (archived) user stays in the accounts list and their
        # email/mobile/national ID can never register again: banned.
        deleted = conn.execute(
            "SELECT email, phone, national_id_hash FROM users WHERE archived_at IS NOT NULL"
        ).fetchall()
        for d in deleted:
            same_email = (d["email"] or "").strip().lower() == email
            try:
                _, d_raw = normalize_phone(d["phone"] or "", country)
            except HTTPException:
                d_raw = re.sub(r"\D", "", d["phone"] or "")
            same_nid = bool(nid_hash) and (d["national_id_hash"] or "") == nid_hash
            if same_email or (d_raw and d_raw == phone_raw) or same_nid:
                raise HTTPException(status_code=403, detail="المستخدم محظور")
        if role == "photographer" and not nid:
            raise HTTPException(status_code=400, detail="الرقم القومي مطلوب للمصور")
        if role != "photographer":
            nid = ""
            nid_hash = ""
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            raise HTTPException(status_code=409, detail="البريد الإلكتروني مسجل بالفعل")
        if nid_hash and conn.execute(
            "SELECT id FROM users WHERE national_id_hash = ? AND archived_at IS NULL", (nid_hash,)
        ).fetchone():
            raise HTTPException(status_code=409, detail="الرقم القومي مسجل بالفعل")

        referrer_id = None
        ref_code = (req.referral_code or "").strip().upper()
        if ref_code:
            ref_row = conn.execute(
                "SELECT id FROM users WHERE upper(referral_code) = ? AND archived_at IS NULL",
                (ref_code,),
            ).fetchone()
            if ref_row:
                referrer_id = ref_row["id"]
        own_referral_code = make_referral_code(conn)
        invite = conn.execute("SELECT admin_role FROM admin_invites WHERE email = ?", (email,)).fetchone()
        granted_admin_role = "owner" if email == OWNER_EMAIL else (invite["admin_role"] if invite else None)
        cur = conn.execute(
            "INSERT INTO users (name, email, password_hash, role, phone, created_at, admin_role, national_id_hash, national_id_masked, referral_code, referred_by) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (req.name.strip(), email, hash_password(req.password), role, phone_display, now, granted_admin_role, nid_hash, national_id_masked(nid), own_referral_code, referrer_id),
        )
        if invite:
            conn.execute("DELETE FROM admin_invites WHERE email = ?", (email,))
        user_id = cur.lastrowid
        photographer_id = None

        if role == "photographer":
            slug = re.sub(r"[^a-z0-9]+", "-", email.split("@")[0]).strip("-") or "photographer"
            photographer_id = f"{slug}-{user_id}"
            specs = normalize_specialties(req.specialties, req.specialty)
            spec = specs[0]
            cover = ""  # own photos become the cover/slider once uploaded
            conn.execute(
                """
                INSERT INTO photographers
                (id, user_id, name, specialty, specialty_label, specialties_json, country, city, area, phone_display, phone_raw,
                 years_exp, shoots_completed, response_time, verified, bio, gear, cover_url, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 2, 0, 'خلال ساعة', 0, ?, 'Full-Frame Camera, Prime Lenses', ?, ?)
                """,
                (
                    photographer_id,
                    user_id,
                    req.name.strip(),
                    spec,
                    "، ".join(specialty_labels(specs)),
                    __import__('json').dumps(specs),
                    country,
                    req.city.strip() or COUNTRY_BY_CODE[country]["cities"][0],
                    ("" if req.city.strip() == "القاهرة الكبرى" else req.area.strip()),
                    phone_display,
                    phone_raw,
                    req.bio.strip() or f"مصور متخصص في {CATEGORY_LABELS[spec]} — تواصل معي للحجز والاستفسار.",
                    cover,
                    now,
                ),
            )
            import json
            base = max(500, int(req.basic_price_egp or 2000))
            conn.execute(
                "INSERT INTO packages (photographer_id, name, price_egp, duration, featured, features_json) VALUES (?, ?, ?, ?, ?, ?)",
                (photographer_id, "الباقة الأساسية", base, "ساعتان", 0, json.dumps(["25 صورة معدلة", "تسليم رقمي سريع"], ensure_ascii=False)),
            )
            conn.execute(
                "INSERT INTO packages (photographer_id, name, price_egp, duration, featured, features_json) VALUES (?, ?, ?, ?, ?, ?)",
                (photographer_id, "الباقة المميزة", int(base * 2), "4 ساعات", 1, json.dumps(["60 صورة معدلة بالكامل", "تعديل ألوان احترافي"], ensure_ascii=False)),
            )

        if photographer_id:
            notify_saved_alerts(conn, photographer_id)
        # Automatic welcome from the site itself: a support-chat
        # message (always works) plus the welcome email (once SMTP
        # is configured on the server).
        send_welcome_support_message(
            conn, user_id, req.name.strip(), email, phone_display,
            role, own_referral_code,
        )
        # Email confirmation: new accounts get a 6-digit code on their
        # email. Owner / admin-invited accounts are already trusted.
        email_verified = bool(granted_admin_role)
        if email_verified:
            conn.execute(
                "UPDATE users SET email_verified_at = ? WHERE id = ?",
                (datetime.now(timezone.utc).isoformat(), user_id),
            )
        else:
            issue_email_verification_code(conn, user_id, req.name.strip(), email)
        queue_welcome_email(req.name.strip(), email, role, own_referral_code)
        token = create_session(conn, user_id)
        return {
            "token": token,
            "user": {
                "id": user_id,
                "name": req.name.strip(),
                "email": email,
                "role": role,
                "phone": phone_display,
                "country": country,
                "photographer_id": photographer_id,
                "admin_role": granted_admin_role,
                "permissions": user_permissions(granted_admin_role),
                "referral_code": own_referral_code,
                "email_verified": email_verified,
                "email_verification_required": not email_verified,
                **cooperative_info(conn, user_id, role),
            },
        }


@app.post("/api/auth/login")
def login(req: LoginReq, request: Request):
    email = req.email.strip().lower()
    failure_key = _login_failure_key(request, email)
    retry_after = _login_lockout_retry(failure_key)
    if retry_after:
        raise HTTPException(
            status_code=429,
            detail="محاولات دخول كتير غلط، استنى شوية وحاول تاني",
            headers={"Retry-After": str(retry_after)},
        )
    with get_db() as conn:
        row = conn.execute(
            """
            SELECT u.id, u.name, u.email, u.password_hash, u.role, u.admin_role, u.phone, u.archived_at, u.referral_code, u.email_verified_at, p.id AS photographer_id
            FROM users u
            LEFT JOIN photographers p ON p.user_id = u.id AND p.archived_at IS NULL
            WHERE u.email = ?
            """,
            (email,),
        ).fetchone()
        if not row or not verify_password(req.password, row["password_hash"]):
            _record_login_failure(failure_key)
            raise HTTPException(status_code=401, detail="البريد الإلكتروني أو كلمة المرور غير صحيحة")
        _clear_login_failures(failure_key)
        if row["archived_at"]:
            raise HTTPException(status_code=403, detail="الحساب ده مؤرشف، تواصل مع إدارة المنصة لاسترجاعه")
        token = create_session(conn, row["id"])
        return {
            "token": token,
            "user": {
                "id": row["id"],
                "name": row["name"],
                "email": row["email"],
                "role": row["role"],
                "phone": row["phone"],
                "photographer_id": row["photographer_id"],
                "admin_role": effective_admin_role(row["email"], row["admin_role"], row["role"]),
                "permissions": user_permissions(effective_admin_role(row["email"], row["admin_role"], row["role"])),
                "referral_code": row["referral_code"] or "",
                "email_verified": bool(row["email_verified_at"]),
                "email_verification_required": not bool(row["email_verified_at"]),
                **cooperative_info(conn, row["id"], row["role"]),
            },
        }


@app.post("/api/auth/logout")
def logout(authorization: Optional[str] = Header(default=None)):
    if authorization and authorization.startswith("Bearer "):
        token = authorization.split(" ", 1)[1].strip()
        with get_db() as conn:
            conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
    return {"ok": True}


@app.get("/api/auth/me")
def me(user: dict[str, Any] = Depends(get_current_user)):
    return {"user": user}


@app.post("/api/auth/email-verification/verify")
def verify_email_code(req: EmailVerifyReq,
                      user: dict[str, Any] = Depends(get_current_user)):
    code = re.sub(r"\D", "", req.code or "")
    with get_db() as conn:
        row = conn.execute(
            "SELECT email, email_verified_at, email_verify_code_hash, "
            "email_verify_expires_at, email_verify_attempts "
            "FROM users WHERE id = ?", (user["id"],),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="الحساب غير موجود")
        if row["email_verified_at"]:
            return {"ok": True, "email_verified": True, "already_verified": True}
        attempts = int(row["email_verify_attempts"] or 0)
        if attempts >= EMAIL_VERIFY_MAX_ATTEMPTS:
            raise HTTPException(
                status_code=429,
                detail="محاولات كتير غلط، اطلب كود جديد",
            )
        expires = row["email_verify_expires_at"]
        expired = True
        if expires:
            try:
                exp = datetime.fromisoformat(str(expires).replace("Z", "+00:00"))
                if exp.tzinfo is None:
                    exp = exp.replace(tzinfo=timezone.utc)
                expired = datetime.now(timezone.utc) > exp
            except Exception:
                expired = True
        if not row["email_verify_code_hash"] or expired:
            raise HTTPException(
                status_code=400,
                detail="الكود انتهت صلاحيته، اطلب كود جديد",
            )
        expected = _email_verify_code_hash(user["id"], row["email"], code)
        if len(code) != 6 or not hmac.compare_digest(
                expected, row["email_verify_code_hash"] or ""):
            attempts += 1
            conn.execute(
                "UPDATE users SET email_verify_attempts = ? WHERE id = ?",
                (attempts, user["id"]),
            )
            remaining = max(0, EMAIL_VERIFY_MAX_ATTEMPTS - attempts)
            raise HTTPException(
                status_code=400,
                detail=(f"الكود غلط، فاضل {remaining} محاولة"
                        if remaining else "محاولات كتير غلط، اطلب كود جديد"),
            )
        conn.execute(
            "UPDATE users SET email_verified_at = ?, "
            "email_verify_code_hash = '', email_verify_expires_at = NULL, "
            "email_verify_attempts = 0 WHERE id = ?",
            (datetime.now(timezone.utc).isoformat(), user["id"]),
        )
    return {"ok": True, "email_verified": True}


@app.post("/api/auth/email-verification/resend")
def resend_email_code(user: dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        row = conn.execute(
            "SELECT name, email, email_verified_at, email_verify_sent_at "
            "FROM users WHERE id = ?", (user["id"],),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="الحساب غير موجود")
        if row["email_verified_at"]:
            return {"ok": True, "email_verified": True, "already_verified": True}
        sent_at = row["email_verify_sent_at"]
        if sent_at:
            try:
                sent = datetime.fromisoformat(str(sent_at).replace("Z", "+00:00"))
                if sent.tzinfo is None:
                    sent = sent.replace(tzinfo=timezone.utc)
                wait = EMAIL_VERIFY_RESEND_COOLDOWN_SECONDS - int(
                    (datetime.now(timezone.utc) - sent).total_seconds())
                if wait > 0:
                    raise HTTPException(
                        status_code=429,
                        detail=f"استنى {wait} ثانية وبعدين اطلب كود جديد",
                        headers={"Retry-After": str(wait)},
                    )
            except HTTPException:
                raise
            except Exception:
                pass
        issue_email_verification_code(conn, user["id"], row["name"], row["email"])
    return {"ok": True, "email_verified": False,
            "email_configured": welcome_email_configured(),
            "expires_in_minutes": EMAIL_VERIFY_TTL_MINUTES}


@app.post("/api/upload")
async def upload_image(file: UploadFile = File(...), user: dict[str, Any] = Depends(get_current_user)):
    ext = Path(file.filename or "photo.jpg").suffix.lower()
    is_video = ext in VIDEO_EXTS
    if ext not in ALLOWED_EXTS and not is_video:
        raise HTTPException(status_code=400, detail="يُسمح فقط بصور JPG أو PNG أو WebP أو فيديو MP4 أو WebM أو MOV")
    # ONE total space per photographer: photos and videos together
    # must fit inside storage_limit_mb. The file itself may use up
    # to whatever space is still free. Accounts without a
    # photographer profile keep the old small per-file defaults.
    pid = user.get("photographer_id")
    state = None
    with get_db() as conn:
        if pid:
            state = photographer_storage_state(conn, pid)
    if state is not None:
        cap = state["_remaining_bytes"]
        if cap <= 0:
            raise HTTPException(status_code=400, detail=storage_full_detail(state))
    else:
        cap = (DEFAULT_VIDEO_UPLOAD_LIMIT_MB if is_video
               else DEFAULT_IMAGE_UPLOAD_LIMIT_MB) * 1024 * 1024
    filename = f"{secrets.token_hex(12)}{ext}"
    out_path = UPLOAD_DIR / filename
    part_path = UPLOAD_DIR / f".{filename}.part"
    size = 0
    try:
        with part_path.open("wb") as out:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > cap:
                    raise HTTPException(
                        status_code=400,
                        detail=(storage_full_detail(state) if state is not None
                                else (f"حجم الفيديو يجب ألا يتجاوز {DEFAULT_VIDEO_UPLOAD_LIMIT_MB} ميجابايت" if is_video
                                      else f"حجم الصورة يجب ألا يتجاوز {DEFAULT_IMAGE_UPLOAD_LIMIT_MB} ميجابايت")),
                    )
                out.write(chunk)
        if size == 0:
            raise HTTPException(status_code=400, detail="الملف فاضي")
        part_path.replace(out_path)
    except BaseException:
        part_path.unlink(missing_ok=True)
        raise
    result = {"url": f"./uploads/{filename}", "filename": filename,
              "media_type": "video" if is_video else "photo"}
    if state is not None:
        used_mb = round((state["_used_bytes"] + size) / (1024 * 1024), 1)
        result["storage_limit_mb"] = state["storage_limit_mb"]
        result["storage_used_mb"] = used_mb
        result["storage_remaining_mb"] = round(
            max(0.0, state["storage_limit_mb"] - used_mb), 1)
    return result


STAFF_LINKED_PROFILE_SQL = """
    NOT EXISTS (
        SELECT 1 FROM users su
        WHERE su.id = photographers.user_id
          AND (su.admin_role IS NOT NULL OR su.role = 'admin'
               OR lower(su.email) = '{owner}')
    )
""".replace("{owner}", OWNER_EMAIL)


def _is_staff_user(user):
    return bool(user.get("admin_role") or user.get("role") == "admin")


@app.get("/api/photographers")
def list_photographers(
    q: str = Query(default=""),
    category: str = Query(default="all"),
    country: str = Query(default="all"),
    city: str = Query(default="الكل"),
    sort: str = Query(default="rating"),
    area: str = Query(default=""),
    min_price: int = Query(default=0),
    max_price: int = Query(default=0),
    verified_only: bool = Query(default=False),
    min_rating: float = Query(default=0),
    near_country: str = Query(default=""),
    near_city: str = Query(default=""),
):
    with get_db() as conn:
        rows = conn.execute(
            f"SELECT * FROM photographers WHERE archived_at IS NULL "
            f"AND COALESCE(is_published, 1) = 1 AND {STAFF_LINKED_PROFILE_SQL}"
        ).fetchall()
        items = [serialize_photographer(conn, r, include_details=False) for r in rows]

    if category and category != "all":
        items = [x for x in items if category in x.get("specialties", [x["specialty"]])]
    if country and country not in ("all", "الكل"):
        code = country.strip().upper()
        items = [x for x in items if x["country"] == code or x["country_name"] == country.strip()]
    if city and city != "الكل":
        items = [x for x in items if x["city"] == city]
    if area and area != "الكل":
        items = [x for x in items if x["area"] == area]
    if verified_only:
        items = [x for x in items if x["verified"]]
    if min_rating:
        items = [x for x in items if x["rating"] >= min_rating]
    if min_price:
        items = [x for x in items if x["min_price_egp"] >= min_price]
    if max_price:
        items = [x for x in items if 0 < x["min_price_egp"] <= max_price]
    q_low = q.strip().lower()
    if q_low:
        items = [
            x for x in items
            if q_low in f"{x['name']} {x['specialty_label']} {x['country_name']} {x['city']} {x['area']} {x['bio']}".lower()
        ]

    if sort == "near":
        # Near me by place names only (country/city the user picked or
        # auto-detected on-device) — precise coordinates never reach us.
        def _near_key(x):
            same_city = bool(near_city) and x["city"] == near_city
            same_country = bool(near_country) and x["country"] == near_country.strip().upper()
            return (0 if same_city else 1 if same_country else 2, -x["rating"], -x["review_count"])
        items.sort(key=_near_key)
    elif sort == "newest":
        items.sort(key=lambda x: (x.get("republished_at") or x.get("created_at") or ""), reverse=True)
    elif sort == "price-asc":
        items.sort(key=lambda x: x["min_price_egp"])
    elif sort == "price-desc":
        items.sort(key=lambda x: x["min_price_egp"], reverse=True)
    elif sort == "exp":
        items.sort(key=lambda x: x["years_exp"], reverse=True)
    elif sort == "reviews":
        items.sort(key=lambda x: x["review_count"], reverse=True)
    else:
        items.sort(key=lambda x: (x["rating"], x["review_count"]), reverse=True)
    # Paid featured photographers first (stable: chosen sort kept inside
    # each group). is_featured is always False while the feature is off.
    items.sort(key=lambda x: bool(x.get("is_featured")), reverse=True)

    return {"photographers": items}


@app.get("/api/photographers/{photographer_id}")
def get_photographer(photographer_id: str, user: Optional[dict[str, Any]] = Depends(get_optional_user)):
    with get_db() as conn:
        row = conn.execute(f"SELECT * FROM photographers WHERE id = ? AND archived_at IS NULL AND {STAFF_LINKED_PROFILE_SQL}", (photographer_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="المصور غير موجود")
        published = row["is_published"] if "is_published" in row.keys() else 1
        is_owner = bool(user) and user.get("photographer_id") == photographer_id
        if not published and not is_owner and not (user and _is_staff_user(user)):
            raise HTTPException(status_code=404, detail="المصور غير موجود")
        # The total storage is visible on the profile only to
        # the photographer themself and to the owner/admin (the
        # settings permission), who gets the buttons that raise them.
        can_manage_upload_limits = bool(user) and "settings" in user.get("permissions", [])
        return {"photographer": serialize_photographer(
            conn, row, include_details=True,
            include_storage_limit=is_owner or can_manage_upload_limits)}


@app.post("/api/photographers/{photographer_id}/visit")
def record_photographer_profile_visit(photographer_id: str, req: VisitorPingReq, user: Optional[dict[str, Any]] = Depends(get_optional_user)):
    """Count one opening of this photographer's public profile.

    The client sends its random on-device visitor id; only a hash is
    stored. The photographer's own openings (and staff checks) do not
    count, so the number the photographer sees is real visitors.
    """
    visitor_id = (req.visitor_id or "").strip()
    source = (req.source or "web").strip().lower()
    if not VISITOR_ID_RE.match(visitor_id) or source not in ("web", "app"):
        raise HTTPException(status_code=400, detail="بيانات زيارة غير صحيحة")
    with get_db() as conn:
        row = conn.execute(
            f"SELECT id, is_published FROM photographers WHERE id = ? AND archived_at IS NULL AND {STAFF_LINKED_PROFILE_SQL}",
            (photographer_id,),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="المصور غير موجود")
        is_owner = bool(user) and user.get("photographer_id") == photographer_id
        if is_owner or (user and _is_staff_user(user)):
            return {"ok": True, "counted": False}
        published = row["is_published"] if "is_published" in row.keys() else 1
        if not published:
            return {"ok": True, "counted": False}
        record_profile_visit(conn, photographer_id, visitor_id, source)
    return {"ok": True, "counted": True}


@app.post("/api/photographers/{photographer_id}/reviews")
def add_review(photographer_id: str, req: ReviewCreateReq, user: Optional[dict[str, Any]] = Depends(get_optional_user)):
    # Rating is for registered CLIENT accounts only (Montaser confirmed):
    # guests, photographers and staff/admin cannot rate. A photographer
    # also cannot rate themselves, showcase profiles stay closed,
    # and each account keeps ONE review per photographer: rating again
    # updates the existing review instead of stacking duplicates.
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    with get_db() as conn:
        prow = conn.execute("SELECT id, is_showcase, user_id FROM photographers WHERE id = ? AND archived_at IS NULL", (photographer_id,)).fetchone()
        if not prow:
            raise HTTPException(status_code=404, detail="المصور غير موجود")
        if prow["is_showcase"]:
            raise HTTPException(status_code=400, detail="ده بروفايل عرض مبدئي مؤقت، والتقييمات غير متاحة عليه بعد")
        if not user:
            raise HTTPException(status_code=401, detail="سجّل الدخول الأول عشان تقيّم المصور")
        if prow["user_id"] == user["id"] or user.get("photographer_id") == photographer_id:
            raise HTTPException(status_code=400, detail="مش هينفع تقيّم نفسك")
        if user.get("role") != "client" or user.get("admin_role") or user.get("photographer_id"):
            raise HTTPException(status_code=403, detail="التقييم للعملاء المسجلين بس")
        author = (req.author or user["name"]).strip() or user["name"]
        existing = conn.execute(
            "SELECT id FROM reviews WHERE photographer_id = ? AND user_id = ?",
            (photographer_id, user["id"]),
        ).fetchone()
        if existing:
            conn.execute(
                "UPDATE reviews SET author = ?, rating = ?, comment = ?, created_at = ? WHERE id = ?",
                (author, req.rating, req.comment.strip(), now, existing["id"]),
            )
        else:
            conn.execute(
                "INSERT INTO reviews (photographer_id, user_id, author, rating, comment, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (photographer_id, user["id"], author, req.rating, req.comment.strip(), now),
            )
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (photographer_id,)).fetchone()
        return {"photographer": serialize_photographer(conn, row, include_details=True)}


# ---- Bookings ----
@app.post("/api/bookings")
def create_booking(req: BookingCreateReq, user: Optional[dict[str, Any]] = Depends(get_optional_user)):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    # Booking date must be a real, upcoming calendar date.
    try:
        booking_day = datetime.strptime(req.booking_date, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="تنسيق التاريخ يجب أن يكون YYYY-MM-DD")
    if booking_day < datetime.now(timezone.utc).date():
        raise HTTPException(status_code=400, detail="لا يمكن الحجز في تاريخ مضى، اختر موعداً قادماً")
    if not req.client_name.strip() or len(re.sub(r"\D", "", req.client_phone)) < 8:
        raise HTTPException(status_code=400, detail="من فضلك اكتب الاسم ورقم موبايل صحيح")
    with get_db() as conn:
        p = conn.execute("SELECT id, name, phone_raw, is_showcase, country, COALESCE(is_published, 1) AS is_published FROM photographers WHERE id = ? AND archived_at IS NULL", (req.photographer_id,)).fetchone()
        if not p or not p["is_published"]:
            raise HTTPException(status_code=404, detail="المصور غير موجود")
        if p["is_showcase"]:
            raise HTTPException(status_code=400, detail="ده بروفايل عرض مبدئي مؤقت لتوضيح شكل المنصة، والحجز غير متاح عليه بعد")
        # Local numbers are read in the photographer's country; +<dial>
        # numbers from anywhere in the region are kept as entered.
        client_phone_display, _client_phone_raw = normalize_phone(
            req.client_phone, p["country"] or DEFAULT_COUNTRY
        )
        # Booking is open to everyone from day one: guests, brand-new
        # clients, and with brand-new (still unverified) photographers.
        # The verified badge is a trust signal only, never a booking gate.
        # Package name/price always come from the database, never from the
        # client, so a tampered request cannot book a package for less.
        # Without a package it is a custom booking request (price agreed
        # with the photographer), so a new photographer with no packages
        # yet can still receive bookings immediately.
        if req.package_id is None:
            pkg = {"id": None, "name": "طلب حجز مخصص", "price_egp": 0}
        else:
            pkg = conn.execute(
                "SELECT id, name, price_egp FROM packages WHERE id = ? AND photographer_id = ? AND COALESCE(is_active, 1) = 1",
                (req.package_id, req.photographer_id),
            ).fetchone()
            if not pkg:
                raise HTTPException(status_code=400, detail="الباقة المختارة غير متاحة لدى هذا المصور")
        avail = conn.execute(
            "SELECT status FROM availability WHERE photographer_id = ? AND date = ?",
            (req.photographer_id, req.booking_date),
        ).fetchone()
        if avail and avail["status"] in ("busy", "booked"):
            raise HTTPException(status_code=409, detail="هذا اليوم محجوز أو غير متاح لدى المصور، اختر موعداً آخر")

        cur = conn.execute(
            """
            INSERT INTO bookings
            (photographer_id, package_id, package_name, price_egp, client_user_id, client_name, client_phone,
             booking_date, location, notes, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?)
            """,
            (
                req.photographer_id,
                pkg["id"],
                pkg["name"],
                pkg["price_egp"],
                user["id"] if user else None,
                req.client_name.strip(),
                client_phone_display,
                req.booking_date,
                req.location.strip(),
                req.notes.strip(),
                now,
            ),
        )
        booking_id = cur.lastrowid
        b = conn.execute(
            """
            SELECT b.*, COALESCE(p.name, NULLIF(b.photographer_name_snapshot, ''), 'مصور محذوف') AS photographer_name, COALESCE(p.phone_raw, '') AS phone_raw, CASE WHEN b.client_deleted = 1 THEN 2 WHEN cu.archived_at IS NOT NULL THEN 1 ELSE 0 END AS client_account_deleted, CASE WHEN b.photographer_deleted = 1 THEN 2 WHEN p.archived_at IS NOT NULL THEN 1 ELSE 0 END AS photographer_account_deleted
            FROM bookings b LEFT JOIN photographers p ON p.id = b.photographer_id LEFT JOIN users cu ON cu.id = b.client_user_id
            WHERE b.id = ?
            """,
            (booking_id,),
        ).fetchone()
        return {"booking": dict(b)}


@app.get("/api/bookings")
def list_my_bookings(user: dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        # A linked photographer profile is a capability on the same account:
        # owner/admin/client accounts keep their own bookings and also see
        # bookings sent to their photographer profile.
        rows = conn.execute(
            """
            SELECT b.*, COALESCE(p.name, NULLIF(b.photographer_name_snapshot, ''), 'مصور محذوف') AS photographer_name, COALESCE(p.phone_raw, '') AS phone_raw, CASE WHEN b.client_deleted = 1 THEN 2 WHEN cu.archived_at IS NOT NULL THEN 1 ELSE 0 END AS client_account_deleted, CASE WHEN b.photographer_deleted = 1 THEN 2 WHEN p.archived_at IS NOT NULL THEN 1 ELSE 0 END AS photographer_account_deleted
            FROM bookings b LEFT JOIN photographers p ON p.id = b.photographer_id LEFT JOIN users cu ON cu.id = b.client_user_id
            WHERE b.client_user_id = ? OR b.photographer_id = ?
            ORDER BY b.id DESC
            """,
            (user["id"], user.get("photographer_id") or ""),
        ).fetchall()
    return {"bookings": [dict(r) for r in rows]}


@app.put("/api/bookings/{booking_id}/status")
def update_booking_status(booking_id: int, req: BookingStatusReq, user: dict[str, Any] = Depends(get_current_user)):
    if req.status not in ("pending", "confirmed", "completed", "cancelled"):
        raise HTTPException(status_code=400, detail="حالة غير صالحة")
    with get_db() as conn:
        b = conn.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()
        if not b:
            raise HTTPException(status_code=404, detail="الحجز غير موجود")
        is_owner_photographer = user.get("photographer_id") == b["photographer_id"]
        is_owner_client = user["id"] == b["client_user_id"] and req.status == "cancelled"
        if not (is_owner_photographer or is_owner_client):
            raise HTTPException(status_code=403, detail="غير مصرح بتعديل هذا الحجز")

        conn.execute("UPDATE bookings SET status = ? WHERE id = ?", (req.status, booking_id))
        if req.status == "confirmed":
            conn.execute(
                "INSERT OR REPLACE INTO availability (photographer_id, date, status, note) VALUES (?, ?, 'booked', ?)",
                (b["photographer_id"], b["booking_date"], f"حجز مؤكد: {b['client_name']}"),
            )
        elif req.status == "cancelled":
            conn.execute(
                "DELETE FROM availability WHERE photographer_id = ? AND date = ? AND status = 'booked'",
                (b["photographer_id"], b["booking_date"]),
            )
        return {"ok": True, "status": req.status}


# ---- Photographer Dashboard API ----
def require_photographer(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    if not user.get("photographer_id"):
        raise HTTPException(status_code=403, detail="هذه الصفحة مخصصة لحسابات المصورين فقط")
    return user


@app.post("/api/me/photographer-profile")
def create_my_photographer_profile(
    req: PhotographerProfileCreateReq,
    user: dict[str, Any] = Depends(get_current_user),
):
    """Create/link a photographer profile to the current account.

    The session, account role, and any owner/admin permissions stay exactly
    as they are; this only adds the photographer capability to the account.
    Idempotent: an account that already has a profile gets it back.
    """
    import json

    if _is_staff_user(user):
        raise HTTPException(status_code=403, detail="حسابات فريق الإدارة ليس لها بروفايل مصور")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    with get_db() as conn:
        existing = conn.execute(
            "SELECT * FROM photographers WHERE user_id = ?", (user["id"],)
        ).fetchone()
        if existing:
            updated_user = dict(user)
            updated_user["photographer_id"] = existing["id"]
            return {
                "created": False,
                "user": updated_user,
                "photographer": serialize_photographer(conn, existing, include_details=True),
            }

        country = normalize_country(req.country)
        phone_value = (req.phone or user.get("phone") or "").strip()
        if len(re.sub(r"\D", "", phone_value)) < 8:
            raise HTTPException(status_code=400, detail="من فضلك اكتب رقم موبايل صحيح")
        phone_display, phone_raw = normalize_phone(phone_value, country)
        name = (req.name or user["name"]).strip() or user["name"]
        slug = re.sub(r"[^a-z0-9]+", "-", user["email"].split("@")[0]).strip("-") or "photographer"
        photographer_id = f"{slug}-{user['id']}"
        specs = normalize_specialties(req.specialties, req.specialty)
        spec = specs[0]
        cover = ""  # own photos become the cover/slider once uploaded
        conn.execute(
            """
            INSERT INTO photographers
            (id, user_id, name, specialty, specialty_label, specialties_json, country, city, area, phone_display, phone_raw,
             years_exp, shoots_completed, response_time, verified, bio, gear, cover_url, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 2, 0, 'خلال ساعة', 0, ?, 'Full-Frame Camera, Prime Lenses', ?, ?)
            """,
            (
                photographer_id,
                user["id"],
                name,
                spec,
                "، ".join(specialty_labels(specs)),
                __import__('json').dumps(specs),
                country,
                req.city.strip() or COUNTRY_BY_CODE[country]["cities"][0],
                ("" if req.city.strip() == "القاهرة الكبرى" else req.area.strip()),
                phone_display,
                phone_raw,
                req.bio.strip() or f"مصور متخصص في {CATEGORY_LABELS[spec]} — تواصل معي للحجز والاستفسار.",
                cover,
                now,
            ),
        )
        base = max(500, int(req.basic_price_egp or 2000))
        conn.execute(
            "INSERT INTO packages (photographer_id, name, price_egp, duration, featured, features_json) VALUES (?, ?, ?, ?, ?, ?)",
            (photographer_id, "الباقة الأساسية", base, "ساعتان", 0, json.dumps(["25 صورة معدلة", "تسليم رقمي سريع"], ensure_ascii=False)),
        )
        conn.execute(
            "INSERT INTO packages (photographer_id, name, price_egp, duration, featured, features_json) VALUES (?, ?, ?, ?, ?, ?)",
            (photographer_id, "الباقة المميزة", int(base * 2), "4 ساعات", 1, json.dumps(["60 صورة معدلة بالكامل", "تعديل ألوان احترافي"], ensure_ascii=False)),
        )
        notify_saved_alerts(conn, photographer_id)
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (photographer_id,)).fetchone()
        updated_user = dict(user)
        updated_user["photographer_id"] = photographer_id
        return {
            "created": True,
            "user": updated_user,
            "photographer": serialize_photographer(conn, row, include_details=True),
        }


def _phone_match_key(value: str) -> str:
    """Last 10 digits, so 010xxxxxxxx and +2010xxxxxxxx compare equal."""
    digits = re.sub(r"\D", "", value or "")
    return digits[-10:] if len(digits) >= 10 else ""


def _is_platform_owner(user: dict[str, Any]) -> bool:
    return user.get("admin_role") == "owner"


def _can_link_profile(user: dict[str, Any], row: sqlite3.Row) -> bool:
    """Who may link/transfer an existing real profile to their account.

    The platform owner alone may take over a profile that is already
    linked to another account (for example his own verified profile,
    created earlier under a separate photographer account). A regular
    admin may link only an unlinked profile, and everyone else may only
    claim an unlinked profile whose phone matches their own account
    phone, so nobody else can seize another photographer's profile."""
    if "is_showcase" in row.keys() and row["is_showcase"]:
        return False
    if _is_platform_owner(user):
        return True
    if row["user_id"] is not None:
        return False
    if user.get("admin_role") == "admin":
        return True
    mine = _phone_match_key(user.get("phone") or "")
    theirs = _phone_match_key(row["phone_raw"] or row["phone_display"] or "")
    return bool(mine) and mine == theirs


@app.get("/api/me/photographer-profile/linkable")
def list_linkable_photographer_profiles(user: dict[str, Any] = Depends(get_current_user)):
    """Existing profiles this account may link, with their link status.

    The owner sees every real profile (linked or not) so he can find and
    transfer his own profile even when it belongs to another account.
    Everyone else only ever sees unlinked profiles they may claim.
    ``photographer_id`` always reflects the account's current profile,
    so a stale frontend can heal itself instead of showing the create
    form to an account that is already linked."""
    if _is_staff_user(user):
        return {"photographer_id": None, "linkable": []}
    owner = _is_platform_owner(user)
    with get_db() as conn:
        if user.get("photographer_id") and not owner:
            return {"photographer_id": user["photographer_id"], "linkable": []}
        if owner:
            rows = conn.execute(
                """
                SELECT p.*, u.name AS linked_account_name, u.email AS linked_account_email
                FROM photographers p
                LEFT JOIN users u ON u.id = p.user_id
                WHERE COALESCE(p.is_showcase, 0) = 0 AND p.archived_at IS NULL
                ORDER BY (p.user_id = ?) DESC, p.verified DESC, p.name
                """,
                (user["id"],),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT p.*, NULL AS linked_account_name, NULL AS linked_account_email
                FROM photographers p
                WHERE p.user_id IS NULL AND COALESCE(p.is_showcase, 0) = 0 AND p.archived_at IS NULL
                ORDER BY p.verified DESC, p.name
                """
            ).fetchall()
        linkable = [
            {
                "id": r["id"],
                "name": r["name"],
                "specialty_label": r["specialty_label"],
                "city": r["city"],
                "area": r["area"] or "",
                "verified": bool(r["verified"]),
                "linked": r["user_id"] is not None,
                "linked_to_me": r["user_id"] == user["id"],
                # Only the owner receives other accounts' identity; the
                # query above never selects it for anyone else.
                "linked_account_name": r["linked_account_name"] if owner else None,
                "linked_account_email": r["linked_account_email"] if owner else None,
            }
            for r in rows
            if _can_link_profile(user, r)
        ]
        return {"photographer_id": user.get("photographer_id"), "linkable": linkable}


@app.post("/api/me/photographer-profile/link")
def link_existing_photographer_profile(
    req: PhotographerProfileLinkReq,
    user: dict[str, Any] = Depends(get_current_user),
):
    """Link an existing photographer profile to this account.

    Keeps the profile's verification, packages, portfolio and bookings,
    and keeps the account's session and owner/admin permissions. Never
    duplicates the profile. Only the platform owner may transfer a
    profile that is linked to another account; a regular admin or a
    client can never take a profile linked to someone else.
    Staff accounts have no photographer profile at all.
    """
    if _is_staff_user(user):
        raise HTTPException(status_code=403, detail="حسابات فريق الإدارة ليس لها بروفايل مصور")
    owner = _is_platform_owner(user)
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM photographers WHERE id = ?", (req.photographer_id,)
        ).fetchone()
        if not row or row["archived_at"]:
            raise HTTPException(status_code=404, detail="البروفايل غير موجود")
        if row["user_id"] == user["id"]:
            updated_user = dict(user)
            updated_user["photographer_id"] = row["id"]
            return {
                "linked": False,
                "transferred": False,
                "user": updated_user,
                "photographer": serialize_photographer(conn, row, include_details=True),
            }
        if "is_showcase" in row.keys() and row["is_showcase"]:
            raise HTTPException(status_code=400, detail="بروفايلات العرض المبدئي لا يمكن ربطها بحساب")
        if row["user_id"] is not None and not owner:
            raise HTTPException(status_code=409, detail="هذا البروفايل مرتبط بحساب آخر")
        if user.get("photographer_id") and not owner:
            raise HTTPException(status_code=409, detail="حسابك مرتبط ببروفايل مصور بالفعل")
        if not _can_link_profile(user, row):
            raise HTTPException(
                status_code=403,
                detail="لا يمكنك ربط هذا البروفايل: رقم موبايل حسابك لا يطابق رقم البروفايل",
            )
        transferred = row["user_id"] is not None
        if user.get("photographer_id") and user["photographer_id"] != row["id"]:
            # Owner switching to another of his profiles: release the
            # currently linked one (kept intact, just unlinked) so the
            # one-profile-per-account constraint holds without deleting
            # or duplicating anything.
            conn.execute(
                "UPDATE photographers SET user_id = NULL WHERE id = ? AND user_id = ?",
                (user["photographer_id"], user["id"]),
            )
        if owner:
            cur = conn.execute(
                "UPDATE photographers SET user_id = ? WHERE id = ?",
                (user["id"], row["id"]),
            )
        else:
            cur = conn.execute(
                "UPDATE photographers SET user_id = ? WHERE id = ? AND user_id IS NULL",
                (user["id"], row["id"]),
            )
        if cur.rowcount != 1:
            raise HTTPException(status_code=409, detail="هذا البروفايل مرتبط بحساب آخر")
        linked = conn.execute(
            "SELECT * FROM photographers WHERE id = ?", (row["id"],)
        ).fetchone()
        updated_user = dict(user)
        updated_user["photographer_id"] = linked["id"]
        return {
            "linked": True,
            "transferred": transferred,
            "user": updated_user,
            "photographer": serialize_photographer(conn, linked, include_details=True),
        }


@app.get("/api/me/photographer")
def get_my_photographer(user: dict[str, Any] = Depends(require_photographer)):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (user["photographer_id"],)).fetchone()
        bookings = conn.execute(
            """
            SELECT b.*, COALESCE(p.name, NULLIF(b.photographer_name_snapshot, ''), 'مصور محذوف') AS photographer_name, COALESCE(p.phone_raw, '') AS phone_raw, CASE WHEN b.client_deleted = 1 THEN 2 WHEN cu.archived_at IS NOT NULL THEN 1 ELSE 0 END AS client_account_deleted, CASE WHEN b.photographer_deleted = 1 THEN 2 WHEN p.archived_at IS NOT NULL THEN 1 ELSE 0 END AS photographer_account_deleted
            FROM bookings b LEFT JOIN photographers p ON p.id = b.photographer_id LEFT JOIN users cu ON cu.id = b.client_user_id
            WHERE b.photographer_id = ?
            ORDER BY b.id DESC
            """,
            (user["photographer_id"],),
        ).fetchall()
        return {
            "photographer": serialize_photographer(conn, row, include_details=True, include_hidden_packages=True, include_visit_stats=True),
            "bookings": [dict(b) for b in bookings],
        }


@app.put("/api/me/photographer")
def update_my_photographer(req: ProfileUpdateReq, user: dict[str, Any] = Depends(require_photographer)):
    pid = user["photographer_id"]
    with get_db() as conn:
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (pid,)).fetchone()
        name = (req.name or row["name"]).strip()
        specs = normalize_specialties(req.specialties, req.specialty, default=None) if (req.specialties is not None or req.specialty) else specialties_from_row(row)
        if not specs:
            raise HTTPException(status_code=400, detail="اختر تخصصًا واحدًا على الأقل")
        spec = specs[0]
        country = normalize_country(req.country) if req.country else (row["country"] or DEFAULT_COUNTRY)
        city = req.city or row["city"]
        area = "" if city == "القاهرة الكبرى" else (req.area if req.area is not None else row["area"])
        phone_display, phone_raw = (row["phone_display"], row["phone_raw"])
        if req.phone:
            phone_display, phone_raw = normalize_phone(req.phone, country)
        years = req.years_exp if req.years_exp is not None else row["years_exp"]
        resp_time = req.response_time or row["response_time"]
        bio = req.bio if req.bio is not None else row["bio"]
        gear = ", ".join(req.gear) if req.gear is not None else row["gear"]
        cover = req.cover_url or row["cover_url"]
        # avatar_url=None keeps the current photo; "" removes it.
        avatar = req.avatar_url.strip() if req.avatar_url is not None else (
            (row["avatar_url"] or "") if "avatar_url" in row.keys() else "")

        conn.execute(
            """
            UPDATE photographers
            SET name=?, specialty=?, specialty_label=?, specialties_json=?, country=?, city=?, area=?, phone_display=?, phone_raw=?,
                years_exp=?, response_time=?, bio=?, gear=?, cover_url=?, avatar_url=?
            WHERE id=?
            """,
            (name, spec, "، ".join(specialty_labels(specs)), __import__('json').dumps(specs), country, city, area, phone_display, phone_raw, years, resp_time, bio, gear, cover, avatar, pid),
        )
        conn.execute("UPDATE users SET name=? WHERE id=?", (name, user["id"]))
        updated = conn.execute("SELECT * FROM photographers WHERE id = ?", (pid,)).fetchone()
        return {"photographer": serialize_photographer(conn, updated, include_details=True, include_hidden_packages=True)}


@app.post("/api/me/packages")
def create_package(req: PackageReq, user: dict[str, Any] = Depends(require_photographer)):
    import json
    pid = user["photographer_id"]
    with get_db() as conn:
        if req.featured:
            conn.execute("UPDATE packages SET featured = 0 WHERE photographer_id = ?", (pid,))
        conn.execute(
            "INSERT INTO packages (photographer_id, name, price_egp, duration, featured, features_json) VALUES (?, ?, ?, ?, ?, ?)",
            (pid, req.name.strip(), req.price_egp, req.duration.strip(), int(req.featured), json.dumps(req.features, ensure_ascii=False)),
        )
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (pid,)).fetchone()
        return {"photographer": serialize_photographer(conn, row, include_details=True, include_hidden_packages=True)}


@app.put("/api/me/packages/{pkg_id}")
def update_package(pkg_id: int, req: PackageReq, user: dict[str, Any] = Depends(require_photographer)):
    import json
    pid = user["photographer_id"]
    with get_db() as conn:
        if req.featured:
            conn.execute("UPDATE packages SET featured = 0 WHERE photographer_id = ?", (pid,))
        res = conn.execute(
            "UPDATE packages SET name=?, price_egp=?, duration=?, featured=?, features_json=? WHERE id=? AND photographer_id=?",
            (req.name.strip(), req.price_egp, req.duration.strip(), int(req.featured), json.dumps(req.features, ensure_ascii=False), pkg_id, pid),
        )
        if res.rowcount == 0:
            raise HTTPException(status_code=404, detail="الباقة غير موجودة")
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (pid,)).fetchone()
        return {"photographer": serialize_photographer(conn, row, include_details=True, include_hidden_packages=True)}


@app.delete("/api/me/packages/{pkg_id}")
def delete_package(pkg_id: int, user: dict[str, Any] = Depends(require_photographer)):
    pid = user["photographer_id"]
    with get_db() as conn:
        conn.execute("DELETE FROM packages WHERE id = ? AND photographer_id = ?", (pkg_id, pid))
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (pid,)).fetchone()
        return {"photographer": serialize_photographer(conn, row, include_details=True, include_hidden_packages=True)}


@app.post("/api/me/portfolio")
def add_portfolio_photo(req: PortfolioAddReq, user: dict[str, Any] = Depends(require_photographer)):
    pid = user["photographer_id"]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    # The extension is the truth: a .mp4 is a video even if the client
    # forgot to say so, and a photo can never be labelled a video.
    media_type = media_type_for_url(req.image_url)
    with get_db() as conn:
        # Attaching an already-uploaded file must still fit the
        # photographer's TOTAL space (unless it already counts, e.g.
        # the same file is their avatar/cover).
        name = _local_upload_filename(req.image_url)
        if name:
            state = photographer_storage_state(conn, pid)
            counted = conn.execute(
                "SELECT 1 FROM portfolio_items WHERE photographer_id = ? AND image_url = ?",
                (pid, req.image_url)).fetchone()
            prow = conn.execute(
                "SELECT avatar_url, cover_url FROM photographers WHERE id = ?",
                (pid,)).fetchone()
            already = bool(counted) or (prow and req.image_url in (
                prow["avatar_url"] or "", prow["cover_url"] or ""))
            if not already:
                try:
                    fsize = (UPLOAD_DIR / name).stat().st_size
                except OSError:
                    fsize = 0
                if fsize > state["_remaining_bytes"]:
                    raise HTTPException(status_code=400,
                                        detail=storage_full_detail(state))
        conn.execute(
            "INSERT INTO portfolio_items (photographer_id, image_url, title, created_at, media_type) VALUES (?, ?, ?, ?, ?)",
            (pid, req.image_url, req.title.strip() or "عمل جديد", now, media_type),
        )
        if media_type == "photo" and req.image_url not in STOCK_COVER_URLS:
            # Their own photo replaces any empty/shared-stock cover.
            conn.execute(
                "UPDATE photographers SET cover_url = ? WHERE id = ? AND (cover_url = '' OR cover_url IN (%s))"
                % ",".join("?" * len(STOCK_COVER_URLS)),
                (req.image_url, pid, *sorted(STOCK_COVER_URLS)),
            )
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (pid,)).fetchone()
        return {"photographer": serialize_photographer(conn, row, include_details=True, include_hidden_packages=True)}


@app.delete("/api/me/portfolio/{item_id}")
def delete_portfolio_photo(item_id: int, user: dict[str, Any] = Depends(require_photographer)):
    pid = user["photographer_id"]
    with get_db() as conn:
        item = conn.execute(
            "SELECT image_url FROM portfolio_items WHERE id = ? AND photographer_id = ?", (item_id, pid)
        ).fetchone()
        conn.execute("DELETE FROM portfolio_items WHERE id = ? AND photographer_id = ?", (item_id, pid))
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (pid,)).fetchone()
        if item:
            # Deleting frees the space for real: remove the file when
            # nothing else (portfolio/avatar/cover) still uses it.
            name = _local_upload_filename(item["image_url"])
            if name:
                still = conn.execute(
                    "SELECT 1 FROM portfolio_items WHERE image_url = ? LIMIT 1",
                    (item["image_url"],)).fetchone()
                if not still and row and item["image_url"] not in (
                        row["avatar_url"] or "",):
                    (UPLOAD_DIR / name).unlink(missing_ok=True)
        if item and row and row["cover_url"] == item["image_url"]:
            nxt = own_cover_photos(conn, pid, bool(row["is_showcase"]) if "is_showcase" in row.keys() else False)
            conn.execute("UPDATE photographers SET cover_url = ? WHERE id = ?", (nxt[0] if nxt else "", pid))
            row = conn.execute("SELECT * FROM photographers WHERE id = ?", (pid,)).fetchone()
        return {"photographer": serialize_photographer(conn, row, include_details=True, include_hidden_packages=True)}


@app.post("/api/me/availability")
def set_availability(req: AvailabilityReq, user: dict[str, Any] = Depends(require_photographer)):
    pid = user["photographer_id"]
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", req.date):
        raise HTTPException(status_code=400, detail="تنسيق التاريخ يجب أن يكون YYYY-MM-DD")
    with get_db() as conn:
        _apply_availability(conn, pid, [req.date], req.status, req.note)
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (pid,)).fetchone()
        return {"photographer": serialize_photographer(conn, row, include_details=True, include_hidden_packages=True)}


def _apply_availability(conn, pid, dates, status, note):
    """Mark any number of days available (فاضي) or busy (مش فاضي).

    Booked days are never overwritten. Available days are stored explicitly
    so the photographer sees two fixed lists: free days and busy days.
    """
    if status not in ("available", "busy"):
        raise HTTPException(status_code=400, detail="الحالة يجب أن تكون متاح أو غير متاح")
    for d in dates:
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", d):
            raise HTTPException(status_code=400, detail="تنسيق التاريخ يجب أن يكون YYYY-MM-DD")
        existing = conn.execute(
            "SELECT status FROM availability WHERE photographer_id = ? AND date = ?", (pid, d)
        ).fetchone()
        if existing and existing["status"] == "booked":
            continue
        conn.execute(
            "INSERT OR REPLACE INTO availability (photographer_id, date, status, note) VALUES (?, ?, ?, ?)",
            (pid, d, status, note.strip() or ("متاح" if status == "available" else "غير متاح")),
        )


@app.post("/api/me/availability/bulk")
def set_availability_bulk(req: AvailabilityBulkReq, user: dict[str, Any] = Depends(require_photographer)):
    pid = user["photographer_id"]
    dates = sorted(set(req.dates))
    if not dates:
        raise HTTPException(status_code=400, detail="حدد يوم واحد على الأقل")
    with get_db() as conn:
        _apply_availability(conn, pid, dates, req.status, req.note)
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (pid,)).fetchone()
        return {"photographer": serialize_photographer(conn, row, include_details=True, include_hidden_packages=True)}



# ---- Easy profile/package management (pause, republish, duplicate) ----
@app.put("/api/me/photographer/visibility")
def set_my_profile_visibility(req: ProfileVisibilityReq, user: dict[str, Any] = Depends(require_photographer)):
    """Pause (hide from public) or re-publish my profile, Dubizzle-style."""
    pid = user["photographer_id"]
    stamp = datetime.now(timezone.utc).isoformat()
    with get_db() as conn:
        if req.is_published:
            conn.execute(
                "UPDATE photographers SET is_published = 1, republished_at = ? WHERE id = ?",
                (stamp, pid),
            )
        else:
            conn.execute("UPDATE photographers SET is_published = 0 WHERE id = ?", (pid,))
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (pid,)).fetchone()
        return {"photographer": serialize_photographer(conn, row, include_details=True, include_hidden_packages=True)}


@app.post("/api/me/photographer/republish")
def republish_my_profile(user: dict[str, Any] = Depends(require_photographer)):
    """Re-publish: profile goes back on top of the newest sort."""
    pid = user["photographer_id"]
    stamp = datetime.now(timezone.utc).isoformat()
    with get_db() as conn:
        conn.execute(
            "UPDATE photographers SET is_published = 1, republished_at = ? WHERE id = ?",
            (stamp, pid),
        )
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (pid,)).fetchone()
        return {"photographer": serialize_photographer(conn, row, include_details=True, include_hidden_packages=True)}


@app.post("/api/me/packages/{pkg_id}/duplicate")
def duplicate_package(pkg_id: int, user: dict[str, Any] = Depends(require_photographer)):
    pid = user["photographer_id"]
    with get_db() as conn:
        pkg = conn.execute(
            "SELECT * FROM packages WHERE id = ? AND photographer_id = ?", (pkg_id, pid)
        ).fetchone()
        if not pkg:
            raise HTTPException(status_code=404, detail="الباقة غير موجودة")
        conn.execute(
            "INSERT INTO packages (photographer_id, name, price_egp, duration, featured, features_json, is_active) "
            "VALUES (?, ?, ?, ?, 0, ?, COALESCE(?, 1))",
            (pid, (pkg["name"] + " (نسخة)")[:80], pkg["price_egp"], pkg["duration"],
             pkg["features_json"], pkg["is_active"] if "is_active" in pkg.keys() else 1),
        )
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (pid,)).fetchone()
        return {"photographer": serialize_photographer(conn, row, include_details=True, include_hidden_packages=True)}


@app.put("/api/me/packages/{pkg_id}/visibility")
def set_package_visibility(pkg_id: int, req: ProfileVisibilityReq, user: dict[str, Any] = Depends(require_photographer)):
    pid = user["photographer_id"]
    with get_db() as conn:
        res = conn.execute(
            "UPDATE packages SET is_active = ? WHERE id = ? AND photographer_id = ?",
            (int(req.is_published), pkg_id, pid),
        )
        if res.rowcount == 0:
            raise HTTPException(status_code=404, detail="الباقة غير موجودة")
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (pid,)).fetchone()
        return {"photographer": serialize_photographer(conn, row, include_details=True, include_hidden_packages=True)}


# ---- Direct client<->photographer chat ----
def _chat_role(conv, user):
    if conv["client_user_id"] == user["id"]:
        return "client"
    if conv["photographer_user_id"] == user["id"]:
        return "photographer"
    return None


def _chat_serialize(conn, conv, user, include_messages=False):
    role = _chat_role(conv, user)
    other = conn.execute(
        "SELECT id, name, role FROM users WHERE id = ?",
        (conv["photographer_user_id"] if role == "client" else conv["client_user_id"],),
    ).fetchone()
    prow = conn.execute(
        "SELECT name, cover_url, avatar_url FROM photographers WHERE id = ?", (conv["photographer_id"],)
    ).fetchone()
    last = conn.execute(
        "SELECT body FROM chat_messages WHERE conversation_id = ? ORDER BY id DESC LIMIT 1",
        (conv["id"],),
    ).fetchone()
    data = {
        "id": conv["id"],
        "photographer_id": conv["photographer_id"],
        "photographer_name": prow["name"] if prow else "",
        "photographer_avatar": (prow["avatar_url"] or "") if prow and "avatar_url" in prow.keys() else "",
        "other_name": (prow["name"] if role == "client" and prow else (other["name"] if other else "")),
        **({"other_" + k: v for k, v in cooperative_info(
            conn, other["id"] if other else None,
            "photographer" if role == "client" else "client").items()}),
        "my_role": role,
        "unread": int(conv["unread_client"] if role == "client" else conv["unread_photographer"]),
        "last_body": last["body"] if last else "",
        "last_message_at": conv["last_message_at"],
        "created_at": conv["created_at"],
    }
    if include_messages:
        data["messages"] = [
            dict(r) for r in conn.execute(
                "SELECT id, sender_user_id, sender_role, body, created_at FROM chat_messages "
                "WHERE conversation_id = ? ORDER BY id ASC LIMIT 500", (conv["id"],),
            ).fetchall()
        ]
        for m in data["messages"]:
            m["mine"] = m["sender_user_id"] == user["id"]
    return data


@app.post("/api/chat/start")
def chat_start(req: ChatStartReq, user: dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        prow = conn.execute(
            "SELECT * FROM photographers WHERE id = ? AND archived_at IS NULL",
            (req.photographer_id,),
        ).fetchone()
        if not prow or not (prow["is_published"] if "is_published" in prow.keys() else 1):
            raise HTTPException(status_code=404, detail="المصور غير موجود")
        if prow["is_showcase"]:
            raise HTTPException(status_code=400, detail="ده بروفايل عرض مبدئي مؤقت، والمراسلة غير متاحة عليه بعد")
        if prow["user_id"] == user["id"] or user.get("photographer_id") == req.photographer_id:
            raise HTTPException(status_code=400, detail="دي صفحتك أنت، ما تقدرش تراسل نفسك")
        if not prow["user_id"]:
            raise HTTPException(status_code=400, detail="المصور ده لسه ما ربطش حسابه، تواصل معاه بالتليفون أو واتساب")
        stamp = datetime.now(timezone.utc).isoformat()
        conn.execute(
            "INSERT OR IGNORE INTO chat_conversations "
            "(client_user_id, photographer_id, photographer_user_id, created_at, updated_at, last_message_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user["id"], req.photographer_id, prow["user_id"], stamp, stamp, stamp),
        )
        conv = conn.execute(
            "SELECT * FROM chat_conversations WHERE client_user_id = ? AND photographer_id = ?",
            (user["id"], req.photographer_id),
        ).fetchone()
        return {"conversation": _chat_serialize(conn, conv, user, include_messages=True)}


@app.get("/api/chat/conversations")
def chat_conversations(user: dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM chat_conversations WHERE client_user_id = ? OR photographer_user_id = ? "
            "ORDER BY last_message_at DESC, id DESC",
            (user["id"], user["id"]),
        ).fetchall()
        items = [_chat_serialize(conn, r, user) for r in rows]
        return {"conversations": items, "unread": sum(i["unread"] for i in items)}


@app.get("/api/chat/unread")
def chat_unread(user: dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        row = conn.execute(
            "SELECT COALESCE(SUM(CASE WHEN client_user_id = ? THEN unread_client "
            "ELSE unread_photographer END), 0) AS n FROM chat_conversations "
            "WHERE client_user_id = ? OR photographer_user_id = ?",
            (user["id"], user["id"], user["id"]),
        ).fetchone()
        return {"unread": int(row["n"])}


@app.get("/api/chat/conversations/{conversation_id}")
def chat_thread(conversation_id: int, user: dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        conv = conn.execute(
            "SELECT * FROM chat_conversations WHERE id = ?", (conversation_id,)
        ).fetchone()
        if not conv or not _chat_role(conv, user):
            raise HTTPException(status_code=404, detail="المحادثة غير موجودة")
        role = _chat_role(conv, user)
        conn.execute(
            f"UPDATE chat_conversations SET unread_{role} = 0 WHERE id = ?", (conversation_id,)
        )
        conv = conn.execute(
            "SELECT * FROM chat_conversations WHERE id = ?", (conversation_id,)
        ).fetchone()
        return {"conversation": _chat_serialize(conn, conv, user, include_messages=True)}


@app.post("/api/chat/conversations/{conversation_id}/messages")
def chat_send(conversation_id: int, req: ChatMessageReq, user: dict[str, Any] = Depends(get_current_user)):
    body = support_clean_body(req.body)
    now = datetime.now(timezone.utc)
    stamp = now.isoformat()
    with get_db() as conn:
        conv = conn.execute(
            "SELECT * FROM chat_conversations WHERE id = ?", (conversation_id,)
        ).fetchone()
        role = _chat_role(conv, user) if conv else None
        if not conv or not role:
            raise HTTPException(status_code=404, detail="المحادثة غير موجودة")
        recent = conn.execute(
            "SELECT body, created_at FROM chat_messages WHERE conversation_id = ? "
            "AND sender_user_id = ? ORDER BY id DESC LIMIT 30",
            (conversation_id, user["id"]),
        ).fetchall()
        minute_ago = (now - timedelta(minutes=1)).isoformat()
        hour_ago = (now - timedelta(hours=1)).isoformat()
        if sum(1 for r in recent if r["created_at"] >= minute_ago) >= 10:
            raise HTTPException(status_code=429, detail="رسائل كتير بسرعة، استنى دقيقة وابعت تاني")
        if sum(1 for r in recent if r["created_at"] >= hour_ago) >= 60:
            raise HTTPException(status_code=429, detail="وصلت لحد الرسائل دلوقتي، حاول بعد ساعة")
        if recent and recent[0]["body"] == body and recent[0]["created_at"] >= minute_ago:
            raise HTTPException(status_code=400, detail="الرسالة دي اتبعتت خلاص")
        conn.execute(
            "INSERT INTO chat_messages (conversation_id, sender_user_id, sender_role, body, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (conversation_id, user["id"], role, body, stamp),
        )
        other_unread = "unread_photographer" if role == "client" else "unread_client"
        conn.execute(
            f"UPDATE chat_conversations SET {other_unread} = {other_unread} + 1, "
            "updated_at = ?, last_message_at = ? WHERE id = ?",
            (stamp, stamp, conversation_id),
        )
        conv = conn.execute(
            "SELECT * FROM chat_conversations WHERE id = ?", (conversation_id,)
        ).fetchone()
        return {"conversation": _chat_serialize(conn, conv, user, include_messages=True)}


# ---- Saved alerts ----
def _alert_serialize(conn, alert):
    notes = conn.execute(
        "SELECT n.id, n.photographer_id, n.seen, n.created_at, p.name, p.city, p.area, "
        "p.country, p.specialty_label, p.cover_url FROM alert_notifications n "
        "LEFT JOIN photographers p ON p.id = n.photographer_id "
        "WHERE n.alert_id = ? ORDER BY n.id DESC LIMIT 20",
        (alert["id"],),
    ).fetchall()
    return {
        "id": alert["id"],
        "country": alert["country"], "city": alert["city"],
        "area": alert["area"], "specialty": alert["specialty"],
        "created_at": alert["created_at"],
        "unseen": sum(1 for n in notes if not n["seen"]),
        "notifications": [dict(n) for n in notes],
    }


@app.post("/api/alerts")
def create_saved_alert(req: SavedAlertReq, user: dict[str, Any] = Depends(get_current_user)):
    country = normalize_country(req.country) if req.country and req.country != "all" else ""
    city = "" if req.city in ("", "الكل") else req.city.strip()
    area = "" if req.area in ("", "الكل") else req.area.strip()
    specialty = "" if req.specialty in ("", "all") else req.specialty.strip()
    if specialty and specialty not in CATEGORY_LABELS:
        raise HTTPException(status_code=400, detail="تخصص غير معروف")
    stamp = datetime.now(timezone.utc).isoformat()
    with get_db() as conn:
        existing = conn.execute(
            "SELECT * FROM saved_alerts WHERE user_id = ? AND country = ? AND city = ? "
            "AND area = ? AND specialty = ?",
            (user["id"], country, city, area, specialty),
        ).fetchone()
        if existing:
            return {"alert": _alert_serialize(conn, existing), "created": False}
        cur = conn.execute(
            "INSERT INTO saved_alerts (user_id, country, city, area, specialty, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user["id"], country, city, area, specialty, stamp),
        )
        alert = conn.execute(
            "SELECT * FROM saved_alerts WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
        return {"alert": _alert_serialize(conn, alert), "created": True}


@app.get("/api/alerts")
def list_saved_alerts(user: dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM saved_alerts WHERE user_id = ? ORDER BY id DESC", (user["id"],)
        ).fetchall()
        items = [_alert_serialize(conn, r) for r in rows]
        return {"alerts": items, "unseen": sum(i["unseen"] for i in items)}


@app.get("/api/alerts/unseen")
def saved_alerts_unseen(user: dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS n FROM alert_notifications WHERE user_id = ? AND seen = 0",
            (user["id"],),
        ).fetchone()
        return {"unseen": int(row["n"])}


@app.post("/api/alerts/seen")
def mark_saved_alerts_seen(user: dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        conn.execute(
            "UPDATE alert_notifications SET seen = 1 WHERE user_id = ?", (user["id"],)
        )
        return {"ok": True, "unseen": 0}


@app.delete("/api/alerts/{alert_id}")
def delete_saved_alert(alert_id: int, user: dict[str, Any] = Depends(get_current_user)):
    with get_db() as conn:
        conn.execute(
            "DELETE FROM alert_notifications WHERE alert_id = ? AND user_id = ?",
            (alert_id, user["id"]),
        )
        res = conn.execute(
            "DELETE FROM saved_alerts WHERE id = ? AND user_id = ?", (alert_id, user["id"])
        )
        if res.rowcount == 0:
            raise HTTPException(status_code=404, detail="التنبيه غير موجود")
        return {"ok": True}


# ---- Admin Control Panel API ----

# ---- Support chat ----
SUPPORT_GUEST_RE = re.compile(r"^[A-Za-z0-9_-]{24,80}$")


def support_guest_hash(guest_id: str) -> str:
    return hashlib.sha256(f"kadr-support-guest:{guest_id}".encode()).hexdigest()


def support_clean_body(raw: str) -> str:
    body = re.sub(r"\s+", " ", (raw or "")).strip()
    if not body:
        raise HTTPException(status_code=400, detail="اكتب رسالتك الأول")
    if len(body) > 1000:
        raise HTTPException(status_code=400, detail="الرسالة طويلة، اختصرها شوية")
    if len(re.findall(r"https?://|www\.", body, flags=re.I)) > 2:
        raise HTTPException(status_code=400, detail="روابط كتير في الرسالة، ابعتها من غير روابط")
    return body


def support_find_conversation(conn, user, guest_id: str):
    if user:
        return conn.execute(
            "SELECT * FROM support_conversations WHERE user_id = ?", (user["id"],)
        ).fetchone()
    guest_id = (guest_id or "").strip()
    if not SUPPORT_GUEST_RE.match(guest_id):
        return None
    return conn.execute(
        "SELECT * FROM support_conversations WHERE guest_key_hash = ?",
        (support_guest_hash(guest_id),),
    ).fetchone()


SUPPORT_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")


def support_contact(req, user):
    """Contact details stored with the thread for the admin team.

    Signed-in users: the account email (and account phone) go with the
    message automatically, whatever the client sends. Guests must give
    a mobile number (mandatory) and may add a personal email.
    """
    if user:
        return (user.get("email") or "").strip().lower(), (user.get("phone") or "").strip()
    phone_raw = (req.phone or "").strip()
    if not phone_raw:
        raise HTTPException(status_code=400, detail="اكتب رقم موبايلك عشان نقدر نتواصل معاك")
    phone, _intl = normalize_phone(phone_raw)
    email = (req.email or "").strip().lower()
    if email and not SUPPORT_EMAIL_RE.match(email):
        raise HTTPException(status_code=400, detail="الإيميل الشخصي غير صحيح، راجعه وحاول تاني")
    return email, phone


def support_mark_seen(conn, conv_id, sender_type):
    """Mark the other side's messages as seen (✓✓) in this thread."""
    cols = [r[1] for r in conn.execute("PRAGMA table_info(support_messages)").fetchall()]
    if "read_at" not in cols:
        return
    conn.execute(
        "UPDATE support_messages SET read_at = ? WHERE conversation_id = ? "
        "AND sender_type = ? AND read_at IS NULL",
        (datetime.now(timezone.utc).isoformat(), conv_id, sender_type),
    )


def support_serialize(conn, conv, include_messages=True):
    if conv is None:
        return {"conversation": None, "messages": [], "unread": 0}
    data = {
        "id": conv["id"],
        "display_name": conv["display_name"],
        "contact_email": conv["contact_email"] if "contact_email" in conv.keys() else "",
        "contact_phone": conv["contact_phone"] if "contact_phone" in conv.keys() else "",
        "status": conv["status"],
        "is_guest": conv["user_id"] is None,
        "unread_admin": conv["unread_admin"],
        "unread_user": conv["unread_user"],
        "created_at": conv["created_at"],
        "last_message_at": conv["last_message_at"],
    }
    messages = []
    if include_messages:
        cols = [r[1] for r in conn.execute("PRAGMA table_info(support_messages)").fetchall()]
        read_expr = "read_at" if "read_at" in cols else "NULL AS read_at"
        messages = []
        for r in conn.execute(
            f"SELECT id, sender_type, body, created_at, {read_expr} FROM support_messages "
            "WHERE conversation_id = ? ORDER BY id ASC LIMIT 500",
            (conv["id"],),
        ).fetchall():
            msg = dict(r)
            msg["seen"] = bool(msg.get("read_at"))
            messages.append(msg)
    return {"conversation": data, "messages": messages}


@app.get("/api/support/conversation")
def support_my_conversation(
    guest_id: str = "",
    user: Optional[dict[str, Any]] = Depends(get_optional_user),
):
    """The caller's own support thread (account or guest device)."""
    with get_db() as conn:
        conv = support_find_conversation(conn, user, guest_id)
        if conv is None:
            return {"conversation": None, "messages": [], "unread": 0}
        conn.execute(
            "UPDATE support_conversations SET unread_user = 0 WHERE id = ?", (conv["id"],)
        )
        support_mark_seen(conn, conv["id"], "admin")
        conv = conn.execute(
            "SELECT * FROM support_conversations WHERE id = ?", (conv["id"],)
        ).fetchone()
        out = support_serialize(conn, conv)
        out["unread"] = 0
        return out


@app.get("/api/support/unread")
def support_unread_count(
    guest_id: str = "",
    user: Optional[dict[str, Any]] = Depends(get_optional_user),
):
    """Unread admin replies for the caller's own thread (red badge).

    Read-only on purpose: checking the badge must not mark replies
    read; only opening the chat (GET /api/support/conversation) does.
    """
    with get_db() as conn:
        conv = support_find_conversation(conn, user, guest_id)
        return {"unread": int(conv["unread_user"]) if conv is not None else 0}


@app.post("/api/support/messages")
def support_send_message(
    req: SupportMessageReq,
    user: Optional[dict[str, Any]] = Depends(get_optional_user),
):
    """Send a support message as a guest or a signed-in user.

    Spam protection: honeypot field, link cap, per-thread rate limits
    (5/minute, 30/hour) and duplicate suppression. Only a hash of the
    random guest id is stored; no IP address is kept.
    """
    if (req.website or "").strip():
        raise HTTPException(status_code=400, detail="تعذر إرسال الرسالة")
    body = support_clean_body(req.body)
    contact_email, contact_phone = support_contact(req, user)
    guest_id = (req.guest_id or "").strip()
    if not user and not SUPPORT_GUEST_RE.match(guest_id):
        raise HTTPException(status_code=400, detail="تعذر بدء المحادثة، حدّث الصفحة وحاول تاني")
    now = datetime.now(timezone.utc)
    stamp = now.isoformat()
    with get_db() as conn:
        conv = support_find_conversation(conn, user, guest_id)
        if conv is None:
            name = (user["name"] if user else (req.name or "").strip())[:80] or "زائر"
            cur = conn.execute(
                "INSERT INTO support_conversations "
                "(user_id, guest_key_hash, display_name, contact_email, contact_phone, "
                "created_at, updated_at, last_message_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    user["id"] if user else None,
                    None if user else support_guest_hash(guest_id),
                    name, contact_email, contact_phone, stamp, stamp, stamp,
                ),
            )
            conv_id = cur.lastrowid
        else:
            conv_id = conv["id"]
            # Keep the contact details current with every message; a
            # guest thread created before this rule gets its mandatory
            # mobile on the next message.
            conn.execute(
                "UPDATE support_conversations SET contact_email = ?, contact_phone = ? WHERE id = ?",
                (contact_email or (conv["contact_email"] if "contact_email" in conv.keys() else ""),
                 contact_phone or (conv["contact_phone"] if "contact_phone" in conv.keys() else ""),
                 conv_id),
            )
            if conv["status"] == "closed":
                conn.execute(
                    "UPDATE support_conversations SET status = 'open' WHERE id = ?", (conv_id,)
                )
        recent = conn.execute(
            "SELECT body, created_at FROM support_messages WHERE conversation_id = ? "
            "AND sender_type = 'user' ORDER BY id DESC LIMIT 30",
            (conv_id,),
        ).fetchall()
        minute_ago = (now - timedelta(minutes=1)).isoformat()
        hour_ago = (now - timedelta(hours=1)).isoformat()
        if sum(1 for r in recent if r["created_at"] >= minute_ago) >= 5:
            raise HTTPException(status_code=429, detail="رسائل كتير بسرعة، استنى دقيقة وابعت تاني")
        if sum(1 for r in recent if r["created_at"] >= hour_ago) >= 30:
            raise HTTPException(status_code=429, detail="وصلت لحد الرسائل دلوقتي، حاول بعد ساعة")
        if recent and recent[0]["body"] == body and recent[0]["created_at"] >= minute_ago:
            raise HTTPException(status_code=400, detail="الرسالة دي اتبعتت خلاص")
        support_mark_seen(conn, conv_id, "admin")
        conn.execute(
            "INSERT INTO support_messages (conversation_id, sender_type, sender_user_id, body, created_at) "
            "VALUES (?, 'user', ?, ?, ?)",
            (conv_id, user["id"] if user else None, body, stamp),
        )
        conn.execute(
            "UPDATE support_conversations SET unread_admin = unread_admin + 1, "
            "updated_at = ?, last_message_at = ? WHERE id = ?",
            (stamp, stamp, conv_id),
        )
        conv = conn.execute(
            "SELECT * FROM support_conversations WHERE id = ?", (conv_id,)
        ).fetchone()
        return support_serialize(conn, conv)


@app.get("/api/admin/support/conversations")
def admin_support_conversations(user: dict[str, Any] = Depends(require_permission("support"))):
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT c.*, u.role AS account_role,
                   COALESCE(NULLIF(c.contact_email, ''), u.email, '') AS shown_email,
                   COALESCE(NULLIF(c.contact_phone, ''), u.phone, '') AS shown_phone,
                   (SELECT body FROM support_messages m WHERE m.conversation_id = c.id
                    ORDER BY m.id DESC LIMIT 1) AS last_body
            FROM support_conversations c
            LEFT JOIN users u ON u.id = c.user_id
            ORDER BY c.unread_admin DESC, c.last_message_at DESC
            LIMIT 200
            """
        ).fetchall()
        conversations = []
        for r in rows:
            conversations.append({
                "id": r["id"],
                "display_name": r["display_name"],
                "contact_email": r["shown_email"],
                "contact_phone": r["shown_phone"],
                "is_guest": r["user_id"] is None,
                "account_role": r["account_role"],
                "status": r["status"],
                "unread_admin": r["unread_admin"],
                "last_message_at": r["last_message_at"],
                "last_body": (r["last_body"] or "")[:140],
            })
        unread = conn.execute(
            "SELECT COALESCE(SUM(unread_admin),0) FROM support_conversations"
        ).fetchone()[0]
        return {"conversations": conversations, "unread_total": unread}


@app.get("/api/admin/support/conversations/{conversation_id}")
def admin_support_conversation(
    conversation_id: int,
    user: dict[str, Any] = Depends(require_permission("support")),
):
    with get_db() as conn:
        conv = conn.execute(
            "SELECT * FROM support_conversations WHERE id = ?", (conversation_id,)
        ).fetchone()
        if conv is None:
            raise HTTPException(status_code=404, detail="المحادثة غير موجودة")
        conn.execute(
            "UPDATE support_conversations SET unread_admin = 0 WHERE id = ?", (conversation_id,)
        )
        support_mark_seen(conn, conversation_id, "user")
        conv = conn.execute(
            "SELECT c.*, COALESCE(NULLIF(c.contact_email, ''), u.email, '') AS contact_email, "
            "COALESCE(NULLIF(c.contact_phone, ''), u.phone, '') AS contact_phone "
            "FROM support_conversations c LEFT JOIN users u ON u.id = c.user_id WHERE c.id = ?",
            (conversation_id,),
        ).fetchone()
        return support_serialize(conn, conv)


@app.post("/api/admin/support/conversations/{conversation_id}/reply")
def admin_support_reply(
    conversation_id: int,
    req: SupportReplyReq,
    user: dict[str, Any] = Depends(require_permission("support")),
):
    body = support_clean_body(req.body)
    stamp = datetime.now(timezone.utc).isoformat()
    with get_db() as conn:
        conv = conn.execute(
            "SELECT * FROM support_conversations WHERE id = ?", (conversation_id,)
        ).fetchone()
        if conv is None:
            raise HTTPException(status_code=404, detail="المحادثة غير موجودة")
        support_mark_seen(conn, conversation_id, "user")
        conn.execute(
            "INSERT INTO support_messages (conversation_id, sender_type, sender_user_id, body, created_at) "
            "VALUES (?, 'admin', ?, ?, ?)",
            (conversation_id, user["id"], body, stamp),
        )
        conn.execute(
            "UPDATE support_conversations SET unread_user = unread_user + 1, unread_admin = 0, "
            "status = 'open', updated_at = ?, last_message_at = ? WHERE id = ?",
            (stamp, stamp, conversation_id),
        )
        conv = conn.execute(
            "SELECT * FROM support_conversations WHERE id = ?", (conversation_id,)
        ).fetchone()
        return support_serialize(conn, conv)


@app.put("/api/admin/support/conversations/{conversation_id}/status")
def admin_support_status(
    conversation_id: int,
    req: BookingStatusReq,
    user: dict[str, Any] = Depends(require_permission("support")),
):
    if req.status not in ("open", "closed"):
        raise HTTPException(status_code=400, detail="حالة غير صحيحة")
    with get_db() as conn:
        cur = conn.execute(
            "UPDATE support_conversations SET status = ? WHERE id = ?",
            (req.status, conversation_id),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="المحادثة غير موجودة")
        conv = conn.execute(
            "SELECT * FROM support_conversations WHERE id = ?", (conversation_id,)
        ).fetchone()
        return support_serialize(conn, conv)



@app.post("/api/admin/support/welcome/{user_id}")
def admin_send_welcome(user_id: int, req: Optional[WelcomeSendReq] = None,
                       user: dict[str, Any] = Depends(require_permission("support"))):
    """Site tool: (re)send the welcome to an existing account.

    The admin picks the channel: "email", "support", or "both"
    (default, so older callers keep working). Only the chosen
    channel is used. The email only actually goes out once SMTP is
    configured on the server; email_configured says which.
    """
    channel = (req.channel if req else "both").strip().lower()
    if channel not in ("email", "support", "both"):
        raise HTTPException(status_code=400, detail="قناة إرسال غير صحيحة")
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, name, email, phone, role, referral_code, archived_at "
            "FROM users WHERE id = ?", (user_id,),
        ).fetchone()
        if row is None or row["archived_at"] is not None:
            raise HTTPException(status_code=404, detail="الحساب غير موجود")
        referral_code = row["referral_code"] or ""
        if not referral_code:
            referral_code = make_referral_code(conn)
            conn.execute("UPDATE users SET referral_code = ? WHERE id = ?",
                         (referral_code, user_id))
        sent = False
        if channel in ("support", "both"):
            sent = send_welcome_support_message(
                conn, user_id, row["name"], row["email"], row["phone"] or "",
                row["role"], referral_code, force=True,
            )
        email_queued = False
        if channel in ("email", "both"):
            email_queued = welcome_email_configured()
            queue_welcome_email(row["name"], row["email"], row["role"], referral_code)
        return {"ok": True, "channel": channel, "support_sent": sent,
                "email_queued": email_queued,
                "email_configured": welcome_email_configured()}


# ---- Featured (paid) photographers: endpoints (disabled by default) ----
def _featured_order_dict(r) -> dict:
    return {
        "id": r["id"], "photographer_id": r["photographer_id"],
        "photographer_name": r["photographer_name"] if "photographer_name" in r.keys() else "",
        "days": r["days"], "price_egp": r["price_egp"],
        "payment_note": r["payment_note"], "status": r["status"],
        "created_at": r["created_at"], "decided_at": r["decided_at"],
        "starts_at": r["starts_at"], "ends_at": r["ends_at"],
    }


@app.get("/api/me/featured")
def my_featured(user: dict[str, Any] = Depends(require_photographer)):
    with get_db() as conn:
        cfg = featured_config(conn)
        if not cfg["enabled"]:
            return {"enabled": False, "plans": [], "orders": [],
                    "is_featured": False, "featured_until": None}
        row = conn.execute(
            "SELECT * FROM photographers WHERE id = ?", (user["photographer_id"],)
        ).fetchone()
        until = featured_active_until(row, True) if row else None
        orders = conn.execute(
            """SELECT o.*, p.name AS photographer_name FROM featured_orders o
               JOIN photographers p ON p.id = o.photographer_id
               WHERE o.photographer_id = ? ORDER BY o.id DESC""",
            (user["photographer_id"],),
        ).fetchall()
        return {"enabled": True,
                "plans": [x for x in cfg["plans"] if x["price_egp"] > 0],
                "orders": [_featured_order_dict(r) for r in orders],
                "is_featured": bool(until), "featured_until": until}


@app.post("/api/me/featured/orders")
def create_featured_order(req: FeaturedOrderReq,
                          user: dict[str, Any] = Depends(require_photographer)):
    with get_db() as conn:
        cfg = featured_config(conn)
        if not cfg["enabled"]:
            raise HTTPException(status_code=403,
                                detail="خدمة المصور المميز غير مفعّلة حاليًا")
        plan = next((x for x in cfg["plans"]
                     if x["days"] == req.days and x["price_egp"] > 0), None)
        if not plan:
            raise HTTPException(status_code=400, detail="اختر خطة متاحة")
        prow = conn.execute(
            "SELECT id, is_showcase, archived_at FROM photographers WHERE id = ?",
            (user["photographer_id"],),
        ).fetchone()
        if not prow or prow["archived_at"] or prow["is_showcase"]:
            raise HTTPException(status_code=400, detail="البروفايل غير مؤهل للتمييز")
        pending = conn.execute(
            "SELECT id FROM featured_orders WHERE photographer_id = ? AND status = 'pending'",
            (user["photographer_id"],),
        ).fetchone()
        if pending:
            raise HTTPException(status_code=409,
                                detail="عندك طلب تمييز قيد المراجعة بالفعل")
        now = datetime.now(timezone.utc).isoformat()
        cur = conn.execute(
            """INSERT INTO featured_orders
               (photographer_id, user_id, days, price_egp, payment_note, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user["photographer_id"], user["id"], plan["days"],
             plan["price_egp"], req.payment_note.strip()[:300], now),
        )
        order = conn.execute(
            """SELECT o.*, p.name AS photographer_name FROM featured_orders o
               JOIN photographers p ON p.id = o.photographer_id WHERE o.id = ?""",
            (cur.lastrowid,),
        ).fetchone()
        return {"order": _featured_order_dict(order)}


@app.get("/api/admin/featured")
def admin_featured(user: dict[str, Any] = Depends(require_permission("featured"))):
    with get_db() as conn:
        cfg = featured_config(conn)
        orders = conn.execute(
            """SELECT o.*, p.name AS photographer_name FROM featured_orders o
               JOIN photographers p ON p.id = o.photographer_id
               ORDER BY (o.status = 'pending') DESC, o.id DESC"""
        ).fetchall()
        active = []
        if cfg["enabled"]:
            for r in conn.execute(
                "SELECT * FROM photographers WHERE archived_at IS NULL"
            ).fetchall():
                until = featured_active_until(r, True)
                if until:
                    active.append({"id": r["id"], "name": r["name"],
                                   "featured_until": until})
        return {"config": cfg,
                "orders": [_featured_order_dict(r) for r in orders],
                "active": active}


@app.put("/api/admin/featured/config")
def admin_featured_config(req: FeaturedConfigReq,
                          user: dict[str, Any] = Depends(require_permission("featured"))):
    plans = []
    seen = set()
    for item in req.plans:
        try:
            days = int(item.get("days", 0)); price = int(item.get("price_egp", 0))
        except Exception:
            raise HTTPException(status_code=400, detail="بيانات خطة غير صحيحة")
        if not (1 <= days <= 365) or price < 0 or days in seen:
            raise HTTPException(status_code=400, detail="بيانات خطة غير صحيحة")
        seen.add(days); plans.append({"days": days, "price_egp": price})
    if not plans:
        plans = [dict(x) for x in FEATURED_DEFAULT_PLANS]
    with get_db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES ('featured_enabled', ?)",
            ("1" if req.enabled else "0",))
        conn.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES ('featured_plans_json', ?)",
            (json_lib.dumps(plans),))
        return {"config": featured_config(conn)}


def _grant_featured(conn, photographer_id: str, days: int):
    row = conn.execute(
        "SELECT featured_until, archived_at, is_showcase FROM photographers WHERE id = ?",
        (photographer_id,),
    ).fetchone()
    if not row or row["archived_at"] or row["is_showcase"]:
        raise HTTPException(status_code=400, detail="البروفايل غير مؤهل للتمييز")
    now = datetime.now(timezone.utc)
    start = now
    if row["featured_until"]:
        try:
            current = datetime.fromisoformat(str(row["featured_until"]).replace("Z", "+00:00"))
            if current.tzinfo is None:
                current = current.replace(tzinfo=timezone.utc)
            if current > now:
                start = current  # renewal stacks on remaining time
        except Exception:
            pass
    ends = start + timedelta(days=days)
    conn.execute("UPDATE photographers SET featured_until = ? WHERE id = ?",
                 (ends.isoformat(), photographer_id))
    return now, ends


@app.post("/api/admin/featured/orders/{order_id}/approve")
def admin_approve_featured(order_id: int,
                           user: dict[str, Any] = Depends(require_permission("featured"))):
    """Approve only after the owner confirms payment was received."""
    with get_db() as conn:
        if not featured_config(conn)["enabled"]:
            raise HTTPException(status_code=403,
                                detail="خدمة المصور المميز غير مفعّلة حاليًا")
        order = conn.execute(
            "SELECT * FROM featured_orders WHERE id = ?", (order_id,)).fetchone()
        if not order:
            raise HTTPException(status_code=404, detail="الطلب غير موجود")
        if order["status"] != "pending":
            raise HTTPException(status_code=409, detail="الطلب تم البت فيه بالفعل")
        starts, ends = _grant_featured(conn, order["photographer_id"], order["days"])
        conn.execute(
            """UPDATE featured_orders SET status = 'approved', decided_at = ?,
               decided_by = ?, starts_at = ?, ends_at = ? WHERE id = ?""",
            (starts.isoformat(), user["id"], starts.isoformat(),
             ends.isoformat(), order_id))
        return {"ok": True, "featured_until": ends.isoformat()}


@app.post("/api/admin/featured/orders/{order_id}/reject")
def admin_reject_featured(order_id: int,
                          user: dict[str, Any] = Depends(require_permission("featured"))):
    with get_db() as conn:
        cur = conn.execute(
            """UPDATE featured_orders SET status = 'rejected', decided_at = ?,
               decided_by = ? WHERE id = ? AND status = 'pending'""",
            (datetime.now(timezone.utc).isoformat(), user["id"], order_id))
        if cur.rowcount == 0:
            raise HTTPException(status_code=409, detail="الطلب غير موجود أو تم البت فيه")
        return {"ok": True}


@app.post("/api/admin/featured/grant")
def admin_grant_featured(req: FeaturedGrantReq,
                         user: dict[str, Any] = Depends(require_permission("featured"))):
    with get_db() as conn:
        if not featured_config(conn)["enabled"]:
            raise HTTPException(status_code=403,
                                detail="خدمة المصور المميز غير مفعّلة حاليًا")
        _, ends = _grant_featured(conn, req.photographer_id, req.days)
        return {"ok": True, "featured_until": ends.isoformat()}


@app.post("/api/admin/featured/revoke/{photographer_id}")
def admin_revoke_featured(photographer_id: str,
                          user: dict[str, Any] = Depends(require_permission("featured"))):
    with get_db() as conn:
        conn.execute("UPDATE photographers SET featured_until = NULL WHERE id = ?",
                     (photographer_id,))
        return {"ok": True}


def new_accounts_count(conn, user_id: int) -> int:
    """Accounts registered since this admin last opened the accounts
    list (the red badge number on the accounts square). First look
    seeds the marker to the current max id so old accounts never
    count as new; opening the list (admin_list_accounts) advances it.
    """
    row = conn.execute(
        "SELECT accounts_seen_id FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    seen = row["accounts_seen_id"] if row else None
    if seen is None:
        seen = conn.execute("SELECT COALESCE(MAX(id), 0) FROM users").fetchone()[0]
        conn.execute("UPDATE users SET accounts_seen_id = ? WHERE id = ?", (seen, user_id))
        return 0
    return conn.execute(
        "SELECT COUNT(*) FROM users WHERE id > ? AND id != ?", (seen, user_id)
    ).fetchone()[0]


@app.get("/api/admin/overview")
def admin_overview(user: dict[str, Any] = Depends(require_permission("overview"))):
    with get_db() as conn:
        stats = {
            "new_accounts": new_accounts_count(conn, user["id"]),
            "users_count": conn.execute("SELECT COUNT(*) FROM users").fetchone()[0],
            "photographers_count": conn.execute("SELECT COUNT(*) FROM photographers WHERE archived_at IS NULL").fetchone()[0],
            "bookings_count": conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0],
            "pending_bookings": conn.execute("SELECT COUNT(*) FROM bookings WHERE status = 'pending'").fetchone()[0],
            "reviews_count": conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0],
            "support_unread": conn.execute(
                "SELECT COALESCE(SUM(unread_admin),0) FROM support_conversations"
            ).fetchone()[0],
            "support_conversations": conn.execute(
                "SELECT COUNT(*) FROM support_conversations"
            ).fetchone()[0],
            "featured_pending": conn.execute(
                "SELECT COUNT(*) FROM featured_orders WHERE status = 'pending'"
            ).fetchone()[0],
            "featured_enabled": featured_config(conn)["enabled"],
        }
        photographers = [
            serialize_photographer(conn, r, include_details=False, include_email=True)
            for r in conn.execute("SELECT * FROM photographers WHERE archived_at IS NULL ORDER BY created_at DESC").fetchall()
        ]
        bookings = [
            dict(r)
            for r in conn.execute(
                """
                SELECT b.*, COALESCE(p.name, NULLIF(b.photographer_name_snapshot, ''), 'مصور محذوف') AS photographer_name, COALESCE(p.phone_raw, '') AS phone_raw, CASE WHEN b.client_deleted = 1 THEN 2 WHEN cu.archived_at IS NOT NULL THEN 1 ELSE 0 END AS client_account_deleted, CASE WHEN b.photographer_deleted = 1 THEN 2 WHEN p.archived_at IS NOT NULL THEN 1 ELSE 0 END AS photographer_account_deleted
                FROM bookings b LEFT JOIN photographers p ON p.id = b.photographer_id LEFT JOIN users cu ON cu.id = b.client_user_id
                ORDER BY b.id DESC
                """
            ).fetchall()
        ]
        reviews = [
            dict(r)
            for r in conn.execute(
                """
                SELECT r.id, r.photographer_id, p.name AS photographer_name, r.author, r.rating, r.comment, r.created_at
                FROM reviews r JOIN photographers p ON p.id = r.photographer_id
                ORDER BY r.id DESC
                """
            ).fetchall()
        ]
        return {"stats": stats, "visitors": visitor_stats(conn), "photographers": photographers, "bookings": bookings, "reviews": reviews}


@app.get("/api/admin/visitors")
def admin_visitors(user: dict[str, Any] = Depends(require_permission("overview"))):
    """Visitor counts for the admin dashboard (admin team only).

    now = real-time (heartbeat within the last few seconds, leaving
    pings drop out at once); today/week/month/year are
    unique visitors and visits for today and the last 7/30/365 days
    (Africa/Cairo days).
    """
    with get_db() as conn:
        return {"visitors": visitor_stats(conn)}


@app.get("/api/admin/accounts")
def admin_list_accounts(q: str = "", section: str = "all", user: dict[str, Any] = Depends(require_permission("accounts"))):
    """All registered accounts for the admin dashboard.

    Owner/admin see contact details (email + mobile); moderator/editor
    see the same list with email and mobile withheld server-side.
    Passwords/hashes are never returned.
    """
    full = user.get("admin_role") in ("owner", "admin")
    query = (q or "").strip().lower()
    # Accounts drawer sections: all / photographers / visitors
    # (visitors = client accounts; management accounts show under all).
    section = (section or "all").strip().lower()
    if section not in ("all", "photographers", "visitors"):
        raise HTTPException(status_code=400, detail="قسم حسابات غير معروف")
    section_role = {"photographers": "photographer", "visitors": "client"}.get(section)
    with get_db() as conn:
        # Opening the accounts list clears this admin's red badge:
        # everything registered up to now counts as seen.
        conn.execute(
            "UPDATE users SET accounts_seen_id = "
            "(SELECT COALESCE(MAX(id), 0) FROM users) WHERE id = ?",
            (user["id"],),
        )
        rows = conn.execute(
            "SELECT id, name, email, role, admin_role, phone, created_at, archived_at, national_id_masked, last_seen_at, email_verified_at, "
            "(SELECT COUNT(*) FROM users ru WHERE ru.referred_by = users.id AND ru.archived_at IS NULL) AS referral_count "
            "FROM users ORDER BY (archived_at IS NOT NULL), created_at DESC, id DESC"
        ).fetchall()
    counts = {
        "all": len(rows),
        "photographers": sum(1 for r in rows if r["role"] == "photographer"),
        "visitors": sum(1 for r in rows if r["role"] == "client"),
    }
    accounts = []
    for r in rows:
        if section_role and r["role"] != section_role:
            continue
        if query:
            haystacks = [r["name"].lower()] + ([r["email"].lower()] if full else [])
            if not any(query in h for h in haystacks):
                continue
        accounts.append({
            "id": r["id"],
            "name": r["name"],
            "email": r["email"] if full else None,
            "account_role": r["role"],
            "admin_role": effective_admin_role(r["email"], r["admin_role"], r["role"]),
            "phone": (r["phone"] or "") if full else None,
            "national_id_masked": (r["national_id_masked"] or "") if full else None,
            "created_at": r["created_at"],
            "archived": bool(r["archived_at"]),
            "archived_at": r["archived_at"],
            "email_verified": bool(r["email_verified_at"]),
            "email_verified_at": r["email_verified_at"],
            **presence_fields(r["last_seen_at"], bool(r["archived_at"])),
            **cooperative_info_from_count(
                int(r["referral_count"] or 0), r["role"]),
        })
    return {"accounts": accounts, "total": len(accounts), "contact_details": full,
            "section": section, "counts": counts}


def _archive_account(conn, target_id: int, actor: dict[str, Any]):
    row = conn.execute(
        "SELECT id, name, email, role, admin_role, archived_at FROM users WHERE id = ?", (target_id,)
    ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="الحساب غير موجود")
    if effective_admin_role(row["email"], row["admin_role"], row["role"]) == "owner" or row["email"].strip().lower() == OWNER_EMAIL:
        raise HTTPException(status_code=403, detail="حساب المالك لا يمكن حذفه أو أرشفته")
    if row["id"] == actor["id"]:
        raise HTTPException(status_code=403, detail="لا يمكنك حذف أو أرشفة حسابك الحالي")
    if row["archived_at"]:
        raise HTTPException(status_code=409, detail="الحساب مؤرشف بالفعل")
    now = datetime.now(timezone.utc).isoformat()
    conn.execute("UPDATE users SET archived_at = ? WHERE id = ?", (now, target_id))
    # Archive the linked photographer profile with the account (only if
    # it was still active, so restore can tell the two apart).
    conn.execute(
        "UPDATE photographers SET archived_at = ?, archived_with_account = 1 WHERE user_id = ? AND archived_at IS NULL",
        (now, target_id),
    )
    conn.execute("DELETE FROM sessions WHERE user_id = ?", (target_id,))
    return row


@app.delete("/api/admin/accounts/{user_id}")
def admin_delete_account(user_id: int, user: dict[str, Any] = Depends(require_permission("delete_account"))):
    """Soft-delete an account (owner/admin only).

    The account and its photographer profile move to the archive:
    hidden from the public site/search/booking, login blocked, sessions
    revoked. Nothing is erased; restore or permanent deletion happens
    from the archive. The owner account and the actor's own account
    can never be archived.
    """
    with get_db() as conn:
        _archive_account(conn, user_id, user)
        return {"ok": True, "archived": True, "id": user_id}


@app.get("/api/admin/archive")
def admin_list_archive(user: dict[str, Any] = Depends(require_permission("archive"))):
    """Archived accounts and photographer profiles (owner/admin/mod)."""
    full = user.get("admin_role") in ("owner", "admin")
    with get_db() as conn:
        account_rows = conn.execute(
            "SELECT id, name, email, role, admin_role, phone, created_at, archived_at FROM users WHERE archived_at IS NOT NULL ORDER BY archived_at DESC, id DESC"
        ).fetchall()
        profile_rows = conn.execute(
            """
            SELECT p.id, p.name, p.specialty_label, p.city, p.area, p.verified,
                   p.is_showcase, p.user_id, p.archived_at, p.archived_with_account,
                   u.name AS account_name, u.email AS account_email, u.archived_at AS account_archived_at
            FROM photographers p LEFT JOIN users u ON u.id = p.user_id
            WHERE p.archived_at IS NOT NULL ORDER BY p.archived_at DESC, p.id
            """
        ).fetchall()
    return {
        "accounts": [
            {
                "id": r["id"], "name": r["name"],
                "email": r["email"] if full else None,
                "account_role": r["role"],
                "admin_role": effective_admin_role(r["email"], r["admin_role"], r["role"]),
                "phone": (r["phone"] or "") if full else None,
            "national_id_masked": (r["national_id_masked"] or "") if full else None,
                "created_at": r["created_at"], "archived_at": r["archived_at"],
            }
            for r in account_rows
        ],
        "photographers": [
            {
                "id": r["id"], "name": r["name"],
                "specialty_label": r["specialty_label"], "city": r["city"],
                "area": r["area"] or "", "verified": bool(r["verified"]),
                "is_showcase": bool(r["is_showcase"]), "user_id": r["user_id"],
                "archived_at": r["archived_at"],
                "archived_with_account": bool(r["archived_with_account"]),
                "account_name": r["account_name"],
                "account_email": r["account_email"] if full else None,
                "account_archived": bool(r["account_archived_at"]),
            }
            for r in profile_rows
        ],
        "contact_details": full,
    }


@app.post("/api/admin/archive/accounts/{user_id}/restore")
def admin_restore_account(user_id: int, user: dict[str, Any] = Depends(require_permission("delete_account"))):
    """Restore an archived account and the profile archived with it."""
    with get_db() as conn:
        row = conn.execute("SELECT id, archived_at FROM users WHERE id = ?", (user_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="الحساب غير موجود")
        if not row["archived_at"]:
            raise HTTPException(status_code=409, detail="الحساب غير مؤرشف")
        conn.execute("UPDATE users SET archived_at = NULL WHERE id = ?", (user_id,))
        conn.execute(
            "UPDATE photographers SET archived_at = NULL, archived_with_account = 0 WHERE user_id = ? AND archived_with_account = 1",
            (user_id,),
        )
        return {"ok": True, "restored": True, "id": user_id}


@app.post("/api/admin/archive/photographers/{photographer_id}/restore")
def admin_restore_photographer(photographer_id: str, user: dict[str, Any] = Depends(require_permission("delete_account"))):
    """Restore an archived profile; its archived account comes back too."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, user_id, archived_at FROM photographers WHERE id = ?", (photographer_id,)
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="المصور غير موجود")
        if not row["archived_at"]:
            raise HTTPException(status_code=409, detail="البروفايل غير مؤرشف")
        conn.execute(
            "UPDATE photographers SET archived_at = NULL, archived_with_account = 0 WHERE id = ?",
            (photographer_id,),
        )
        if row["user_id"]:
            conn.execute("UPDATE users SET archived_at = NULL WHERE id = ?", (row["user_id"],))
        return {"ok": True, "restored": True, "id": photographer_id}


def _permanently_delete_profile(conn, photographer_id: str) -> int:
    """Erase a profile; historical bookings stay with names kept."""
    preserved = conn.execute(
        "SELECT COUNT(*) FROM bookings WHERE photographer_id = ?", (photographer_id,)
    ).fetchone()[0]
    conn.execute(
        "UPDATE bookings SET photographer_name_snapshot = COALESCE("
        "(SELECT name FROM photographers WHERE id = ?), photographer_name_snapshot), "
        "photographer_id = NULL, package_id = NULL, photographer_deleted = 1 WHERE photographer_id = ?",
        (photographer_id, photographer_id),
    )
    # Direct chats and saved-alert notifications reference the profile
    # without ON DELETE CASCADE, so they must go first or the profile
    # delete fails with a foreign-key error.
    conn.execute(
        "DELETE FROM chat_messages WHERE conversation_id IN "
        "(SELECT id FROM chat_conversations WHERE photographer_id = ?)",
        (photographer_id,),
    )
    conn.execute(
        "DELETE FROM chat_conversations WHERE photographer_id = ?", (photographer_id,)
    )
    conn.execute(
        "DELETE FROM alert_notifications WHERE photographer_id = ?", (photographer_id,)
    )
    conn.execute("DELETE FROM photographers WHERE id = ?", (photographer_id,))
    return preserved


def _delete_account_linked_rows(conn, user_id: int) -> None:
    """Erase rows that reference the account without ON DELETE CASCADE.

    Every registrant gets a welcome support conversation, and accounts
    can also hold direct chats and saved alerts; leaving any of those
    behind made permanent deletion fail with a foreign-key error
    (shown to the admin as an unexpected error). Historical bookings
    and reviews are anonymized by the caller, not deleted here.
    """
    conn.execute(
        "DELETE FROM support_messages WHERE conversation_id IN "
        "(SELECT id FROM support_conversations WHERE user_id = ?)",
        (user_id,),
    )
    conn.execute("DELETE FROM support_conversations WHERE user_id = ?", (user_id,))
    # Messages this account sent in other people's support threads
    # (e.g. admin replies) stay, just without the sender link.
    conn.execute(
        "UPDATE support_messages SET sender_user_id = NULL WHERE sender_user_id = ?",
        (user_id,),
    )
    conn.execute(
        "DELETE FROM chat_messages WHERE conversation_id IN "
        "(SELECT id FROM chat_conversations "
        "WHERE client_user_id = ? OR photographer_user_id = ?) "
        "OR sender_user_id = ?",
        (user_id, user_id, user_id),
    )
    conn.execute(
        "DELETE FROM chat_conversations "
        "WHERE client_user_id = ? OR photographer_user_id = ?",
        (user_id, user_id),
    )
    conn.execute("DELETE FROM alert_notifications WHERE user_id = ?", (user_id,))
    conn.execute("DELETE FROM saved_alerts WHERE user_id = ?", (user_id,))
    # People this account invited keep their accounts; only the
    # referral link to the erased account is dropped.
    conn.execute("UPDATE users SET referred_by = NULL WHERE referred_by = ?", (user_id,))


@app.delete("/api/admin/archive/accounts/{user_id}")
def admin_permanently_delete_account(user_id: int, user: dict[str, Any] = Depends(require_permission("delete_account"))):
    """Permanent deletion, from the archive only (owner/admin).

    Erases the account, its photographer profile, packages, portfolio
    and sessions. Historical bookings are preserved with the names as booked.
    """
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, email, role, admin_role, archived_at FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="الحساب غير موجود")
        if effective_admin_role(row["email"], row["admin_role"], row["role"]) == "owner" or row["email"].strip().lower() == OWNER_EMAIL:
            raise HTTPException(status_code=403, detail="حساب المالك لا يمكن حذفه")
        if row["id"] == user["id"]:
            raise HTTPException(status_code=403, detail="لا يمكنك حذف حسابك الحالي")
        if not row["archived_at"]:
            raise HTTPException(status_code=409, detail="الحذف النهائي من الأرشيف فقط: أرشف الحساب أولًا")
        preserved = conn.execute(
            "SELECT COUNT(*) FROM bookings WHERE client_user_id = ?", (user_id,)
        ).fetchone()[0]
        # Historical bookings stay exactly as booked, with the
        # client's name and phone (owner decision); only the account
        # link is dropped.
        conn.execute(
            "UPDATE bookings SET client_user_id = NULL, client_deleted = 1 WHERE client_user_id = ?",
            (user_id,),
        )
        conn.execute(
            "UPDATE reviews SET user_id = NULL, author = 'مستخدم محذوف' WHERE user_id = ?", (user_id,)
        )
        profile = conn.execute(
            "SELECT id FROM photographers WHERE user_id = ?", (user_id,)
        ).fetchone()
        if profile:
            preserved += _permanently_delete_profile(conn, profile["id"])
        _delete_account_linked_rows(conn, user_id)
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
        conn.execute("DELETE FROM admin_invites WHERE email = ?", (row["email"],))
        conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
        return {"ok": True, "deleted": True, "id": user_id, "preserved_bookings": preserved}


@app.delete("/api/admin/archive/photographers/{photographer_id}")
def admin_permanently_delete_photographer(photographer_id: str, user: dict[str, Any] = Depends(require_permission("delete_account"))):
    """Permanent profile deletion, from the archive only (owner/admin).

    The linked account (if any) stays; historical bookings are
    preserved anonymized.
    """
    with get_db() as conn:
        row = conn.execute(
            "SELECT id, archived_at FROM photographers WHERE id = ?", (photographer_id,)
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="المصور غير موجود")
        if not row["archived_at"]:
            raise HTTPException(status_code=409, detail="الحذف النهائي من الأرشيف فقط: أرشف البروفايل أولًا")
        preserved = _permanently_delete_profile(conn, photographer_id)
        return {"ok": True, "deleted": True, "id": photographer_id, "preserved_bookings": preserved}


@app.put("/api/admin/photographers/{photographer_id}/verify")
def admin_toggle_verify(photographer_id: str, user: dict[str, Any] = Depends(require_permission("verify"))):
    with get_db() as conn:
        row = conn.execute("SELECT verified FROM photographers WHERE id = ?", (photographer_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="المصور غير موجود")
        new_val = 0 if row["verified"] else 1
        conn.execute("UPDATE photographers SET verified = ? WHERE id = ?", (new_val, photographer_id))
        return {"ok": True, "verified": bool(new_val)}


@app.put("/api/admin/photographers/{photographer_id}/storage-limit")
def admin_set_storage_limit(photographer_id: str, req: AdminStorageLimitReq,
                            user: dict[str, Any] = Depends(require_permission("settings"))):
    """Owner/admin only: raise one photographer's TOTAL storage.

    Every photographer starts at 50 MB total for photos and videos
    together. From the photographer's profile page the admin writes
    any larger total in MB for that photographer alone; nobody else
    can see or change it.
    """
    limit_mb = normalize_storage_limit_mb(req.storage_limit_mb)
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM photographers WHERE id = ? AND archived_at IS NULL",
            (photographer_id,),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="المصور غير موجود")
        if "is_showcase" in row.keys() and row["is_showcase"]:
            raise HTTPException(status_code=400, detail="بروفايل العرض المبدئي مالوش حساب يرفع ملفات")
        conn.execute(
            "UPDATE photographers SET storage_limit_mb = ? WHERE id = ?",
            (limit_mb, photographer_id),
        )
        row = conn.execute(
            "SELECT * FROM photographers WHERE id = ?", (photographer_id,)
        ).fetchone()
        state = photographer_storage_state(conn, photographer_id, row)
        return {
            "ok": True,
            "id": photographer_id,
            "storage_limit_mb": limit_mb,
            "storage_used_mb": state["storage_used_mb"],
            "storage_remaining_mb": state["storage_remaining_mb"],
            "photographer": serialize_photographer(
                conn, row, include_details=True, include_storage_limit=True),
        }


@app.post("/api/admin/photographers/{photographer_id}/storage/add")
def admin_add_storage(photographer_id: str, req: AdminStorageAddReq,
                      user: dict[str, Any] = Depends(require_permission("settings"))):
    """Owner/admin only: add a storage package to one photographer.

    The button on the photographer's profile offers fixed packages:
    50 MB, then in 250 MB steps from 250 MB up to 10 GB (10000 MB);
    the chosen amount is added to the photographer's current total storage.
    """
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM photographers WHERE id = ? AND archived_at IS NULL",
            (photographer_id,),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="المصور غير موجود")
        if "is_showcase" in row.keys() and row["is_showcase"]:
            raise HTTPException(status_code=400, detail="بروفايل العرض المبدئي مالوش حساب يرفع ملفات")
        conn.execute(
            "UPDATE photographers SET storage_limit_mb = "
            "COALESCE(storage_limit_mb, ?) + ? WHERE id = ?",
            (DEFAULT_STORAGE_LIMIT_MB, req.add_mb, photographer_id),
        )
        row = conn.execute(
            "SELECT * FROM photographers WHERE id = ?", (photographer_id,)
        ).fetchone()
        state = photographer_storage_state(conn, photographer_id, row)
        return {
            "ok": True,
            "id": photographer_id,
            "added_mb": req.add_mb,
            "storage_limit_mb": state["storage_limit_mb"],
            "storage_used_mb": state["storage_used_mb"],
            "storage_remaining_mb": state["storage_remaining_mb"],
            "photographer": serialize_photographer(
                conn, row, include_details=True, include_storage_limit=True),
        }


@app.delete("/api/admin/photographers/{photographer_id}")
def admin_delete_photographer(photographer_id: str, user: dict[str, Any] = Depends(require_permission("delete"))):
    """Soft-delete: archive the profile instead of erasing it.

    Archived profiles vanish from the public site, search, booking and
    reviews, and wait in the admin archive for restore or permanent
    deletion. Bookings/packages/portfolio are kept untouched.
    """
    now = datetime.now(timezone.utc).isoformat()
    with get_db() as conn:
        cur = conn.execute(
            "UPDATE photographers SET archived_at = ?, archived_with_account = 0 WHERE id = ? AND archived_at IS NULL",
            (now, photographer_id),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="المصور غير موجود أو مؤرشف بالفعل")
        return {"ok": True, "archived": True}


@app.delete("/api/admin/reviews/{review_id}")
def admin_delete_review(review_id: int, user: dict[str, Any] = Depends(require_permission("delete"))):
    with get_db() as conn:
        conn.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
        return {"ok": True}


@app.put("/api/admin/bookings/{booking_id}/status")
def admin_update_booking(booking_id: int, req: BookingStatusReq, user: dict[str, Any] = Depends(require_permission("bookings"))):
    if req.status not in ("pending", "confirmed", "completed", "cancelled"):
        raise HTTPException(status_code=400, detail="حالة غير صالحة")
    with get_db() as conn:
        conn.execute("UPDATE bookings SET status = ? WHERE id = ?", (req.status, booking_id))
        return {"ok": True, "status": req.status}



# ---- Admin team management (owner/admin only) ----
def _team_listing(conn):
    members = []
    for r in conn.execute(
        "SELECT id, name, email, role, admin_role FROM users WHERE archived_at IS NULL AND (admin_role IS NOT NULL OR role = 'admin' OR lower(email) = ?) ORDER BY id",
        (OWNER_EMAIL,),
    ).fetchall():
        role = effective_admin_role(r["email"], r["admin_role"], r["role"])
        if role:
            members.append({"name": r["name"], "email": r["email"], "account_role": r["role"],
                            "admin_role": role, "is_owner": role == "owner", "pending": False})
    invites = [
        {"name": "", "email": r["email"], "account_role": "", "admin_role": r["admin_role"],
         "is_owner": False, "pending": True, "invited_by": r["invited_by"]}
        for r in conn.execute("SELECT email, admin_role, invited_by FROM admin_invites ORDER BY email").fetchall()
    ]
    return {"members": members, "invites": invites, "owner_email": OWNER_EMAIL}


def _validate_member_target(email, admin_role):
    email = (email or "").strip().lower()
    if "@" not in email:
        raise HTTPException(status_code=400, detail="البريد الإلكتروني غير صحيح")
    if admin_role not in ("admin", "moderator", "editor"):
        raise HTTPException(status_code=400, detail="اختر الدور: أدمن أو مشرف أو محرر")
    if email == OWNER_EMAIL:
        raise HTTPException(status_code=403, detail="حساب المالك ثابت ولا يمكن تعديله أو حذفه")
    return email


@app.get("/api/admin/members")
def admin_list_members(user: dict[str, Any] = Depends(require_permission("team"))):
    with get_db() as conn:
        return _team_listing(conn)


@app.post("/api/admin/members")
def admin_add_member(req: AdminMemberReq, user: dict[str, Any] = Depends(require_permission("team"))):
    email = _validate_member_target(req.email, req.admin_role)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    with get_db() as conn:
        row = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if row:
            conn.execute("UPDATE users SET admin_role = ? WHERE id = ?", (req.admin_role, row["id"]))
            conn.execute("DELETE FROM admin_invites WHERE email = ?", (email,))
            pending = False
        else:
            conn.execute(
                "INSERT OR REPLACE INTO admin_invites (email, admin_role, invited_by, created_at) VALUES (?, ?, ?, ?)",
                (email, req.admin_role, user["email"], now),
            )
            pending = True
        listing = _team_listing(conn)
    return {"ok": True, "pending": pending, **listing}


@app.put("/api/admin/members/{email}")
def admin_change_member_role(email: str, req: AdminMemberReq, user: dict[str, Any] = Depends(require_permission("team"))):
    email = _validate_member_target(email, req.admin_role)
    with get_db() as conn:
        row = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if row:
            conn.execute("UPDATE users SET admin_role = ? WHERE id = ?", (req.admin_role, row["id"]))
        elif conn.execute("SELECT email FROM admin_invites WHERE email = ?", (email,)).fetchone():
            conn.execute("UPDATE admin_invites SET admin_role = ? WHERE email = ?", (req.admin_role, email))
        else:
            raise HTTPException(status_code=404, detail="عضو الإدارة غير موجود")
        listing = _team_listing(conn)
    return {"ok": True, **listing}


@app.delete("/api/admin/members/{email}")
def admin_remove_member(email: str, user: dict[str, Any] = Depends(require_permission("team"))):
    email = (email or "").strip().lower()
    if email == OWNER_EMAIL:
        raise HTTPException(status_code=403, detail="حساب المالك ثابت ولا يمكن تعديله أو حذفه")
    with get_db() as conn:
        cur = conn.execute("UPDATE users SET admin_role = NULL WHERE email = ? AND admin_role IS NOT NULL", (email,))
        cur2 = conn.execute("DELETE FROM admin_invites WHERE email = ?", (email,))
        if cur.rowcount == 0 and cur2.rowcount == 0:
            raise HTTPException(status_code=404, detail="عضو الإدارة غير موجود")
        listing = _team_listing(conn)
    return {"ok": True, **listing}


@app.put("/api/admin/photographers/{photographer_id}")
def admin_edit_photographer(photographer_id: str, req: AdminPhotographerEditReq,
                            user: dict[str, Any] = Depends(require_permission("edit"))):
    """Staff content edit (editor and above): profile text only."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (photographer_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="المصور غير موجود")
        updates = {}
        if req.name and req.name.strip():
            updates["name"] = req.name.strip()[:100]
        if req.specialties is not None or req.specialty:
            _specs = normalize_specialties(req.specialties, req.specialty, default=None)
            if not _specs:
                raise HTTPException(status_code=400, detail="اختر تخصصًا واحدًا على الأقل")
            updates["specialty"] = _specs[0]
            updates["specialty_label"] = "، ".join(specialty_labels(_specs))
            updates["specialties_json"] = __import__('json').dumps(_specs)
        for field in ("city", "area", "bio", "gear", "response_time"):
            value = getattr(req, field)
            if value is not None:
                updates[field] = value.strip()[:1000]
        if updates:
            assignments = ", ".join(f"{k} = ?" for k in updates)
            conn.execute(f"UPDATE photographers SET {assignments} WHERE id = ?",
                         (*updates.values(), photographer_id))
        row = conn.execute("SELECT * FROM photographers WHERE id = ?", (photographer_id,)).fetchone()
        return {"ok": True, "photographer": serialize_photographer(conn, row, include_details=True)}



# ---- SEO: crawlable pages, robots.txt, sitemap.xml ----
# Public base URL for canonical/sitemap links; override with KADR_SITE_URL
# when a custom domain is added later.
SITE_URL = os.environ.get("KADR_SITE_URL", "https://kadrplatform.pythonanywhere.com").rstrip("/")

SEO_EN_TITLE = "Kadr | Photographers Platform — Find & Book a Photographer, No Fees"
SEO_EN_DESC = ("Kadr is a free platform connecting photographers and clients across Egypt "
               "and the Arab world: find a wedding, portrait or product photographer in your "
               "city, see their work, packages and reviews, and book with no fees.")


def _real_photographers(conn):
    """Real (non-showcase) photographers only — showcase profiles are
    temporary demos and must never be indexed as real people."""
    return conn.execute(
        f"SELECT * FROM photographers WHERE COALESCE(is_showcase, 0) = 0 AND archived_at IS NULL AND COALESCE(is_published, 1) = 1 AND {STAFF_LINKED_PROFILE_SQL} ORDER BY created_at, id"
    ).fetchall()


def _photographer_url(pid: str) -> str:
    return f"{SITE_URL}/photographer/{pid}"


@app.get("/api/photographers/{photographer_id}/qr.svg")
def photographer_qr_code(photographer_id: str):
    """QR code (باركود) for a photographer profile.

    Generated automatically from the profile deep link, so it exists
    the moment the account/profile is created — and for every existing
    photographer too, with nothing stored. Scanning it opens the
    photographer's profile on Kadr directly.
    """
    with get_db() as conn:
        row = conn.execute(
            f"SELECT id FROM photographers WHERE id = ? AND archived_at IS NULL "
            f"AND COALESCE(is_published, 1) = 1 AND {STAFF_LINKED_PROFILE_SQL}",
            (photographer_id,),
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="المصور غير موجود")
    import io
    import segno
    profile_url = f"{SITE_URL}/?photographer={photographer_id}"
    buf = io.BytesIO()
    segno.make_qr(profile_url, error="m").save(
        buf, kind="svg", scale=8, border=2, dark="#181816", light="#ffffff")
    return Response(buf.getvalue(), media_type="image/svg+xml",
                    headers={"Cache-Control": "public, max-age=86400"})


@app.get("/googlea9c2ce7afdb6e9ab.html")
def serve_google_site_verification():
    # Google Search Console ownership verification file (must stay at root,
    # served verbatim — not swallowed by the SPA fallback below).
    return PlainTextResponse(
        "google-site-verification: googlea9c2ce7afdb6e9ab.html",
        media_type="text/html",
    )


@app.get("/robots.txt")
def serve_robots():
    body = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /api/\n"
        "Disallow: /download/\n"
        f"\nSitemap: {SITE_URL}/sitemap.xml\n"
    )
    return PlainTextResponse(body, media_type="text/plain")


@app.get("/sitemap.xml")
def serve_sitemap():
    urls = [
        (f"{SITE_URL}/", None, "daily", "1.0"),
        (f"{SITE_URL}/?lang=en", None, "daily", "0.8"),
        (f"{SITE_URL}/privacy", None, "monthly", "0.3"),
        (f"{SITE_URL}/terms", None, "monthly", "0.3"),
    ]
    with get_db() as conn:
        for row in _real_photographers(conn):
            lastmod = (row["created_at"] or "")[:10] or None
            urls.append((_photographer_url(row["id"]), lastmod, "weekly", "0.9"))
    parts = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, freq, prio in urls:
        parts.append("  <url>")
        parts.append(f"    <loc>{html_lib.escape(loc)}</loc>")
        if lastmod:
            parts.append(f"    <lastmod>{html_lib.escape(lastmod)}</lastmod>")
        parts.append(f"    <changefreq>{freq}</changefreq>")
        parts.append(f"    <priority>{prio}</priority>")
        parts.append("  </url>")
    parts.append("</urlset>")
    return Response("\n".join(parts), media_type="application/xml")


def _seo_index_html(lang: str = "") -> str:
    """SPA shell with server-injected crawlable photographer links and an
    ItemList, so search engines see real content/links without running JS."""
    page = (BASE_DIR / "index.html").read_text(encoding="utf-8")
    with get_db() as conn:
        rows = _real_photographers(conn)
    links = "".join(
        f'<li><a href="/photographer/{html_lib.escape(r["id"])}">'
        f'{html_lib.escape(r["name"])} — {html_lib.escape(r["specialty_label"])}، '
        f'{html_lib.escape(r["city"])}</a></li>'
        for r in rows
    ) or "<li>المصورون بينضموا للمنصة كل يوم.</li>"
    page = page.replace("<!--SEO_PHOTOGRAPHERS-->", f"<ul>{links}</ul>")
    page = page.replace("<!--APP_VERSION-->", APP_VERSION)
    item_list = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "مصورون على منصة كادر",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1,
             "url": _photographer_url(r["id"]), "name": r["name"]}
            for i, r in enumerate(rows)
        ],
    }
    page = page.replace(
        "<!--SEO_ITEMLIST-->",
        '<script type="application/ld+json">'
        + json_lib.dumps(item_list, ensure_ascii=False) + "</script>",
    )
    if lang == "en":
        page = page.replace('<html lang="ar" dir="rtl">', '<html lang="en" dir="ltr">', 1)
        page = page.replace(
            "<title>كادر | منصة المصورين — ابحث عن مصور واحجز من غير رسوم</title>",
            f"<title>{SEO_EN_TITLE}</title>", 1)
        import re as _re
        page = _re.sub(r'<meta name="description" content="[^"]*" />',
                       f'<meta name="description" content="{SEO_EN_DESC}" />', page, count=1)
        page = page.replace(
            '<link rel="canonical" href="https://kadrplatform.pythonanywhere.com/" />',
            f'<link rel="canonical" href="{SITE_URL}/?lang=en" />', 1)
    return page


@app.get("/photographer/{photographer_id}")
def serve_photographer_page(photographer_id: str):
    """Server-rendered, crawlable profile page for a real photographer.
    Humans get a clear button into the SPA profile; crawlers get the full
    title/description/structured data without executing JavaScript."""
    with get_db() as conn:
        row = conn.execute(
            f"SELECT * FROM photographers WHERE id = ? AND COALESCE(is_showcase, 0) = 0 AND archived_at IS NULL AND COALESCE(is_published, 1) = 1 AND {STAFF_LINKED_PROFILE_SQL}",
            (photographer_id,),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="المصور غير موجود")
        data = serialize_photographer(conn, row, include_details=True)
    e = html_lib.escape
    name, spec = data["name"], data["specialty_label"]
    place = "، ".join(x for x in [data["city"], data["area"], data["country_name"]] if x)
    title = f"{name} — مصور {spec} في {data['city']} | كادر"
    desc = (data["bio"] or "").strip()[:160] or (
        f"{name} مصور {spec} في {place}. شوف شغله وباقاته وتقييماته على كادر "
        "وتواصل أو احجز معاه مباشرة من غير رسوم.")
    url = _photographer_url(data["id"])
    cover = data["cover"] or ""
    avatar = data.get("avatar_url") or ""
    avatar_src = avatar if avatar.startswith("http") else (
        f"{SITE_URL}{avatar if avatar.startswith('/') else '/' + avatar[2:] if avatar.startswith('./') else '/' + avatar}" if avatar else "")
    avatar_html = (f'<img src="{e(avatar_src)}" alt="{e(name)}" '
                   'style="width:64px;height:64px;border-radius:50%;object-fit:cover;'
                   'border:2px solid #b87c32;vertical-align:middle;margin-inline-end:12px" />') if avatar_src else ""
    image = cover if cover.startswith("http") else f"{SITE_URL}{cover if cover.startswith('/') else '/' + cover}"
    ld = {
        "@context": "https://schema.org",
        "@type": "ProfessionalService",
        "name": name,
        "description": desc,
        "url": url,
        "image": image,
        "telephone": data["phone_display"],
        "address": {"@type": "PostalAddress", "addressLocality": data["city"],
                    "addressCountry": data["country"]},
        "areaServed": place,
        "knowsAbout": spec,
    }
    if data["review_count"]:
        ld["aggregateRating"] = {"@type": "AggregateRating",
                                 "ratingValue": data["rating"],
                                 "reviewCount": data["review_count"]}
    if data["packages"]:
        ld["makesOffer"] = [
            {"@type": "Offer", "name": pkg["name"],
             "price": pkg["price_egp"], "priceCurrency": "EGP"}
            for pkg in data["packages"]
        ]
    pkgs_html = "".join(
        f"<li>{e(pkg['name'])} — {pkg['price_egp']} ج.م ({e(pkg['duration'])})</li>"
        for pkg in data["packages"]) or "<li>الباقات بتتفق عليها مع المصور مباشرة.</li>"
    rating_html = (f"<p>التقييم: {data['rating']} من 5 ({data['review_count']} تقييم)</p>"
                   if data["review_count"] else "")
    page = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}" />
<meta name="robots" content="index, follow" />
<link rel="canonical" href="{e(url)}" />
<meta property="og:type" content="profile" />
<meta property="og:site_name" content="كادر | Kadr" />
<meta property="og:title" content="{e(title)}" />
<meta property="og:description" content="{e(desc)}" />
<meta property="og:url" content="{e(url)}" />
<meta property="og:image" content="{e(image)}" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{e(title)}" />
<meta name="twitter:description" content="{e(desc)}" />
<meta name="twitter:image" content="{e(image)}" />
<script type="application/ld+json">{json_lib.dumps(ld, ensure_ascii=False)}</script>
<style>body{{font-family:Tahoma,Arial,sans-serif;background:#181816;color:#f5efe6;margin:0;padding:24px 16px;line-height:1.9}}
main{{max-width:760px;margin:0 auto}}img.cover{{width:100%;border-radius:16px}}
a.btn{{display:inline-block;background:#b87c32;color:#fff;padding:12px 22px;border-radius:12px;text-decoration:none;font-weight:bold}}
a{{color:#e0aa5e}}</style>
</head>
<body>
<main>
<p><a href="/">كادر — منصة المصورين</a></p>
<h1>{avatar_html}{e(name)}</h1>
<p>مصور {e(spec)} في {e(place)}</p>
<img class="cover" src="{e(image)}" alt="{e(name)} — مصور {e(spec)}" />
{rating_html}
<p>{e(data['bio'] or '')}</p>
<h2>الباقات</h2>
<ul>{pkgs_html}</ul>
<p><a class="btn" href="/?photographer={e(data['id'])}">شوف البروفايل واحجز على كادر — من غير رسوم</a>
<button type="button" class="btn" id="share-profile-btn" style="border:0;cursor:pointer;font:inherit">مشاركة البروفايل</button></p>
<script>
document.getElementById("share-profile-btn").addEventListener("click", async function () {{
  var url = {json_lib.dumps(url)};
  var data = {{ title: {json_lib.dumps(title, ensure_ascii=False)}, text: {json_lib.dumps(desc, ensure_ascii=False)}, url: url }};
  try {{
    if (navigator.share) {{ await navigator.share(data); return; }}
    throw new Error("no-web-share");
  }} catch (err) {{
    if (err && err.name === "AbortError") return;
    try {{ await navigator.clipboard.writeText(url); this.textContent = "تم نسخ رابط البروفايل"; }}
    catch (e2) {{ prompt("انسخ رابط البروفايل:", url); }}
  }}
}});
</script>
</main>
</body>
</html>"""
    return HTMLResponse(page)


# ---- Static Assets & SPA Serving ----
app.mount("/assets", StaticFiles(directory=str(BASE_DIR / "assets")), name="assets")
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


# The current published Android build. Downloads redirect here by default so a
# stale APK left in the repo/server tree can never shadow the new release.
# KADR_APK_PATH may point at a local file to serve instead (explicit opt-in,
# e.g. offline/local testing); it is never set in production.
APK_RELEASE_URL = (
    "https://github.com/Montaser84/kadr-photographers-platform"
    f"/releases/download/v{APP_VERSION}/{APP_APK_FILENAME}"
)

# Current published Kadr Cut app build (its own release tag, so it never
# replaces the Kadr app's Latest release). Every Kadr Cut version stays
# on GitHub Releases forever, exactly like the Kadr app versions.
CUT_APK_RELEASE_URL = (
    "https://github.com/Montaser84/kadr-photographers-platform"
    f"/releases/download/kadr-cut-v{CUT_APP_VERSION}/{CUT_APP_APK_FILENAME}"
)


@app.get("/download/kadr-app-release.apk")
@app.get("/download/{filename}")
def download_apk(filename: str = "kadr-app-release.apk"):
    # The old alias stays forever so already-installed apps keep updating;
    # the versioned name works from 1.0.48 on, and the kadr-app-<version>.apk
    # form installed apps build stays accepted even though the published
    # asset is kadr-<version>.apk from 1.0.51 on.
    from fastapi.responses import RedirectResponse
    if filename == "kadr-montage":
        # Old «نزّل Kadr Cut» link: Kadr Cut is now its own app, so this
        # downloads the current published Kadr Cut APK instead of opening
        # the editor page.
        return RedirectResponse(url=CUT_APK_RELEASE_URL)
    if filename == CUT_APP_APK_FILENAME:
        # Versioned Kadr Cut download name (kadr-cut-app-<version>.apk).
        return RedirectResponse(url=CUT_APK_RELEASE_URL)
    if filename not in ("kadr-app-release.apk", APP_APK_FILENAME,
                        f"kadr-app-{APP_VERSION}.apk"):
        raise HTTPException(status_code=404, detail="Not found")
    local_apk = os.environ.get("KADR_APK_PATH", "").strip()
    if local_apk:
        fp = Path(local_apk)
        if fp.is_file():
            return FileResponse(
                fp,
                media_type="application/vnd.android.package-archive",
                filename=APP_APK_FILENAME,
            )
    return RedirectResponse(url=APK_RELEASE_URL)


@app.get("/privacy")
@app.get("/privacy-policy")
def serve_privacy_policy():
    # Public privacy policy (required by Google Play); same page both paths.
    return FileResponse(BASE_DIR / "privacy.html", media_type="text/html")


@app.get("/terms")
@app.get("/terms-of-use")
def serve_terms():
    # Public terms of use and intellectual-property notice; same page both paths.
    return FileResponse(BASE_DIR / "terms.html", media_type="text/html")


# ---- Kadr Cut (Kadr Cut) ----
# Separate montage product served as a static page of this site at
# /montage/; the Kadr app opens the same page. The built files are placed
# on the server only (MONTAGE_DIR) — the source is kept private and is
# not in this repository. Editing/export happen on the visitor's device.
_MONTAGE_MEDIA_TYPES = {
    ".wasm": "application/wasm",
    ".js": "text/javascript",
    ".css": "text/css",
    ".json": "application/json",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon",
    ".webmanifest": "application/manifest+json",
}


@app.get("/montage")
@app.get("/montage/")
@app.get("/montage/{path:path}")
def serve_kadr_montage(path: str = ""):
    root = MONTAGE_DIR.resolve()
    rel = (path or "").strip("/")
    candidates = []
    if not rel:
        candidates = [root / "index.html"]
    else:
        candidates = [root / rel, root / rel / "index.html",
                      root / (rel + ".html")]
    for cand in candidates:
        try:
            fp = cand.resolve()
        except OSError:
            continue
        if root not in fp.parents and fp != root:
            continue  # never serve outside the montage folder
        if fp.is_file():
            headers = {}
            if "/_next/static/" in fp.as_posix():
                headers["Cache-Control"] = "public, max-age=31536000, immutable"
            return FileResponse(
                fp,
                media_type=_MONTAGE_MEDIA_TYPES.get(fp.suffix.lower()),
                headers=headers,
            )
    if (root / "404.html").is_file() and "." not in rel.rsplit("/", 1)[-1]:
        return FileResponse(root / "404.html", media_type="text/html",
                            status_code=404)
    return HTMLResponse(
        "<!doctype html><html lang=\"ar\" dir=\"rtl\"><head>"
        "<meta charset=\"utf-8\"><title>Kadr Cut</title></head>"
        "<body style=\"font-family:sans-serif;text-align:center;padding:40px\">"
        "<h1>🎬 Kadr Cut</h1><p>بيجهّز دلوقتي، جرّب كمان شوية.</p>"
        "<p><a href=\"/\">ارجع لكادر</a></p></body></html>",
        status_code=503,
    )


@app.get("/")
def serve_index(lang: str = ""):
    return HTMLResponse(_seo_index_html(lang))


@app.get("/{filename}")
def serve_root_file(filename: str):
    if filename in ("style.css", "app.js", "data.js", "manifest.json", "sw.js", "favicon.ico"):
        fp = BASE_DIR / filename
        if fp.exists():
            return FileResponse(fp)
    return HTMLResponse(_seo_index_html())


init_db()

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", "4173"))
    uvicorn.run(app, host="0.0.0.0", port=port)
