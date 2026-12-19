"""Small HTML pieces for the demo's look: the loop diagram and the headline figures."""
import html

import streamlit as st

CSS = """<style>
  .block-container {padding-top: 2rem; max-width: 1180px;}
  h1 {font-size: 2.3rem !important; font-weight: 750 !important; letter-spacing: -.015em;}
  .boucle {display:flex; align-items:stretch; gap:.25rem; width:100%; box-sizing:border-box; margin:.6rem 0 .2rem 0;}
  .etape {flex:1 1 0; min-width:0; border:1px solid #d9dee7; border-radius:12px; padding:.6rem .6rem; background:#f7f9fc;
          font-size:.8rem; line-height:1.3; color:#1d2433; overflow-wrap:anywhere;}
  .etape b {display:block; font-size:.86rem; margin-bottom:.2rem;}
  .etape span {color:#5b6577;}
  .etape.entree {background:#eef3ff; border-color:#9db3ff;}
  .etape.agent {background:#fff6e5; border-color:#f0c070;}
  .etape.fin {background:#eaf8f0; border-color:#8fd3ad;}
  .fleche {align-self:center; color:#8a94a6; font-size:1rem; flex:0 0 auto;}
  .retour {margin:0 0 1rem 0; text-align:center; color:#a0670a; font-size:.82rem;}
  .chiffres {display:grid; grid-template-columns:repeat(4, 1fr); gap:.8rem; margin:.4rem 0 1.4rem 0;}
  .chiffre {border:1px solid #e3e7ee; border-radius:12px; padding:.9rem 1rem;}
  .chiffre .valeur {font-size:2rem; font-weight:700; line-height:1.1; color:#1d2433;}
  .chiffre .valeur.bon {color:#1f8a54;} .chiffre .valeur.neutre {color:#6b7486;}
  .chiffre .libelle {font-size:.86rem; font-weight:600; margin-top:.35rem; color:#1d2433;}
  .chiffre .detail {font-size:.78rem; color:#6b7486; margin-top:.2rem; line-height:1.3;}
  @media (max-width: 800px) {.boucle {flex-direction:column;} .fleche {transform:rotate(90deg);}
                             .chiffres {grid-template-columns:repeat(2, 1fr);}}
</style>"""


def appliquer():
    st.html(CSS)


def boucle():
    etapes = [("entree", "Problem statement", "plain words, data, a question"),
              ("", "LLM formulates", "model, Python code, final JSON"),
              ("", "Code runs", "isolated process, time limit"),
              ("", "SO checks", "format, execution, E10, E8"),
              ("agent", "Corrective agent", "reads answer + checks, quotes the text"),
              ("fin", "Final answer", "same JSON format")]
    blocs = '<span class="fleche">→</span>'.join(
        f'<div class="etape {c}"><b>{t}</b><span>{d}</span></div>' for c, t, d in etapes)
    st.html(f'<div class="boucle">{blocs}</div>'
            '<div class="retour">↺ feedback goes back to the LLM, in the same conversation, until the agent has '
            'nothing to fix (at most 2 corrections)</div>')


def chiffres(cartes):
    """cartes: [(value, label, detail, tone)] with tone in "", "bon", "neutre"."""
    st.html('<div class="chiffres">' + "".join(
        f'<div class="chiffre"><div class="valeur {ton}">{html.escape(str(v))}</div>'
        f'<div class="libelle">{html.escape(l)}</div><div class="detail">{html.escape(d)}</div></div>'
        for v, l, d, ton in cartes) + "</div>")
