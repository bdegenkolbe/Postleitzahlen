#!/usr/bin/env python3
"""
Erzeugt die Kurzgeschichte "Der Tag, an dem Europa unsere Postleitzahlen
abschaffte" als PDF im A5-Buchlayout.

Build:
    pip install reportlab
    python3 make_book.py
"""

import os
import sys

from reportlab.lib.pagesizes import A5
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
    PageBreak, Image, KeepTogether, NextPageTemplate
)
from reportlab.platypus.flowables import HRFlowable
from reportlab.pdfgen import canvas as canvas_module

# --- Pfade (relativ zum Skript) ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
COVER_IMAGE = os.path.join(SCRIPT_DIR, "b7a05a84-f4f9-45c0-ae6b-9b5dc7c04e99.jpg")
OUT = os.path.join(SCRIPT_DIR, "Der Tag, an dem Europa unsere Postleitzahlen abschaffte.pdf")

# --- Schriften: DejaVu mit Fallback-Pfaden für Linux/macOS/Windows ---
def _find_font(filename):
    """Suche eine DejaVu-Schriftdatei in gängigen System-Pfaden."""
    candidates = [
        f"/usr/share/fonts/truetype/dejavu/{filename}",          # Debian/Ubuntu
        f"/usr/share/fonts/dejavu/{filename}",                   # Fedora/Arch
        f"/usr/share/fonts/TTF/{filename}",                      # Arch
        f"/opt/homebrew/share/fonts/{filename}",                 # macOS (brew)
        f"/usr/local/share/fonts/{filename}",                    # macOS / generic
        f"/Library/Fonts/{filename}",                            # macOS
        f"C:\\Windows\\Fonts\\{filename}",                       # Windows
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(
        f"DejaVu-Schrift {filename} nicht gefunden. "
        f"Auf Debian/Ubuntu: sudo apt install fonts-dejavu"
    )

pdfmetrics.registerFont(TTFont("BookSerif",            _find_font("DejaVuSerif.ttf")))
pdfmetrics.registerFont(TTFont("BookSerif-Bold",       _find_font("DejaVuSerif-Bold.ttf")))
pdfmetrics.registerFont(TTFont("BookSerif-Italic",     _find_font("DejaVuSerif-Italic.ttf")))
pdfmetrics.registerFont(TTFont("BookSerif-BoldItalic", _find_font("DejaVuSerif-BoldItalic.ttf")))

from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily(
    "BookSerif",
    normal="BookSerif",
    bold="BookSerif-Bold",
    italic="BookSerif-Italic",
    boldItalic="BookSerif-BoldItalic",
)

# Sans-Serif für Titelei
pdfmetrics.registerFont(TTFont("BookSans",      _find_font("DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("BookSans-Bold", _find_font("DejaVuSans-Bold.ttf")))

# --- Seitenformat ---
PAGE_W, PAGE_H = A5  # 148 × 210 mm
MARGIN_TOP    = 20 * mm
MARGIN_BOTTOM = 22 * mm
MARGIN_INNER  = 20 * mm
MARGIN_OUTER  = 17 * mm

# Farben
INK     = HexColor("#1a1a1a")
ACCENT  = HexColor("#8a1a1a")   # dezentes Buchrot
MUTED   = HexColor("#6b6b6b")

# --- Styles ---
styles = {}

styles["body"] = ParagraphStyle(
    name="body",
    fontName="BookSerif",
    fontSize=9.8,
    leading=14.2,
    alignment=TA_JUSTIFY,
    firstLineIndent=0,
    spaceBefore=0,
    spaceAfter=2.5,
    textColor=INK,
    hyphenationLang="de_DE",
)

styles["body_first"] = ParagraphStyle(
    name="body_first",
    parent=styles["body"],
    firstLineIndent=0,
)

styles["quote"] = ParagraphStyle(
    name="quote",
    fontName="BookSerif-Italic",
    fontSize=9.8,
    leading=14.2,
    alignment=TA_LEFT,
    leftIndent=8*mm,
    rightIndent=6*mm,
    spaceBefore=4,
    spaceAfter=4,
    textColor=HexColor("#2a2a2a"),
    firstLineIndent=0,
)

styles["chap_title"] = ParagraphStyle(
    name="chap_title",
    fontName="BookSans-Bold",
    fontSize=18,
    leading=22,
    alignment=TA_LEFT,
    textColor=INK,
    spaceBefore=0,
    spaceAfter=8,
)

styles["chap_sub"] = ParagraphStyle(
    name="chap_sub",
    fontName="BookSans",
    fontSize=10,
    leading=13,
    alignment=TA_LEFT,
    textColor=MUTED,
    spaceBefore=0,
    spaceAfter=12,
)

styles["title_main"] = ParagraphStyle(
    name="title_main",
    fontName="BookSans-Bold",
    fontSize=22,
    leading=26,
    alignment=TA_CENTER,
    textColor=INK,
    spaceBefore=0,
    spaceAfter=10,
)

styles["title_sub"] = ParagraphStyle(
    name="title_sub",
    fontName="BookSans",
    fontSize=11,
    leading=14,
    alignment=TA_CENTER,
    textColor=MUTED,
    spaceBefore=0,
    spaceAfter=30,
)

styles["author"] = ParagraphStyle(
    name="author",
    fontName="BookSerif-Italic",
    fontSize=11,
    leading=14,
    alignment=TA_CENTER,
    textColor=INK,
)

# === Cover-Seite ===
def draw_cover(canv, doc):
    """Cover-Seite: das Bild füllt die ganze Seite."""
    canv.saveState()
    canv.drawImage(
        COVER_IMAGE, 0, 0, width=PAGE_W, height=PAGE_H,
        preserveAspectRatio=True, anchor='c', mask='auto'
    )
    canv.restoreState()

# === Innenseiten: Header / Footer ===
def draw_inner(canv, doc):
    """Footer mit Seitenzahl + dezenter Kolumnentitel."""
    canv.saveState()
    page_num = canv.getPageNumber()

    canv.setFont("BookSerif", 9)
    canv.setFillColor(MUTED)
    canv.drawCentredString(PAGE_W / 2.0, 10 * mm, f"– {page_num} –")

    if page_num >= 4:
        canv.setFont("BookSerif-Italic", 8.5)
        canv.setFillColor(MUTED)
        if page_num % 2 == 0:
            canv.drawString(MARGIN_OUTER, PAGE_H - 12*mm, "Eine satirische Kurzgeschichte")
        else:
            canv.drawRightString(PAGE_W - MARGIN_OUTER, PAGE_H - 12*mm,
                                 "Der Tag, an dem Europa unsere Postleitzahlen abschaffte")
        canv.setStrokeColor(HexColor("#cccccc"))
        canv.setLineWidth(0.4)
        canv.line(MARGIN_INNER, PAGE_H - 14*mm, PAGE_W - MARGIN_OUTER, PAGE_H - 14*mm)

    canv.restoreState()

# === Story-Text ===
STORY = r"""
%%CHAPTER%%Der Tag, an dem Europa unsere Postleitzahlen abschaffte|Eine satirische Kurzgeschichte%%

%%DROP%%Es%% begann an einem Dienstagvormittag in Brüssel.

Natürlich begann es dort.

Irgendwo zwischen einer Verordnung für emissionsarme Verpackungsklebebänder und der Sitzung des Ausschusses für resiliente Verwaltungsinfrastrukturen trat eine Frau mit randloser Brille vor ein Mikrofon und sagte einen Satz, der Europa verändern sollte:

%%Q%%„Zur Förderung logistischer Harmonisierung führt die Europäische Union ab 2030 ein einheitliches Postleitzahlensystem ein.“

Sie sagte das in genau dem Tonfall, in dem Menschen Dinge ankündigen, die angeblich alternativlos sind.

Zunächst passierte nichts.

Die Börse blieb stabil.

Der Euro ebenfalls.

In Deutschland aß ein Mann in Wuppertal ahnungslos ein Mettbrötchen.

Drei Stunden später begann der gesellschaftliche Zusammenbruch.

%%BREAK%%

Zuerst erschienen die Experten im Fernsehen.

Ein Logistikprofessor erklärte mit ernster Stimme, nationale Postleitzahlen seien „ein Relikt analoger Territorialverwaltung“. Neben ihm lief eine animierte Grafik, die aussah wie ein Herzmonitor kurz vor dem Tod eines Patienten.

Niemand verstand sie.

Aber sie bewegte sich.

Kurz darauf meldeten sich Unternehmensberater zu Wort. Menschen also, die gesellschaftliche Krisen zuverlässig daran erkennen, dass man sie in PowerPoint darstellen kann.

Auf LinkedIn erschienen die ersten Beiträge:

%%Q%%„Die europäische PLZ-Transformation ist keine Bedrohung. Sie ist eine Chance.“

Dazu Fotos von Männern ohne Socken in sehr engen Anzügen.

Versandkonzerne begrüßten die Reform sofort.

„Historischer Fortschritt“, hieß es.

Natürlich hieß es das.

Denn immer wenn jemand „historischer Fortschritt“ sagt, verdient irgendwo eine Beratungsfirma sehr viel Geld.

%%BREAK%%

Die Bevölkerung hingegen reagierte erwartungsgemäß irrational.

In Köln gründete sich die Bürgerinitiative „50667 bleibt deutsch“. In Bayern sprach man von „kultureller Zahlenerosion“, während in Sachsen bereits jemand behauptete, Brüssel wolle „den Deutschen ihre Ziffern wegnehmen“.

Die Freien Sachsen forderten kurz darauf offen den „Säxit“, falls Europa „weiter in sächsische Zahlenräume eingreife“.

Auf Demonstrationen wurden Schilder getragen wie:

%%Q%%„Unser PLZ-Gebiet bleibt deutsch!“

und

%%Q%%„Keine EU-Zwangsziffern!“

Ein Regionalpolitiker erklärte in einem Livestream:

%%Q%%„Wer heute unsere Postleitzahlen aufgibt, gibt morgen auch unsere kulturelle Eigenständigkeit auf.“

Der Satz wurde 4,8 Millionen Mal angesehen.

Warum genau, wusste niemand.

Aber er klang nach Widerstand.

%%BREAK%%

Innerhalb weniger Tage wurde aus einer Verwaltungsreform eine Souveränitätsdebatte.

Menschen, die ihre eigene Steuerklasse nicht erklären konnten, diskutierten plötzlich erbittert über numerische Selbstbestimmung.

Ein Politiker stellte sich im Bundestag ans Rednerpult und sagte:

%%Q%%„Heute die Postleitzahl. Morgen die Hausnummer.“

Der Satz ergab überhaupt keinen Sinn.

Er bekam stehenden Applaus.

%%BREAK%%

Dann kam der Podcast.

Natürlich kam irgendwann der Podcast.

Vier Stunden und dreiundvierzig Minuten lang saßen Ben Berndt und ein Vertreter der konservativen WerteUnion in einem Studio mit dunklem Hintergrund, Wassergläsern und jener gefährlichen Ruhe, die moderne Medienformate sofort wie Wahrheit wirken lässt.

Es ging ursprünglich um Postleitzahlen.

Nach elf Minuten ging es um nationale Souveränität, kulturelle Identität, europäische Zentralisierung und den Verlust deutscher Ordnung.

Berndt sagte irgendwann:

%%Q%%„Die Menschen merken doch längst, dass ihnen schrittweise jede Form kultureller Selbstbestimmung genommen wird.“

Der WerteUnion-Vertreter nickte langsam.

Dann sagte er:

%%Q%%„Wer über Postleitzahlen entscheidet, entscheidet irgendwann auch darüber, wem dieses Land emotional gehört.“

Dieser Satz traf Deutschland wie ein Baseballschläger.

%%BREAK%%

Innerhalb von zwei Tagen diskutierte das ganze Land über Zahlen, Heimat und kulturelle Kontrolle.

Talkshows sendeten Sondersendungen. TikTok zerlegte jede Aussage in moralisch verwertbare 14-Sekunden-Clips. Zeitungen veröffentlichten Leitartikel mit Überschriften wie:

%%Q%%„Der Kampf um die deutsche Ziffer.“

Und die Boulevardpresse lief endgültig heiß.

Die Schlagzeilen wurden täglich hysterischer:

%%Q%%„BRÜSSEL WILL UNSERE ZAHLEN!“
%%Q%%„DEUTSCHE POSTLEITZAHLEN VOR DEM AUS?“
%%Q%%„PLZ-HAMMER AUS EUROPA!“
%%Q%%„DIESER ZAHLEN-MURKS MUSS GESTOPPT WERDEN!“
%%Q%%„MINDESTENS SO CHAOTISCH WIE DAS HEIZGESETZ?“

Jede Überschrift klang wie der unmittelbare Zusammenbruch der Zivilisation.

Daneben Fotos von Rentnern mit sorgenvollen Blicken und Menschen, die demonstrativ alte Telefonbücher festhielten, als verteidigten sie die letzte Bastion des Abendlandes.

%%BREAK%%

Und dann wurde es geopolitisch.

Ungarn kündigte an, das neue System nicht umzusetzen.

Brüssel reagierte erwartungsgemäß europäisch und fror vorsorglich weitere Fördergelder ein.

Die ungarische Regierung sprach daraufhin von:

%%Q%%„numerischer Erpressung durch technokratische Eliten.“

Österreich erklärte, man werde nur zustimmen, wenn gleichzeitig die europäische Migrationsverteilung neu verhandelt werde.

Frankreich, Spanien und Portugal forderten plötzlich, ehemalige Kolonien perspektivisch in den gemeinsamen europäischen PLZ-Raum einzubinden.

Innerhalb von 48 Stunden diskutierte Europa darüber, ob Dakar langfristig eine europäische 14er-Zone erhalten sollte.

Deutschland wiederum wollte mit Russland über die Postleitzahlen der besetzten ukrainischen Gebiete sprechen.

Im Kanzleramt sprach man von:

%%Q%%„pragmatischer numerischer Stabilität.“

Außenpolitiker nannten es:

%%Q%%„das schlimmste Gespräch seit Nord Stream.“

%%BREAK%%

Die USA reagierten nervös.

Washington warnte vor einer „strategischen europäischen Abhängigkeit chinesischer Nummernarchitektur“. Die amerikanische Regierung vermutete hinter dem gesamten Projekt eine verdeckte Kooperation Pekings mit europäischen Verwaltungsbehörden.

Donald Trump erklärte bei einem Wahlkampfauftritt:

%%Q%%„Nobody knows numbers better than me. Nobody.“

Kurz darauf verhängten die USA Sanktionen gegen die 150-köpfige „European Postal Code Development and Operations Taskforce“.

Zusätzlich führte Washington Strafzölle auf alle neuen europäischen Postleitzahlen mit der Quersumme 35 ein.

Die Zahl gefiel Trump angeblich nicht.

Niemand fragte nach.

%%BREAK%%

BMW meldete sich erstaunlich früh zu Wort.

Der Konzern erklärte in einer 47-seitigen Stellungnahme, man sehe „erheblichen markenstrategischen Anpassungsbedarf bei numerischen Territorialstrukturen“.

Übersetzt bedeutete das:

BMW wollte die ersten Ziffern aller europäischen Produktionsstandorte nach den jeweiligen Fahrzeugklassen reservieren.

Das Werk München beanspruchte selbstverständlich die 1er-Zone. Leipzig wollte den 2er-Bereich. Dingolfing argumentierte aggressiv für die 5er- und 7er-Region, weil dort „Premiumsegmentkompetenz numerisch sichtbar bleiben müsse“.

In Regensburg entstand daraufhin ein innerdeutscher Konflikt um die kulturelle Legitimation der 4er-Reihe.

Das Management sprach später von:

%%Q%%„emotional herausfordernden Abstimmungsprozessen.“

Porsche reagierte erwartungsgemäß vollkommen nüchtern.

Der Konzern beantragte für den Stammsitz Zuffenhausen die Sonder-PLZ:

%%Q%%911000

Begründung:

%%Q%%„historisch gewachsene markenspezifische Identitätskontinuität.“

Niemand bei Porsche empfand das als satirisch.

Ferrari protestierte sofort gegen „deutsche numerische Dominanz im europäischen Hochleistungssegment“, während Frankreich verlangte, Renault dürfe zumindest die 4 behalten.

„Aus kulturellen Gründen.“

%%BREAK%%

Gleichzeitig erhielten SAP und die Deutsche Telekom ohne Ausschreibung den Auftrag, eine europaweite Bürgerinformations-App zur Postleitzahlenumstellung zu entwickeln.

Projektvolumen:

500 Millionen Euro.

Der Bundesrechnungshof sprach später von:

%%Q%%„administrativer Kreativität unter Zeitdruck.“

Die App funktionierte am ersten Tag nicht.

Natürlich funktionierte sie nicht.

%%BREAK%%

Vor dem Wohnhaus von Ursula von der Leyen tauchten Polizeifahrzeuge auf.

Im Netz kursierten Morddrohungen.

Politiker sprachen plötzlich von „aufgeheizter Stimmung“. Ein Satz, der in Demokratien immer dann fällt, wenn längst niemand mehr die Kontrolle hat.

Gleichzeitig kochte die Debatte über die demokratische Legitimation der EU-Kommission hoch.

Menschen, die bis vor drei Tagen nicht wussten, wie die EU-Kommission überhaupt zusammengesetzt wird, diskutierten nun erbittert über technokratische Eliten, europäische Demokratiedefizite und die Frage, warum eigentlich „nicht gewählte Bürokraten“ über deutsche Postleitzahlen entscheiden dürfen.

Politikwissenschaftler erklärten in Podcasts die „Krise europäischer Repräsentation“.

Auf YouTube erschienen Videos mit Titeln wie:

%%Q%%„Hat Brüssel ZU VIEL Macht?“

Und irgendwo sagte ein Mann mit Deutschlandflagge im Profilbild:

%%Q%%„Es fing immer harmlos an.“

Spätestens jetzt war völlig egal geworden, worum es ursprünglich gegangen war.

%%BREAK%%

Das öffentlich-rechtliche Fernsehen sendete eine vierteilige Dokumentation mit dem Titel:

%%Q%%„Europa im Briefkasten – Der Verlust unserer Heimat.“

Darin sah man Luftaufnahmen deutscher Reihenhaussiedlungen, während ein trauriges Klavier spielte und ein Sprecher fragte:

%%Q%%„Was passiert mit einem Land, wenn seine Zahlen verschwinden?“

Viele Menschen fühlten sich betroffen.

An Universitäten entstanden plötzlich Forschungsbereiche für „hegemoniale Ziffernräume“ und „postnationale Geo-Identitäten“. Junge Menschen mit runden Brillen und sehr teuren Stoffbeuteln diskutierten über die „Gewalt administrativer Numerik“.

Am Ende wurde lange geklatscht.

%%BREAK%%

Dann kam die Diskriminierungsdebatte.

Sie kommt immer.

Irgendjemand schrieb auf X:

%%Q%%„Warum bekommen privilegierte Viertel eigentlich wieder die niedrigen Nummern?“

Ab diesem Moment gab es kein Zurück mehr.

Menschen erklärten öffentlich, sie fühlten sich „numerisch verdrängt“. Andere sprachen von „postalischem Othering“ oder „algorithmischer Segregation“.

Eine Aktivistin veröffentlichte ein Video, das innerhalb weniger Stunden drei Millionen Aufrufe erreichte.

Mit tränenerstickter Stimme sagte sie:

%%Q%%„Ich bin mit einer 22 aufgewachsen. Das hat mich geprägt. Ich identifiziere mich als 22 — und jetzt soll ich plötzlich eine 67 sein?“

Darunter kommentierte jemand:

%%Q%%„Danke für deinen Mut.“

Von dort an eskalierte alles vollständig.

Ein großer Versandhändler führte freiwillig „PLZ-Pronomen“ im Kundenkonto ein. Niemand wusste, was das sein sollte, aber der Konzern erhielt einen europäischen Nachhaltigkeitspreis.

Kurz darauf stellte ein Aktivist die unvermeidliche Frage:

%%Q%%„Warum behandeln wir Zahlen eigentlich so binär?“

Von diesem Moment an war Europa verloren.

Es folgten Workshops über „unbewusste Vorurteile gegenüber Primzahlen“ und ein Forschungsprojekt namens:

%%Q%%„Queere Numerik im postpostalischen Raum.“

Fördersumme: 4,2 Millionen Euro.

%%BREAK%%

Natürlich bildete sich irgendwann Widerstand.

Kolumnisten schrieben:

%%Q%%„Früher waren Zahlen einfach Zahlen.“

Darauf antworteten tausende Menschen:

%%Q%%„Genau DAS ist das Problem.“

Und während ganz Europa diskutierte, demonstrierte, empört war, Podcasts aufnahm und Workshops veranstaltete, saß irgendwo ein DHL-Mitarbeiter in einem Verteilzentrum und benutzte einfach weiterhin die alten Codes.

%%BREAK%%

Drei Jahre später stellte ein Untersuchungsausschuss fest, dass die Reform vierzehn Milliarden Euro teurer geworden war als geplant und kein Mensch die neuen Nummern auswendig konnte.

Die EU-Kommission erklärte daraufhin:

%%Q%%„Die gesellschaftliche Komplexität numerischer Transformationsprozesse wurde unterschätzt.“

Und vielleicht lag genau darin das eigentliche Problem.

Nicht in den Postleitzahlen.

Nicht in Brüssel.

Nicht einmal in den Talkshows.

Sondern darin, dass moderne Demokratien irgendwann verlernt haben, Entscheidungen einfach als Entscheidungen zu behandeln.

%%BREAK%%

Denn in einer Welt permanenter Empörung wird jede Verwaltungsfrage zwangsläufig zu einer Identitätsfrage, einer Moralfrage, einer Machtfrage und irgendwann zu einem digitalen Stammeskrieg.

Soziale Medien hatten aus Meinungen längst Bewegungen gemacht.

Aus Bewegungen Lager.

Und aus Lagern vollständige Wirklichkeiten.

Jeder sprach.

Niemand hörte zu.

Alle sendeten.

Innerhalb weniger Stunden konnten Podcasts, TikTok-Clips, Schlagzeilen oder emotionale Ausschnitte Millionen Menschen mobilisieren, obwohl kaum jemand überhaupt verstanden hatte, worüber gesprochen wurde.

Die meisten Bürger wussten nicht: wie die EU-Kommission funktioniert, wie Postleitzahlen vergeben werden, welche Kompetenzen Nationalstaaten besitzen oder warum SAP plötzlich 500 Millionen Euro bekam.

Aber das spielte längst keine Rolle mehr.

%%BREAK%%

Denn demokratische Debatten funktionieren im Zeitalter sozialer Medien nicht mehr über Wissen.

Sie funktionieren über Erregung. Über Symbole. Über Zugehörigkeit. Über moralische Signale. Über Reichweite.

Und je komplizierter die Welt wird, desto aggressiver vereinfachen Menschen sie.

Plötzlich standen sich Millionen Menschen gegenüber, die überzeugt waren, um die Zukunft Europas zu kämpfen — obwohl es ursprünglich nur darum gegangen war, ob Dortmund künftig mit einer 4 oder einer 7 beginnt.

%%BREAK%%

Das eigentlich Beunruhigende war jedoch etwas anderes.

Früher gab es zumindest theoretisch noch die Vorstellung eines politischen Souveräns.

Also einer Instanz, die am Ende Entscheidungen treffen konnte.

Heute existiert dieser Souverän kaum noch.

Regierungen reagieren auf Medien. Medien reagieren auf soziale Netzwerke. Soziale Netzwerke reagieren auf Empörung. Unternehmen reagieren auf Aktivismus. Parteien reagieren auf Umfragen. Und Institutionen reagieren auf alles gleichzeitig.

Das Ergebnis ist ein politisches System, das permanent kommuniziert, aber immer schlechter entscheiden kann.

Jede Entscheidung erzeugt sofort moralische Gegenbewegungen, digitale Tribalisierung, internationale Eskalationen und den Verdacht illegitimer Macht.

Deshalb wirkte irgendwann selbst eine Postleitzahl wie eine Frage der nationalen Existenz.

%%BREAK%%

Und genau darin lag die eigentliche Satire.

Dass hochentwickelte Demokratien mit atomaren Arsenalen, KI-Strategien und Raumfahrtprogrammen möglicherweise an fünf Ziffern scheitern würden.

Nicht weil die Aufgabe zu schwierig wäre.

Sondern weil niemand mehr die Autorität besitzt, sie einfach zu entscheiden.

Vielleicht war die Postleitzahl deshalb das perfekte Symbol unserer Zeit.

Etwas völlig Banales, das unter den Bedingungen digitaler Massendemokratie zwangsläufig zum globalen Kulturkrieg werden musste.

%%END%%
"""


# ----- Build flowables -----
def build_story_flowables():
    flow = []

    # === Innentitel ===
    flow.append(Spacer(1, 30*mm))
    flow.append(Paragraph("Der Tag, an dem Europa<br/>unsere Postleitzahlen abschaffte", styles["title_main"]))
    flow.append(Paragraph("Eine satirische Kurzgeschichte", styles["title_sub"]))
    flow.append(Spacer(1, 20*mm))
    flow.append(Paragraph("Von Björn Degenkolbe &amp; Claude", styles["author"]))
    flow.append(Spacer(1, 15*mm))

    flow.append(HRFlowable(width=20*mm, thickness=0.6, color=ACCENT,
                           spaceBefore=0, spaceAfter=10, hAlign='CENTER'))
    flow.append(Paragraph("◊", ParagraphStyle(
        name="orn", fontName="BookSerif", fontSize=14,
        alignment=TA_CENTER, textColor=ACCENT)))
    flow.append(HRFlowable(width=20*mm, thickness=0.6, color=ACCENT,
                           spaceBefore=10, spaceAfter=0, hAlign='CENTER'))

    flow.append(PageBreak())

    # === Widmungsseite ===
    flow.append(Spacer(1, 80*mm))
    flow.append(Paragraph(
        "Für alle, die schon mal mit einer 4 in einem 7er-Gebiet aufgewachsen sind.",
        styles["author"]))
    flow.append(Spacer(1, 6*mm))
    flow.append(Paragraph("◊", ParagraphStyle(
        name="orn2", fontName="BookSerif", fontSize=12,
        alignment=TA_CENTER, textColor=MUTED)))
    flow.append(PageBreak())

    # === Story ===
    blocks = STORY.strip().split("\n\n")
    first_para_after_title = False

    for raw in blocks:
        b = raw.strip()
        if not b:
            continue

        if b.startswith("%%CHAPTER%%"):
            payload = b[len("%%CHAPTER%%"):].rstrip("%").rstrip()
            title_part, sub_part = payload.split("|", 1)
            flow.append(Spacer(1, 6*mm))
            flow.append(Paragraph(title_part.strip(), styles["chap_title"]))
            flow.append(Paragraph(sub_part.strip(), styles["chap_sub"]))
            flow.append(HRFlowable(width="30%", thickness=0.7, color=ACCENT,
                                   spaceBefore=2, spaceAfter=14, hAlign='LEFT'))
            first_para_after_title = True
            continue

        if b == "%%BREAK%%":
            flow.append(Spacer(1, 4*mm))
            flow.append(Paragraph("◊  ◊  ◊", ParagraphStyle(
                name="break_orn", fontName="BookSerif", fontSize=10,
                alignment=TA_CENTER, textColor=ACCENT, spaceBefore=2, spaceAfter=2)))
            flow.append(Spacer(1, 4*mm))
            continue

        if b == "%%END%%":
            flow.append(Spacer(1, 6*mm))
            flow.append(Paragraph("— Ende —", ParagraphStyle(
                name="end_orn", fontName="BookSerif-Italic", fontSize=11,
                alignment=TA_CENTER, textColor=MUTED, spaceBefore=4, spaceAfter=4)))
            continue

        if b.startswith("%%Q%%"):
            for line in b.split("\n"):
                line = line.strip()
                if not line:
                    continue
                qtext = line[len("%%Q%%"):].strip() if line.startswith("%%Q%%") else line
                if qtext:
                    flow.append(Paragraph(qtext, styles["quote"]))
            first_para_after_title = False
            continue

        if "%%DROP%%" in b:
            parts = b.split("%%", 2)
            after = parts[2]
            cap, rest = after.split("%%", 1)
            full = cap + rest
            words = full.split(" ", 4)
            head_words = " ".join(words[:4])
            tail = " " + " ".join(words[4:]) if len(words) > 4 else ""
            html = (
                f'<font name="BookSerif-Bold" size="9" color="#8a1a1a">'
                f'{head_words.upper()}'
                f'</font>'
                f'{tail}'
            )
            dc_style = ParagraphStyle(
                name="dropcap", parent=styles["body"], firstLineIndent=0,
            )
            flow.append(Paragraph(html, dc_style))
            first_para_after_title = False
            continue

        style = styles["body_first"] if first_para_after_title else styles["body"]
        flow.append(Paragraph(b, style))
        first_para_after_title = False

    # === Nachwort: Über das Buch ===
    section_head = ParagraphStyle(
        name="section_head", fontName="BookSans-Bold", fontSize=12, leading=15,
        alignment=TA_LEFT, textColor=INK, spaceBefore=10, spaceAfter=6,
    )
    section_body = ParagraphStyle(
        name="section_body", parent=styles["body"],
        firstLineIndent=0, spaceAfter=4,
    )

    flow.append(PageBreak())
    flow.append(Spacer(1, 4*mm))
    flow.append(Paragraph("Über das Buch", ParagraphStyle(
        name="about_title", fontName="BookSans-Bold", fontSize=18, leading=22,
        alignment=TA_LEFT, textColor=INK, spaceAfter=6)))
    flow.append(HRFlowable(width="30%", thickness=0.7, color=ACCENT,
                           spaceBefore=0, spaceAfter=10, hAlign='LEFT'))

    flow.append(Paragraph(
        "Diese Kurzgeschichte entstand im Mai 2026 in Leipzig, an einem einzigen "
        "Nachmittag, in mehreren Iterationen, im Dialog zwischen einem Menschen "
        "und einem Sprachmodell.", section_body))

    flow.append(Spacer(1, 2*mm))
    flow.append(Paragraph(
        "<b>Björn Degenkolbe</b>, geboren in einer Generation, die noch alle "
        "Postleitzahlen der Verwandtschaft auswendig konnte. Geschäftsführer in "
        "Leipzig, beschäftigt sich beruflich mit Gesundheitsdaten, KI und der "
        "Frage, wie Verwaltungsentscheidungen in diesem Land zu Kulturkämpfen "
        "werden. Schreibt manchmal lieber Satire, weil sie weniger Fußnoten "
        "braucht.", section_body))

    flow.append(Paragraph(
        "<b>Claude</b>, ein Sprachmodell von Anthropic. Hat keine Postleitzahl. "
        "Identifiziert sich auch nicht als 22. Kennt Tommy Jaud aus dem "
        "Training und versucht, in dessen Tonfall zu treffen, mit dem üblichen "
        "Abstand zwischen Anspruch und Wirklichkeit.", section_body))

    flow.append(Paragraph("Rechte am Werk", section_head))
    flow.append(Paragraph(
        "Text und Cover-Illustration wurden mit Unterstützung von KI-Systemen "
        "erstellt. Nach geltender deutscher Rechtslage entstehen an "
        "überwiegend KI-generierten Werken keine Urheberrechte im klassischen "
        "Sinne. Wir verzichten ausdrücklich auf Verwertungsansprüche.", section_body))
    flow.append(Paragraph(
        "Wer diese Geschichte teilen, drucken, vortragen, ironisch zitieren "
        "oder als Vorlage für die nächste Bürgerinitiative verwenden möchte, "
        "darf das tun.", section_body))
    flow.append(Paragraph("Eine Quellenangabe ist nicht erforderlich.", section_body))
    flow.append(Paragraph("Aber sie wäre nett.", section_body))

    flow.append(Paragraph("Kolophon", section_head))
    kolophon_style = ParagraphStyle(
        name="kolophon", parent=section_body,
        fontName="BookSerif-Italic", spaceAfter=1,
    )
    flow.append(Paragraph("Geschrieben mit Claude Opus 4.7 von Anthropic.", kolophon_style))
    flow.append(Paragraph("Cover-Illustration generiert mit einem Bildmodell.", kolophon_style))
    flow.append(Paragraph("Satz: ReportLab/Python.", kolophon_style))
    flow.append(Paragraph("Schrift: DejaVu Serif.", kolophon_style))
    flow.append(Paragraph("Format: A5.", kolophon_style))
    flow.append(Spacer(1, 3*mm))
    flow.append(Paragraph("Leipzig, Mai 2026.", kolophon_style))

    return flow


# ----- Document -----
def build():
    doc = BaseDocTemplate(
        OUT, pagesize=A5,
        leftMargin=MARGIN_INNER, rightMargin=MARGIN_OUTER,
        topMargin=MARGIN_TOP, bottomMargin=MARGIN_BOTTOM,
        title="Der Tag, an dem Europa unsere Postleitzahlen abschaffte",
        author="Eine satirische Kurzgeschichte",
        subject="Satire / Kurzgeschichte",
    )

    cover_frame = Frame(0, 0, PAGE_W, PAGE_H, leftPadding=0, rightPadding=0,
                        topPadding=0, bottomPadding=0, id="cover")
    cover_tpl = PageTemplate(id="Cover", frames=[cover_frame], onPage=draw_cover)

    inner_frame = Frame(
        MARGIN_INNER, MARGIN_BOTTOM,
        PAGE_W - MARGIN_INNER - MARGIN_OUTER,
        PAGE_H - MARGIN_TOP - MARGIN_BOTTOM,
        leftPadding=0, rightPadding=0,
        topPadding=0, bottomPadding=0, id="inner"
    )
    inner_tpl = PageTemplate(id="Inner", frames=[inner_frame], onPage=draw_inner)

    doc.addPageTemplates([cover_tpl, inner_tpl])

    flow = [NextPageTemplate("Inner"), PageBreak()]
    flow.extend(build_story_flowables())

    doc.build(flow)
    print(f"OK -> {OUT}")


if __name__ == "__main__":
    build()
