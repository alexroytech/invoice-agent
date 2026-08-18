# Générateur de factures (Québec)

Application locale qui génère une facture PDF (avec TPS/TVQ) et crée un
**brouillon** dans Gmail avec la facture en pièce jointe et un petit mot pour
le client rédigé par Claude. Tu relis le brouillon dans Gmail et tu cliques
sur "Envoyer" toi-même — rien ne part automatiquement.

## Installation

```bash
cd invoice-agent
pip install -r requirements.txt
```

Les identifiants Google et la clé Anthropic ont été réutilisés depuis
`email-agent/`. Si tu utilises cet outil sur une autre machine ou un autre
compte Gmail, refais les étapes d'autorisation décrites dans
`email-agent/README.md`.

## Lancer l'application

```bash
streamlit run app.py
```

Ça ouvre une page dans ton navigateur (généralement http://localhost:8501).

## Première utilisation

1. Dans le menu de gauche, renseigne les informations de ton entreprise
   (nom, adresse, numéros de TPS/TVQ si tu es inscrit) et clique sur
   "Enregistrer".
2. Remplis le formulaire de facture (client, travaux, montants).
3. Clique sur "Générer la facture et créer le brouillon Gmail".
4. Va dans Gmail, relis le brouillon et la pièce jointe PDF, puis envoie.

## ⚠️ Important — conformité fiscale

Cet outil calcule la TPS (5%) et la TVQ (9,975%) et met les mentions de base
sur la facture, mais **ce n'est pas un conseil fiscal ou comptable**. Avant
d'utiliser ce document avec de vrais clients :

- Vérifie avec un comptable que le format respecte les exigences de
  Revenu Québec / l'ARC pour ton type d'entreprise et le montant de tes
  factures (les mentions obligatoires varient selon que la facture est
  sous 30 $, entre 30 $ et 150 $, ou 150 $ et plus).
- Si tu n'es pas inscrit aux fichiers de la TPS/TVQ (revenus sous 30 000 $/an),
  laisse la case "Inscrit aux fichiers TPS/TVQ" décochée : aucune taxe ne
  sera calculée ni affichée.
- La numérotation des factures doit rester séquentielle et sans trou une fois
  que tu factures pour de vrai — évite d'annuler des factures générées par
  erreur, corrige plutôt via une note de crédit.

## Fichiers générés

- `config.json` — les informations de ton entreprise et le prochain numéro de facture.
- `invoices/` — tous les PDF de factures générées.
