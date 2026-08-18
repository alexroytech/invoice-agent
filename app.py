import datetime
import json
import os

import streamlit as st
from dotenv import load_dotenv

import anthropic
from gmail_utils import create_invoice_draft, get_gmail_service
from pdf_generator import generate_invoice_pdf

load_dotenv()

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(SCRIPT_DIR, "config.json")
INVOICES_DIR = os.path.join(SCRIPT_DIR, "invoices")
os.makedirs(INVOICES_DIR, exist_ok=True)


def load_config():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_config(cfg):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)


def generate_email_body(client_name, items, total):
    api_key = os.environ.get("ANTHROPIC_API_KEY") or st.secrets.get("ANTHROPIC_API_KEY")
    if not api_key:
        return (
            f"Bonjour {client_name},\n\n"
            f"Veuillez trouver ci-joint votre facture d'un montant de {total:.2f} $.\n\n"
            "Merci de votre confiance."
        )
    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-sonnet-5",
        max_tokens=300,
        system=(
            "Tu rédiges un court message professionnel et chaleureux en français québécois "
            "pour accompagner l'envoi d'une facture par courriel. Uniquement le corps du "
            "message, pas d'objet, pas de commentaire."
        ),
        messages=[
            {
                "role": "user",
                "content": (
                    f"Client : {client_name}. "
                    f"Prestations : {', '.join(i['description'] for i in items)}. "
                    f"Montant total : {total:.2f} $."
                ),
            }
        ],
    )
    for block in response.content:
        if block.type == "text":
            return block.text.strip()
    return ""


st.set_page_config(page_title="Facturation", page_icon="🧾")
st.title("🧾 Générateur de factures")

config = load_config()

with st.sidebar:
    st.header("Mon entreprise")
    name = st.text_input("Nom de l'entreprise", value=config.get("name", ""))
    address = st.text_area("Adresse", value=config.get("address", ""))
    phone = st.text_input("Téléphone", value=config.get("phone", ""))
    biz_email = st.text_input("Courriel", value=config.get("email", ""))
    tax_registered = st.checkbox(
        "Inscrit aux fichiers TPS/TVQ", value=config.get("tax_registered", False)
    )
    gst_number = st.text_input(
        "N° TPS", value=config.get("gst_number", ""), disabled=not tax_registered
    )
    qst_number = st.text_input(
        "N° TVQ", value=config.get("qst_number", ""), disabled=not tax_registered
    )
    invoice_prefix = st.text_input("Préfixe des factures", value=config.get("invoice_prefix", "FACT-"))
    next_number = st.number_input(
        "Prochain numéro de facture", min_value=1, value=config.get("next_invoice_number", 1)
    )
    if st.button("Enregistrer"):
        save_config(
            {
                "name": name,
                "address": address,
                "phone": phone,
                "email": biz_email,
                "tax_registered": tax_registered,
                "gst_number": gst_number,
                "qst_number": qst_number,
                "invoice_prefix": invoice_prefix,
                "next_invoice_number": int(next_number),
            }
        )
        st.success("Enregistré.")
        st.rerun()

if not config.get("name"):
    st.warning(
        "Renseigne d'abord les informations de ton entreprise dans le menu de gauche, "
        "puis clique sur 'Enregistrer'."
    )
    st.stop()

st.header("Nouvelle facture")
client_name = st.text_input("Nom du client")
client_email = st.text_input("Courriel du client")
client_address = st.text_area("Adresse du client (optionnel)")
invoice_date = st.date_input("Date de la facture", value=datetime.date.today())

st.subheader("Détail des travaux")
items_input = st.data_editor(
    [{"Description": "", "Quantité": 1, "Prix unitaire": 0.0}],
    num_rows="dynamic",
    key="items_editor",
    use_container_width=True,
)

notes = st.text_area(
    "Message au client (laisse vide pour une note générée automatiquement par l'IA)"
)

if st.button("Générer la facture et créer le brouillon Gmail", type="primary"):
    items = [
        {
            "description": row["Description"],
            "qty": float(row["Quantité"]),
            "unit_price": float(row["Prix unitaire"]),
        }
        for row in items_input
        if row["Description"]
    ]

    if not client_name or not client_email or not items:
        st.error("Nom du client, courriel et au moins une ligne de prestation sont requis.")
        st.stop()

    subtotal = sum(i["qty"] * i["unit_price"] for i in items)
    tps = subtotal * 0.05 if config["tax_registered"] else 0
    tvq = subtotal * 0.09975 if config["tax_registered"] else 0
    total = subtotal + tps + tvq

    invoice_number = f"{config['invoice_prefix']}{config['next_invoice_number']:04d}"
    pdf_path = os.path.join(INVOICES_DIR, f"{invoice_number}.pdf")

    generate_invoice_pdf(
        pdf_path,
        config,
        invoice_number,
        invoice_date.strftime("%Y-%m-%d"),
        {"name": client_name, "email": client_email, "address": client_address},
        items,
        subtotal,
        tps,
        tvq,
        total,
        config["tax_registered"],
    )

    email_body = notes.strip() or generate_email_body(client_name, items, total)

    with st.spinner("Création du brouillon Gmail..."):
        service = get_gmail_service()
        create_invoice_draft(
            service,
            client_email,
            f"Facture {invoice_number} - {config['name']}",
            email_body,
            pdf_path,
        )

    config["next_invoice_number"] += 1
    save_config(config)

    st.success(
        f"Facture {invoice_number} générée ({total:.2f} $) et brouillon créé dans Gmail. "
        "Relis-le avant d'envoyer."
    )
    with open(pdf_path, "rb") as f:
        st.download_button("Télécharger le PDF", f, file_name=f"{invoice_number}.pdf")
